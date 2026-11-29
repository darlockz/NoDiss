# S-02 · Resumen de consola con referencias tras compactar

A es el recorte vigente de F3-01. El candidato agrupa síntomas por las reglas de F3-02 y muestra la primera aparición y la frecuencia. Para los resultados del banco conserva el diagnóstico anterior a «Llamadas». Prioriza códigos explícitos y resúmenes de fallo. Las 22 anotaciones de F3-02 se usan solo para puntuar.

Cada registro lleva la ruta relativa y el rango de bytes [inicio, fin). El resumen tiene un presupuesto de 6000 caracteres, incluido el JSON. Para el historial antiguo, se decodifica el resumen y se vuelven a serializar campos completos hasta 300 caracteres. Los tokens se estiman con caracteres/4.

| Traza | Entrada bytes/tokens | A JSON bytes/tokens | Resumen JSON bytes/tokens | Compacto JSON bytes/tokens | Accionables resumen | Accionables compacto | Referencias válidas/total | Evidencia íntegra |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [unittest-sin-aislar](../../bench/results/continuidad/tests-sin-aislar.log) | 91697 / 22923.25 | 5907 / 1476.00 | 5982 / 1495.50 | 257 / 64.25 | 3/3 (100.00 %) | 1/3 (33.33 %) | 1/1 | Sí |
| [unittest-candidato](../../bench/results/continuidad/tests-candidato.log) | 37279 / 9265.50 | 5870 / 1465.75 | 6045 / 1493.25 | 287 / 71.75 | 4/4 (100.00 %) | 1/4 (25.00 %) | 1/1 | Sí |
| [banco-completo](../../bench/results/completo-3x-20261115.log) | 21356 / 5313.00 | 6003 / 1492.75 | 1053 / 262.00 | 293 / 73.25 | 4/4 (100.00 %) | 1/4 (25.00 %) | 1/1 | Sí |
| [banco-repo](../../bench/results/continuidad/precision-decimal-WDLEur/banco-repo.log) | 8035 / 1981.25 | 5960 / 1470.00 | 708 / 175.25 | 264 / 65.75 | 1/1 (100.00 %) | 0/1 (0.00 %) | 1/1 | Sí |
| [servidor-archivado](../../bench/results/continuidad/local-20261123-234028/especialistas/Qwen3.5-4B-Q4_K_M/servidor.log) | 123453 / 30863.25 | 5805 / 1451.25 | 329 / 82.25 | 144 / 36.00 | 1/1 (100.00 %) | 0/1 (0.00 %) | 1/1 | Sí |
| [blender-candidato](../../salidas/elefante-render-01/comparacion/candidato/blender.log) | 23243 / 5810.75 | 5805 / 1451.25 | 551 / 137.75 | 291 / 72.75 | 4/4 (100.00 %) | 2/4 (50.00 %) | 1/1 | Sí |
| [blender-angulos](../../salidas/goku-denoise-8xC21QhJ/angulos-original.log) | 61857 / 15464.25 | 5806 / 1451.50 | 1636 / 409.00 | 277 / 69.25 | 3/3 (100.00 %) | 2/3 (66.67 %) | 1/1 | Sí |
| [fase2-control](../../bench/results/fase2_run1/ejecucion.log) | 3747 / 932.25 | 3798 / 945.00 | 3854 / 959.00 | 239 / 59.75 | 2/2 (100.00 %) | 2/2 (100.00 %) | 1/1 | Sí |

El corpus pasa de 370667 / 92553.50 bytes/tokens estimados en bruto a 20158 / 5014.00 en el resumen JSON y 2052 / 512.75 al compactar.
En las siete trazas largas la mediana de caracteres baja un 81.73 % frente al recorte A en texto plano (5737 → 1048, contando el JSON del candidato).
Accionables visibles en A, resumen y compacto, respectivamente. 12/22 (54.55 %), 22/22 (100.00 %) y 9/22 (40.91 %).
El JSON compacto es válido en 8/8 trazas.
La referencia sale del JSON compacto y permite recuperar byte a byte 8/8 archivos con una lectura por traza. Se recuperan 373/373 líneas diagnósticas únicas de F3-01.

**Veredicto offline.** Éxito. El criterio exige una reducción de al menos 25 %, salida corta íntegra en el resumen inicial, todas las anotaciones visibles en ese resumen, JSON válido y recuperación exacta desde cada referencia compactada dentro del presupuesto. La retención visible en el historial compacto se mide por separado. El ensayo cubre la compactación de un registro, con el turno presente.
