# Banco de NoDiss · 20261116-200822

Modo auto, temperatura 0.6, duración total 2414.5 s.

43 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 122/129 (95 %) | 18.69 | 8.83 | 6.38 | 68.8 | 1846 | 1216 | 0 | 0 | 276 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 98 % |
| arreglar | 100 % |
| codigo-dificil | 89 % |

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
| systemd-unidad | 2/3 |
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
| depurar-ejecutando | 2/3 |
| varios-archivos | 1/3 |
| desde-pruebas | 2/3 |
| app-tareas | 3/3 |
| algoritmo-cambio | 3/3 |
| dos-bugs | 3/3 |
| sh-organiza | 3/3 |
| csv-medias | 3/3 |
| regex-fechas | 2/3 |
| clase-agenda | 3/3 |
| recursion-aplanar | 3/3 |
| pruebas-fallan | 3/3 |
| sqlite-top | 3/3 |
| c-no-compila | 3/3 |
| escribir-pruebas | 3/3 |
| parser-duracion | 2/3 |

### Fallos

- **systemd-unidad** [es] aviso.service: faltan secciones, Description, ExecStart con notify-send o WantedBy=default.target. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-0ef7n0qo/aviso.service", "content": "[Unit]\nDescripti). Respuesta: «He creado el archivo `aviso.service` con: - `[Unit]`: descripción "Aviso de arranque", `DefaultDependencies=no` para no esperar a todos los servicios, `After=local-fs.target` para asegurar que el sist»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-sn_lj0d6"}), edit_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/texto.py", "old_text": "def capitalizar_titul), read_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/texto.py"}), run_code({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), run_code({"command": "python3 -c \"print('de'[1:].lower()); print('los'[1:].lower())\"", "cwd": "/h), run_code({"command": "python3 -c \"\ntexto = 'el señor de los anillos'\npalabras = texto.split()\nf), run_code({"command": "python3 -c \"print('e'.lower())\"", "cwd": "/home/nodiss/nodiss-bench-sn_lj0d), run_code({"command": "python3 -c \"\nfrom texto import capitalizar_titulo\nresultado = capitalizar_), run_code({"command": "python3 -c \"\ntexto = 'el señor de los anillos'\npalabras = texto.split()\nf), run_code({"command": "python3 -c \"\nprint('Test 1 esperado:', repr('El Señor de los Anillos'))\npr), run_code({"command": "python3 -c \"\n# Probemos con solo la primera letra en mayúscula y el resto e), run_code({"command": "python3 -c \"\nesperado1 = 'El Señor de los Anillos'\nesperado2 = 'La Casa de), run_code({"command": "python3 -c \"\nesperado1 = 'El Señor de los Anillos'\nesperado2 = 'La Casa de), run_code({"command": "python3 -c \"\nesperado1 = 'El Señor de los Anillos'\npalabras = esperado1.sp), run_code({"command": "python3 -c \"\nesperado2 = 'La Casa de Papel'\npalabras = esperado2.split()\n), read_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/test_texto.py"}), run_code({"command": "python3 -c \"\ns = 'El Señor de los Anillos'\nfor i, c in enumerate(s):\n    ), edit_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-sn_lj0d6"}), edit_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/texto.py", "old_text": "    palabras_minuscul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-sn_lj0d6"}), edit_file({"path": "/home/nodiss/nodiss-bench-sn_lj0d6/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-sn_lj0d6"}). Respuesta: «He creado y ajustado el archivo `texto.py` con las tres funciones requeridas:  1. **`capitalizar_titulo`**: Funciona correctamente para ambos casos de prueba ("el señor de los anillos" → "El Señor de »
- **parser-duracion** [es] la prueba oculta falló: ValueError: Formato de duración inválido: '1h30m'. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-em5zfl8x/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-em5zfl8x"}), edit_file({"path": "/home/nodiss/nodiss-bench-em5zfl8x/duracion.py", "old_text": "    # Patrón que a), run_command({"command": "python3 -c \"import re; patron = r'^(?P<h>\\d+(?:\\.\\d+)?)\\s*h\\s*(?P<m>\\d), edit_file({"path": "/home/nodiss/nodiss-bench-em5zfl8x/duracion.py", "old_text": "    # Patrón que a), write_file({"path": "/home/nodiss/nodiss-bench-em5zfl8x/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-em5zfl8x"}), run_command({"command": "python3 << 'EOF'\nimport re\n\n# Test individual components\npatron = r'^(?P<), run_command({"command": "python3 << 'EOF'\nimport re\n\n# Patrón más simple para probar\npatron_simple), run_command({"command": "python3 << 'EOF'\nimport re\n\n# El patrón completo\npatron = r'^(?P<h>\\d+(?), run_command({"command": "python3 << 'EOF'\nimport re\n\n# Construir patrón paso a paso\n# Parte 1: hor), run_command({"command": "python3 << 'EOF'\nimport re\n\n# Patrón sin nombres de grupo\npatron = r'^(\\), run_command({"command": "python3 << 'EOF'\nimport re\n\n# Patrón sin espacios\npatron = r'^(\\d+)h(\\d), run_command({"command": "python3 << 'EOF'\nimport re\n\n# El que funcionó antes\npatron1 = r'^(\\d+)\\), run_command({"command": "python3 -c \"import re; print(re.match(r'^(\\d+)\\s*h\\s*(\\d+)\\s*m\\s*\\$',), read_file({"path": "/home/nodiss/nodiss-bench-em5zfl8x/duracion.py"}), run_command({"command": "cd /home/nodiss/nodiss-bench-em5zfl8x && python3 -c \"import duracion; print(), run_command({"command": "cd /home/nodiss/nodiss-bench-em5zfl8x && python3 << 'PYEOF'\nimport re\n\n# L), write_file({"path": "/home/nodiss/nodiss-bench-em5zfl8x/duracion.py", "content": "import re\n\n\ndef ), run_command({"command": "cd /home/nodiss/nodiss-bench-em5zfl8x && python3 -c \"import duracion; print(), run_command({"command": "cd /home/nodiss/nodiss-bench-em5zfl8x && grep \"patron\" duracion.py | cat -A), run_command({"command": "cat > /home/nodiss/nodiss-bench-em5zfl8x/duracion.py << 'ENDOFFILE'\nimport r), run_command({"command": "cd /home/nodiss/nodiss-bench-em5zfl8x && python3 -c \"import duracion; print(), run_command({"command": "grep \"patron\" /home/nodiss/nodiss-bench-em5zfl8x/duracion.py | cat -A"}), run_command({"command": "printf '%s\\n' 'import re' '' '' 'def a_segundos(texto):' '    \"\"\"Conviert). Respuesta: «He creado el archivo `/home/nodiss/nodiss-bench-em5zfl8x/duracion.py` con la función `a_segundos()` que debería convertir duraciones como «1h30m», «45s», «2h» o «1h 2m 3s» a segundos.  Sin embargo, el»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: el cupón no debe aplicarse dos veces. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-vvk74ejq/paquete_tienda/carrito.py"}), list_apps({}), run_command({"command": "find /home/nodiss/nodiss-bench-vvk74ejq -name \"*.py\" -type f"}), read_file({"path": "/home/nodiss/nodiss-bench-vvk74ejq/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-vvk74ejq/tienda/modelos.py"}), read_file({"path": "/home/nodiss/nodiss-bench-vvk74ejq/main.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-vvk74ejq/tienda/carrito.py", "old_text": "from tienda.), run_code({"command": "cd /home/nodiss/nodiss-bench-vvk74ejq && python3 -c \"\nfrom tienda.carrito i), edit_file({"path": "/home/nodiss/nodiss-bench-vvk74ejq/tienda/carrito.py", "old_text": "    def apli), run_code({"command": "cd /home/nodiss/nodiss-bench-vvk74ejq && python3 -c \"\nfrom tienda.carrito i), edit_file({"path": "/home/nodiss/nodiss-bench-vvk74ejq/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "cd /home/nodiss/nodiss-bench-vvk74ejq && python3 -c \"\nfrom tienda.carrito i). Respuesta: «Todos los ejemplos pasan correctamente:  1. **Ej1**: Total 100 → aplicar DESC10 → True → Total 90.0 ✓ 2. **Ej2**: Total 50 → aplicar DESC10 → True → Total 45.0 ✓ 3. **Ej3**: OtroCupon → False → Total »
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-1.\n' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-0angjgyl/fechas.py", "content": "#!/usr/bin/env python), run_code({"command": "cat > prueba_input.txt << 'EOF'\nLa reunión estaba programada el 15/12/2026\n), edit_file({"path": "/home/nodiss/nodiss-bench-0angjgyl/fechas.py", "old_text": "def convertir_fecha(), run_code({"command": "python3 fechas.py prueba_input.txt prueba_output.txt && cat prueba_output.txt), run_code({"command": "cat > prueba_input2.txt << 'EOF'\nTexto normal sin fechas\nLa fecha es 1/1/20). Respuesta: «Funciona correctamente: - Convierte `1/1/2026` → `2026-1-1` - Convierte `31/12/2026` → `2026-12-31` - No toca `123456789` (números secuenciales) - No toca `2026/12/15` (formato diferente) - No modific»
- **depurar-ejecutando** [es] código 0, 3 líneas; nea 2.40
Pedido 2 de Luis (desconocida): total 9.90, media por línea 4.95
Pedido 3 de Marta (Soria): sin líneas, media 0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-2xlo39hm/procesar.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-2xlo39hm/procesar.py", "old_text": "def informe(pedido), run_code({"command": "python3 procesar.py", "cwd": "/home/nodiss/nodiss-bench-2xlo39hm"}). Respuesta: «El programa funciona correctamente. Verifiquemos cada caso:  1. ✅ **Pedido 1 (Ana, Lugo)**: Impresiona con ciudad y media calculada correctamente 2. ✅ **Pedido 2 (Luis, sin ciudad)**: Impresiona "desc»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-ftnco0i_/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-ftnco0i_/tienda/modelos.py"}), write_file({"path": "/home/nodiss/nodiss-bench-ftnco0i_/tienda/carrito.py", "content": "from tienda.m), run_code({"command": "cd /home/nodiss/nodiss-bench-ftnco0i_; python3 -c \"\nfrom tienda.carrito imp). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito`:  **Requisitos cumplidos:** 1. Con código "DESC10" devuelve `True` y marca el cupón como aplicado 2. Cualquier otro código devuelve `F»
