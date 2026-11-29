"""Reconstruye una figura de un vídeo de giro."""
import argparse
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes, gaussian_filter, map_coordinates, label
from skimage.measure import marching_cubes
import trimesh

def align_frame(frame, roll, cx, cy, scale):
    transform = cv2.getRotationMatrix2D((cx, cy), roll, 1 / scale)
    transform[:, 2] += (219 - cx, 329 - cy)
    return cv2.warpAffine(frame, transform, (460, 565), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REPLICATE)


def foreground(image, *, calibrated=False):
    """Segment a figure against a smooth background."""
    height, width = image.shape[:2]
    y, x = np.mgrid[-1:1:complex(height), -1:1:complex(width)]
    basis = np.stack((np.ones_like(x), x, y, x*x, y*y, x*y, x**4, y**4), axis=-1)
    border = (abs(x) > .88) | (abs(y) > .89)
    coefficients = np.linalg.lstsq(basis[border], image[border], rcond=None)[0]
    residual = np.max(abs(image - basis @ coefficients), axis=-1)
    mask = (residual > 9).astype(np.uint8)
    kernel_size = 5 if calibrated else 7
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    if count < 2:
        raise ValueError("no se encontró una silueta")
    component = labels == 1 + stats[1:, cv2.CC_STAT_AREA].argmax()
    if not calibrated and (component[0].mean() > .2 or component[-1].mean() > .2
                           or component[:, 0].mean() > .2 or component[:, -1].mean() > .2):
        raise ValueError("la máscara alcanza el borde; recorta el vídeo o selecciona el perfil de captura")
    filled = binary_fill_holes(component)
    if calibrated:
        # Small gaps in dark paint are filled. Large patches that agree with
        # the background can constrain the space between limbs and hair spikes.
        _, gaps, properties, _ = cv2.connectedComponentsWithStats(
            (filled & ~component).astype(np.uint8))
        for index, area in enumerate(properties[1:, cv2.CC_STAT_AREA], start=1):
            if area >= 100:
                gap = gaps == index
                if np.median(residual[gap]) < 5:
                    filled[gap] = False
    return filled.astype(np.uint8)


def camera(yaw,pitch):
    a,e=np.deg2rad([yaw,pitch])
    s,c=np.sin(a),np.cos(a)
    x=np.array([c,-s,0])
    depth=np.array([s,c,0])
    up=np.cos(e)*np.array([0,0,1])-np.sin(e)*depth
    return np.stack((x,up,np.cross(up,x)))

def leer_vistas(video, captura):
    lector = cv2.VideoCapture(str(video))
    try:
        if not lector.isOpened():
            raise ValueError(f"No se pudo abrir {video}")
        w, h = (int(lector.get(k)) for k in (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT))
        if captura:
            if (w,h) != (2560,1440):
                raise ValueError("Este perfil requiere la captura original de 2560 × 1440.")
            # Tiempo, giro en pantalla, centro y zoom del visor en las vistas anotadas.
            poses = [(0,2,0,1328,654,.793), (2,4,-5.8,1268,670,.836)]
        else:
            fps = lector.get(cv2.CAP_PROP_FPS)
            n = lector.get(cv2.CAP_PROP_FRAME_COUNT)
            if not np.isfinite([fps,n]).all() or fps <= 0 or n < 8:
                raise ValueError("El vídeo necesita al menos ocho fotogramas y duración conocida.")
            poses = [(i, round(n*i/8)/fps, 0, w/2,h/2, max(w,h)/400) for i in range(8)]
        for i,segundo,roll,cx,cy,zoom in poses:
            lector.set(cv2.CAP_PROP_POS_MSEC, segundo*1000)
            ok, frame = lector.read()
            if not ok:
                raise ValueError(f"No se pudo leer el segundo {segundo:g}.")
            if captura:
                im = align_frame(frame,roll,cx,cy,zoom)
                pose = (0 if i == 0 else -89,0,219,329,1)
            else:
                im = cv2.resize(frame,(max(1,round(w/zoom)),max(1,round(h/zoom))))
                pose = (i*45,0,im.shape[1]/2,im.shape[0]/2,1)
            yield i, im, foreground(im, calibrated=captura), pose
    finally:
        lector.release()


def reconstruir(video, perfil, altura, paso=2):
    captura = perfil == "captura-goku"
    vistas = list(leer_vistas(video, captura))
    if captura:
        from figura_desde_captura import esculpir
        return normalizar(esculpir(vistas), altura)
    limites = [(-204, 204)] * 3
    ejes = [np.arange(a, b, paso, dtype=np.float32) for a, b in limites]
    x, y = np.meshgrid(*ejes[:2], indexing="ij")
    volumen = np.empty((*x.shape, len(ejes[2])), np.float32)
    proyecciones = []
    for _, _, mascara, (yaw, pitch, cx, cy, margen) in vistas:
        distancia = (cv2.distanceTransform(mascara, cv2.DIST_L2, 5)
                     - cv2.distanceTransform(1 - mascara, cv2.DIST_L2, 5))
        derecha, arriba, _ = camera(yaw, pitch).astype(np.float32)
        u = cx + derecha[0] * x + derecha[1] * y
        v = cy - arriba[0] * x - arriba[1] * y
        proyecciones.append((distancia, u, v, arriba[2], margen))
    for i, z in enumerate(ejes[2]):
        cortes = [map_coordinates(d, [v - vz*z, u], order=1, cval=-500) + margen * .6
                  for d, u, v, vz, margen in proyecciones]
        # La vista frontal está registrada con mayor precisión. En el resto,
        # tolerar una silueta discordante evita amputar mechones o dedos.
        otras = np.partition(cortes[1:], 1, axis=0)
        volumen[:, :, i] = np.minimum(cortes[0], (otras[0] + otras[1]) / 2)
    campo = gaussian_filter(volumen, 1)
    grupos, cantidad = label(campo > 0)
    if not cantidad:
        raise ValueError("Las siluetas no comparten un volumen.")
    mayor = np.bincount(grupos.ravel())[1:].argmax() + 1
    campo[(grupos != mayor) & (campo > 0)] = -1
    vertices, caras, *_ = marching_cubes(np.pad(campo, 1, constant_values=-500),
                                           0, allow_degenerate=False)
    malla = trimesh.Trimesh((vertices-1)*paso + [e[0] for e in ejes], caras)
    malla.fix_normals()
    return normalizar(malla, altura)


def normalizar(malla, altura):
    malla.apply_scale(altura / malla.extents[2])
    centro = malla.bounds.mean(axis=0)
    malla.apply_translation([-centro[0], -centro[1], -malla.bounds[0, 2]])
    if not malla.is_volume:
        raise ValueError("La superficie reconstruida no encierra un volumen válido.")
    return malla


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("salida", type=Path)
    p.add_argument("--perfil", choices=["captura-goku", "giro"], default="captura-goku",
                   help="giro: objeto centrado, giro uniforme de 360 grados desde el frente")
    p.add_argument("--altura", type=float, default=120)
    a = p.parse_args()
    if not np.isfinite(a.altura) or a.altura <= 0:
        p.error("--altura debe ser positiva y finita")
    if a.salida.exists():
        p.error("La salida ya existe. Elige otro nombre.")
    malla = reconstruir(a.video, a.perfil, a.altura)
    datos = malla.export(file_type="stl")
    with a.salida.open("xb") as archivo:
        archivo.write(datos)


if __name__ == "__main__":
    main()
