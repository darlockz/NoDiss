"""Perfil esculpido con puntos anatómicos anotados en la captura frontal de Goku."""
import cv2
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes


def esculpir(vistas):
    # Coordenadas de anotación en el recorte frontal: x, profundidad, fila.
    # La profundidad aumenta hacia la espalda. La escala lateral se estima
    # en la vista de perfil a la altura de la cabeza.
    _, frontal, mascara, _ = vistas[0]
    lateral = next(m for i, _, m, _ in vistas if i == 2)
    filas = np.flatnonzero(mascara.any(axis=1))
    escala = (filas[-1] - filas[0]) / 424
    def fila(v):
        return int(round(filas[0] + (v - 105) * escala))
    anchos = [np.count_nonzero(r) for r in lateral[fila(270):fila(345)]]
    fondo = np.median(anchos) / 200
    ys, xs = np.nonzero(mascara[fila(315):fila(360)])
    medio = (np.percentile(xs, 2) + np.percentile(xs, 98)) / 2
    paso = 1.65
    ejes = [np.arange(a, b, paso) for a, b in [(15, 400), (-160, 165), (75, 550)]]
    campo = np.full(tuple(map(len, ejes)), -40, np.float32)

    def ovalo(c, radios, exponente=2):
        c = np.array(c, dtype=float)
        r = np.array(radios, dtype=float)
        c[0] = medio + (c[0]-213)*escala
        c[1] *= fondo
        c[2] = filas[0] + (c[2]-105)*escala
        r *= [escala, fondo, escala]
        sl = tuple(slice(np.searchsorted(e, v-rr-5), np.searchsorted(e, v+rr+5))
                   for e, v, rr in zip(ejes, c, r))
        coords = np.ix_(*(e[s] for e, s in zip(ejes, sl)))
        d = sum(abs((u-v)/rr)**exponente for u,v,rr in zip(coords,c,r))
        sub = campo[sl]
        np.maximum(sub, (1-d**(1/exponente))*min(r), out=sub)

    def curva(inicio, control, fin, radio, punta=False):
        a,b,c = np.array([inicio,control,fin], dtype=float)
        for t in np.linspace(0,1,45):
            centro = (1-t)**2*a + 2*t*(1-t)*b + t*t*c
            factor = max(.055,(1-t*t)**.85) if punta else 1
            ovalo(centro,np.asarray(radio)*factor)

    # Calzado, perneras, torso girado, cinturón y brazos según la pose.
    for x, y, rodilla, pie, ancho in [(172,5,179,169,24),(257,-14,253,270,36)]:
        ovalo((pie,y-8,519),(ancho,26,9),3)
        ovalo((pie,y-12,513),(ancho*.93,24,13))
        ovalo((pie,y-12,516),(ancho*.97,27,4),3)
        curva((x,y,509),(x,y,498),(rodilla,y,477),(17,18,10))
        ovalo((x,y,501),(18,19,5))
        ovalo((rodilla,y,479),(20,20,7))
        curva((rodilla,y,464),(rodilla,y,450),(212,y+4,441),(25,23,19))
    ovalo((202,5,430),(31,25,22))
    ovalo((201,4,428),(32,26,8))
    curva((201,4,422),(207,3,402),(220,3,385),(31,24,15))
    for x in (193,240):
        curva((x,-12,383),(214,-21,398),(219,-23,409),(5,5,5))
    curva((197,-9,396),(194,-19,415),(209,-28,430),(15,14,14))
    curva((209,-28,430),(219,-36,444),(235,-38,449),(11,12,11))
    ovalo((220,-34,438),(12,14,12))
    ovalo((240,-39,451),(16,14,12))
    for j in range(4):
        ovalo((233+5*j,-48,452-1.5*j),(4,5,6))
    curva((240,8,394),(252,11,405),(262,7,393),(11,12,10))
    ovalo((261,5,386),(12,10,13))
    curva((263,4,392),(273,1,397),(273,1,403),(4,4,4))
    # Cabeza y casquete. Los ojos se localizan en sus regiones de piel.
    ovalo((215,0,309),(94,84,73),2.8)
    ovalo((210,9,274),(100,88,73))
    for x in (121,306):
        ovalo((x,0,320),(14,14,20))
    gris = cv2.cvtColor(frontal,cv2.COLOR_BGR2GRAY)
    for x in (182,284):
        x0 = int(medio+(x-213)*escala-14*escala)
        y0 = fila(318)
        yy,xx = np.nonzero(gris[y0:fila(340),x0:x0+round(28*escala)] < 45)
        ox = 213+(x0+np.mean(xx)-medio)/escala if len(xx) else x
        oy = 105+(y0+np.mean(yy)-filas[0])/escala if len(yy) else 329
        # Profundidad de la mejilla evaluada en el centro del ojo.
        cara = 84*max(.01,1-abs((ox-215)/94)**2.8-abs((oy-309)/73)**2.8)**(1/2.8)
        ovalo((ox,-cara+1,oy),(15,8,16))
        signo = 1 if x<210 else -1
        curva((ox-12*signo,-cara+3,300),(ox,-cara-3,300),
              (ox+18*signo,-cara-7,314),(4,4,4),True)
    ovalo((235,-82,347),(5,7,8))
    # Mechones: las puntas exteriores se ajustan al borde real de la máscara.
    contornos,_ = cv2.findContours(mascara,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    borde = max(contornos,key=cv2.contourArea).reshape(-1,2)
    def pelo(a,b,c,r,exterior=True):
        if exterior:
            px = medio+(c[0]-213)*escala
            vecino = borde[np.argmin((borde[:,0]-px)**2+(borde[:,1]-fila(c[2]))**2)]
            c = (213+(vecino[0]-medio)/escala,c[1],105+(vecino[1]-filas[0])/escala)
        curva(a,b,c,r,True)
    pelo((161,18,236),(125,34,149),(191,35,105),(33,32,33))
    pelo((216,21,224),(209,20,165),(263,25,143),(28,30,28))
    pelo((131,20,265),(88,30,248),(84,42,183),(27,30,28))
    pelo((280,21,257),(310,25,255),(335,42,220),(25,25,24))
    for a,b,c,r in [
        ((128,12,278),(87,21,294),(50,33,264),24),
        ((132,21,319),(99,36,332),(69,45,315),17),
        ((297,12,281),(330,20,287),(361,34,254),22),
        ((299,16,308),(320,18,312),(340,33,283),15)]:
        pelo(a,b,c,(r,r,r))
    for x,tx,y in [(154,130,307),(178,207,316),(213,218,303),(248,270,306),(275,307,296)]:
        pelo((x,-42,237),(x-23 if x<220 else x+15,-93,272),
             (tx,-82 if 140<tx<290 else -59,y),(23,24,27),False)
    for x,tx,y in [(157,143,263),(210,197,235),(255,278,253),(175,158,311),(247,269,309)]:
        pelo((x,67,275),(x,83,276),(tx,100,y),(22,17,23),False)
    # Separar el nivel cero de los nodos evita caras de área casi nula en STL.
    suave = gaussian_filter(campo, .85)
    suave = np.where(suave >= 0, np.maximum(.015, suave), np.minimum(-.015, suave))
    vertices,faces,*_ = marching_cubes(suave,0,allow_degenerate=False)
    x,y,v = (vertices*paso+[e[0] for e in ejes]).T
    mesh = trimesh.Trimesh(np.column_stack((x,y,-v)),faces)
    # La pose de la captura es tres cuartos. Orientar la mirada hacia -Y.
    mesh.apply_scale([1.098, 1.114, 1.0])
    mesh.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(-8.1), [0,0,1]))
    mesh.fix_normals()
    return mesh
