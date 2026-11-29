# La laptop como nodo de memoria

Idea: la laptop (ASUS TUF FX506LH: GTX 1650 de 4 GB, i5-10300H, **16 GB** de RAM) no ejecuta
NoDiss ni ningún modelo por su cuenta. Arranca un Debian mínimo, sin escritorio, que solo
ejecuta `ggml-rpc-server` de llama.cpp: presta su VRAM y su RAM al PC por un cable Ethernet. El
PC la ve como dos dispositivos más (`RPC0` = su gráfica, `RPC1` = su RAM).

Para qué: **Qwen3.6-35B-A3B** (MoE: 35B en total, 3B activos por token, 40 capas, 256 expertos
de los que usa 8, atención completa una de cada cuatro capas; orientado a programar). En
`UD-IQ4_XS` ocupa 16,5 GiB. El 4B y el 9B no cambian: siguen enteros en la gráfica del PC.

## Velocidad medida (17-11, llama-bench, prompt de 2048 y 128 generados, caché KV q8_0)

| Reparto | Lee el prompt | Genera |
|---|---|---|
| Solo el PC, todo en la gráfica y los expertos de 26 capas en la RAM | no cabe (sin memoria al reservar el cálculo) | |
| PC + gráfica y RAM de la laptop (`-ts 7/3.3/8`, 17 capas en el i5) | 64 tok/s | 12 tok/s |
| PC + gráfica de la laptop (7 últimas capas), expertos de 20 capas en la RAM del PC | 520 tok/s | 30 tok/s |
| **Solo el PC**, expertos de 30 capas en su RAM (`--n-cpu-moe 30`) | 463 tok/s | **44,5 tok/s** |
| (referencia) 9B entero en la gráfica | | ~68 tok/s |

Conclusiones:
- Calcular capas en el procesador de la laptop, a través de la red, hunde la velocidad.
- Para un MoE, el mejor sitio de los expertos es la RAM del PC: para leer el prompt, llama.cpp sube
  esos pesos a la gráfica por PCIe en cada bloque, cosa que no puede hacer con la RAM de la laptop.
- La laptop resta velocidad al generar (cada token va y vuelve por el cable: ping de ~1,2 ms fijo, y
  la GTX 1650 es lenta), pero libera ~4 GB de la RAM del PC. Solo compensa si la RAM del PC escasea.
- El 35B tarda ~13 s en cargarse (el 9B, 1-2 s): cada cambio 4B ↔ 35B en el modo router cuesta eso.

Pendiente: aciertos del 35B frente al 9B (banco código ×3 y proyecto ×5, en marcha).

## Cómo está montado

| | PC | Laptop |
|---|---|---|
| Dirección en el cable | 10.77.0.1 (conexión `nodiss-nodo` de NetworkManager, sin puerta de enlace) | 10.77.0.2 (systemd-networkd) |
| Internet | sigue por Wi-Fi | no hace falta |
| Qué ejecuta | `llama-server --rpc 10.77.0.2:50052` (en el modo router, solo en el preset del modelo que lo use) | `ggml-rpc-server -d CUDA0,CPU -t 4 --host 10.77.0.2 --port 50052` (servicio `nodiss-rpc`) |
| llama.cpp | 5676dfb con `GGML_RPC=ON`, CUDA sm_120, nativo (`~/nodiss-llama-rpc/build`) | 5676dfb con RPC, **sin -march=native** (el PC tiene AVX-512 y el i5 no: «Illegal instruction»), CUDA sm_75 (`build-nodo`) |

El protocolo RPC exige la misma versión en los dos lados. `rpc-server` no tiene autenticación:
escucha solo en la dirección del cable, que no sale a ninguna otra red.

Problemas encontrados y resueltos:
- **Caché de pesos (`-c`) quitada**: guardaba en el USB cada tensor recibido y el USB escribe tan
  lento que la carga se quedó bloqueada 41 min. Sin ella, cada carga manda los pesos por el cable
  (a 122 MB/s, el máximo de 1 Gbps).
- **Ahorro de energía del cable (EEE) apagado** en los dos lados (servicio `nodiss-eee` en la
  laptop; en el PC, un script de NetworkManager al conectar `nodiss-nodo`: `sudo sh scripts/pc-nodo.sh`): el enlace se cortaba y
  renegociaba, una vez a 100 Mbps. Desde que está apagado, estable aun con la tapa cerrada.
- **Tapa cerrada**: logind la ignora (`HandleLidSwitch=ignore`); la laptop no se suspende.
- Actualizaciones automáticas de apt desactivadas (sin internet se quedaban colgadas).

## Preparar el disco de la laptop (lo hace el PC)

0. Lado del PC, una vez: `sudo sh scripts/pc-nodo.sh` (conexión `nodiss-nodo` y EEE apagado).

1. Conecta al PC el disco que vaya a usar la laptop (un USB o un SSD con adaptador). **Se borra entero.**
2. `sudo sh scripts/nodo-memoria.sh /dev/sdX` (el script se niega a tocar el disco del sistema).
   Construye el sistema en `/var/tmp/nodiss-nodo` y lo copia de una vez (dpkg escribiendo directo
   en un USB lento iba a ~40 s por paquete). Instala Debian 13 mínimo, el driver 620 de NVIDIA (el
   550 de Debian no vale con CUDA 13), `ggml-rpc-server` con cudart y cublas, SSH con la clave del
   PC, la red del cable y el servicio que apaga EEE.
3. En la BIOS de la laptop (F2 al encender): Security → Secure Boot Control → Disabled (el
   módulo de NVIDIA no va firmado). Arranca desde el USB (F8 o Esc da el menú de arranque).
4. Une la laptop y el PC con el cable Ethernet. No hace falta pantalla ni teclado después; puede
   estar cerrada, mejor enchufada.
5. Desde el PC: `ssh nodiss@10.77.0.2`.

## Estado

- [x] USB preparado y laptop funcionando como nodo (17-11).
- [x] Velocidad medida (tabla de arriba).
- [ ] Aciertos del 35B frente al 9B.
- [ ] Si compensa: `nodiss-llm` con `--models-preset` (35B con `n-cpu-moe`), RPC solo si se usa la
      laptop (y entonces `IPAddressAllow=10.77.0.0/24` en el servicio, que hoy solo deja localhost).
