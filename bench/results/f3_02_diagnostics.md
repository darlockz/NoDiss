# F3-02 · Consola con diagnósticos recuperables

A usa `clip` de NoDiss. B conserva íntegra la salida corta y agrupa síntomas reconocibles, con frecuencia y número de línea de la primera aparición. Una referencia global por traza permite recuperar el archivo íntegro en una lectura. Códigos explícitos primero. Los códigos no registrados quedan desconocidos. Los tokens se estiman con caracteres/4. La tabla mide texto plano.

| Traza | Entrada caracteres/tokens | A caracteres/tokens | B caracteres/tokens | Anotaciones A/B/total |
| --- | ---: | ---: | ---: | ---: |
| [unittest-sin-aislar](../../bench/results/continuidad/tests-sin-aislar.log) | 91693 / 22923.25 | 5737 / 1434.25 | 5996 / 1499.00 | 3/3/3 |
| [unittest-candidato](../../bench/results/continuidad/tests-candidato.log) | 37062 / 9265.50 | 5737 / 1434.25 | 5984 / 1496.00 | 2/4/4 |
| [banco-completo](../../bench/results/completo-3x-20261115.log) | 21252 / 5313.00 | 5737 / 1434.25 | 5675 / 1418.75 | 1/2/4 |
| [banco-repo](../../bench/results/continuidad/precision-decimal-WDLEur/banco-repo.log) | 7925 / 1981.25 | 5736 / 1434.00 | 579 / 144.75 | 0/1/1 |
| [servidor-archivado](../../bench/results/continuidad/local-20261123-234028/especialistas/Qwen3.5-4B-Q4_K_M/servidor.log) | 123453 / 30863.25 | 5738 / 1434.50 | 275 / 68.75 | 0/1/1 |
| [blender-candidato](../../salidas/elefante-render-01/comparacion/candidato/blender.log) | 23243 / 5810.75 | 5737 / 1434.25 | 407 / 101.75 | 2/4/4 |
| [blender-angulos](../../salidas/goku-denoise-8xC21QhJ/angulos-original.log) | 61857 / 15464.25 | 5737 / 1434.25 | 1222 / 305.50 | 2/3/3 |
| [fase2-control](../../bench/results/fase2_run1/ejecucion.log) | 3729 / 932.25 | 3729 / 932.25 | 3729 / 932.25 | 2/2/2 |

| Evidencia | A literal | B literal | B con recuperación | Total |
| --- | ---: | ---: | ---: | ---: |
| lineas_f3_01 | 56 | 102 | 373 | 373 |
| errores | 35 | 106 | 205 | 205 |
| rutas | 31 | 29 | 214 | 214 |
| codigos | 2 | 4 | 4 | 4 |
| anotaciones | 12 | 20 | 22 | 22 |

Totales del corpus en caracteres y tokens estimados, respectivamente. entrada: 370214 / 92553.50 · a: 43888 / 10972.00 · b: 23867 / 5966.75.

En las siete trazas largas, la mediana pasó de 5737 a 1222 caracteres (78.70 % menos). El JSON inicial se decodificó en 8/8. Al aplicar el recorte de 300 caracteres a salidas antiguas, el JSON quedó válido en 1/8 y la referencia completa siguió visible en 7/7 trazas largas. Esta prueba reproduce esa regla puntual con una envoltura JSON mínima, sin ejecutar el agente ni simular el descarte de turnos enteros.

**Decisión.** Descartar esta variante. Las anotaciones cubren síntomas representativos, no constituyen un inventario exhaustivo de causas. Los patrones pueden incluir texto citado en los logs.
