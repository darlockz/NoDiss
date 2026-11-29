# Banco de NoDiss · 20261118-010217

Modo auto, temperatura 0.6, duración total 4228.3 s.

43 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 127/129 (98 %) | 32.75 | 16.72 | 5.33 | 42.7 | 169 | 1152 | 5 | 0 | 174 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 98 % |
| arreglar | 100 % |
| codigo-dificil | 98 % |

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
| sh-copia | 2/3 |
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
| varios-archivos | 3/3 |
| desde-pruebas | 3/3 |
| app-tareas | 3/3 |
| algoritmo-cambio | 3/3 |
| dos-bugs | 3/3 |
| sh-organiza | 3/3 |
| csv-medias | 2/3 |
| regex-fechas | 3/3 |
| clase-agenda | 3/3 |
| recursion-aplanar | 3/3 |
| pruebas-fallan | 3/3 |
| sqlite-top | 3/3 |
| c-no-compila | 3/3 |
| escribir-pruebas | 3/3 |
| parser-duracion | 3/3 |

### Fallos

- **csv-medias** [es] no existe medias.py. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-fwbi72lc/medias.py"}), read_file({"path": "/home/nodiss/nodiss-bench-fwbi72lc/medias.py"}), read_file({"path": "/home/nodiss/nodiss-bench-fwbi72lc/medias.py"}), read_file({"path": "/home/nodiss/nodiss-bench-fwbi72lc/medias.py"}). Respuesta: «No se pudo completar la acción. No se logró escribir el archivo `medias.py` ni verificar el contenido de `notas.csv`. No se realizaron cambios ni pruebas.»
- **sh-copia** [es] destino contiene [] cp: cannot stat '/home/nodiss/nodiss-bench-ajsrdezb/*.txt': No such file or directory. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-ajsrdezb/copia.sh", "content": "#!/bin/bash\n\n# Direc), run_command({"command": "chmod +x /home/nodiss/nodiss-bench-ajsrdezb/copia.sh"}). Respuesta: «He creado el script `copia.sh` en `/home/nodiss/nodiss-bench-ajsrdezb/` y le he dado permisos de ejecución. El script:  1. Usa el directorio donde se encuentra el script como base. 2. El origen es el »
