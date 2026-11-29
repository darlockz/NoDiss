# Registro de experimentos

| ID | Fase | Hipótesis | Cambio | Métrica antes | Métrica después | Conclusión | Cómo revertir |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E0 | Paso 0 | La copia contiene todos los archivos del original con el mismo contenido. | Comparación de solo lectura con `diff -rq /home/nodiss/faro-os /home/nodiss/Desktop/working/faro-os` antes de editar la documentación. | Sin comparación registrada. | Código 1. El índice `.git/index` difiere. Solo en la copia estaban `.agents`, `.aws`, `.codex`, `EXPERIMENTS.md`, `PLAN.md` y `PRIORITIES.md`. | Al ignorar `.git`, todos los archivos del original tenían equivalente con el mismo contenido en la copia. Los elementos adicionales se conservaron. | La comparación fue de solo lectura. |
