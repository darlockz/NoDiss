# Banco de NoDiss · 20261117-203052

Modo auto, temperatura 0.6, duración total 3202.6 s.

43 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 126/129 (98 %) | 24.80 | 15.57 | 5.33 | 44.0 | 168 | 868 | 0 | 0 | 160 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 100 % |
| codigo-dificil | 95 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 3/3 |
| py-primos | 3/3 |
| py-contar-palabras | 3/3 |
| py-totales-csv | 3/3 |
| py-json-a-csv | 3/3 |
| py-clase-pila | 3/3 |
| py-argumentos | 3/3 |
| py-validar-email | 3/3 |
| py-top-ips | 3/3 |
| py-dias | 3/3 |
| sh-copia | 3/3 |
| sh-cuenta | 3/3 |
| html-pagina | 3/3 |
| c-suma | 3/3 |
| systemd-unidad | 3/3 |
| py-arreglar-media | 3/3 |
| py-arreglar-error | 3/3 |
| py-arreglar-logica | 3/3 |
| py-pasar-pruebas | 3/3 |
| sh-arreglar | 3/3 |
| py-anadir-funcion | 3/3 |
| py-renombrar | 3/3 |
| py-dos-turnos | 3/3 |
| py-ejecutar | 3/3 |
| archivo-largo | 3/3 |
| grande-arreglar | 3/3 |
| grande-ampliar | 3/3 |
| depurar-ejecutando | 3/3 |
| varios-archivos | 2/3 |
| desde-pruebas | 3/3 |
| app-tareas | 3/3 |
| algoritmo-cambio | 3/3 |
| dos-bugs | 3/3 |
| sh-organiza | 3/3 |
| csv-medias | 3/3 |
| regex-fechas | 1/3 |
| clase-agenda | 3/3 |
| recursion-aplanar | 3/3 |
| pruebas-fallan | 3/3 |
| sqlite-top | 3/3 |
| c-no-compila | 3/3 |
| escribir-pruebas | 3/3 |
| parser-duracion | 3/3 |

### Fallos

- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-1.\n' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-mtu3lozd/fechas.py", "content": "#!/usr/bin/env python), write_file({"path": "/home/nodiss/nodiss-bench-mtu3lozd/entrada.txt", "content": "Hoy es 5/3/2024 y m), run_code({"command": "cd /home/nodiss/nodiss-bench-mtu3lozd && python3 fechas.py entrada.txt salida). Respuesta: «Funciona correctamente. El script `fechas.py`:  - Recibe dos argumentos: archivo de entrada y archivo de salida. - Convierte fechas en formato `D/M/AAAA` o `DD/MM/AAAA` a `AAAA-MM-DD`. - Deja intacto »
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-mle3q4fi"}), read_file({"path": "/home/nodiss/nodiss-bench-mle3q4fi/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-mle3q4fi/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-mle3q4fi/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-mle3q4fi/tienda/carrito.py", "old_text": "    def tota), read_file({"path": "/home/nodiss/nodiss-bench-mle3q4fi/tienda/carrito.py"}), run_code({"command": "cd /home/nodiss/nodiss-bench-mle3q4fi && python3 -c \"\nfrom tienda.carrito i), edit_file({"old_text": "    def __init__(self):\n        self.lineas = []", "path": "/home/nodiss/no), edit_file({"old_text": "    def total_con_cupon(self):\n        total = self.total()\n        if get), run_code({"command": "cd /home/nodiss/nodiss-bench-mle3q4fi && python3 -c \"\nfrom tienda.carrito i), read_file({"path": "/home/nodiss/nodiss-bench-mle3q4fi/tienda/carrito.py"}). Respuesta: «Listo. He añadido a la clase `Carrito`:  - **`aplicar_cupon(codigo)`**: con `"DESC10"` devuelve `True` y marca el cupón como aplicado; con cualquier otro código devuelve `False`. Si ya se aplicó, vuel»
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1/2/1990.\n' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-ipcmvdfk/fechas.py", "content": "#!/usr/bin/env python), write_file({"path": "/home/nodiss/nodiss-bench-ipcmvdfk/entrada_test.txt", "content": "Hoy es 3/2/202), run_code({"command": "cd /home/nodiss/nodiss-bench-ipcmvdfk && python3 fechas.py entrada_test.txt s), edit_file({"old_text": "    # Patrón: D/M/AAAA o DD/MM/AAAA\n    patron = re.compile(r\"(\\d{1,2})/(), run_code({"command": "cd /home/nodiss/nodiss-bench-ipcmvdfk && python3 fechas.py entrada_test.txt s), trash({"path": "/home/nodiss/nodiss-bench-ipcmvdfk/entrada_test.txt"}), trash({"path": "/home/nodiss/nodiss-bench-ipcmvdfk/salida_test.txt"}). Respuesta: «Listo. El script convierte fechas `D/M/AAAA` o `DD/MM/AAAA` a `AAAA-MM-DD`, respetando los ceros a la izquierda y sin tocar cadenas que no sean fechas válidas.»
