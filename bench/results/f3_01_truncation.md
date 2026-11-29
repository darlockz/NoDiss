# F3-01 · Recorte de salidas de consola

Presupuesto por salida de 6000 caracteres. A ejecuta `clip` de `src/nodiss/tools.py` sobre texto de consola. B conserva hasta 12 líneas iniciales, 8 finales y las coincidencias de diagnóstico en orden original. Los huecos se indican por número de líneas.

Al superar el presupuesto, B prioriza cabecera y cola, después los diagnósticos del final hacia el principio, con los marcos `File` al final de la selección. Se mide cada línea diagnóstica completa por texto exacto y una sola vez por muestra. Las salidas cortas pasan íntegras en ambos formatos. Los tokens se estiman dividiendo caracteres por cuatro.

El corpus contiene siete trazas largas y un control corto de Fase 2. Son logs reales archivados, incluidos logs de ejecuciones simuladas del banco. El ensayo evalúa texto plano y deja fuera la serialización JSON y el recorte adicional del historial compacto.

| Muestra | Caracteres de entrada | Diagnósticos únicos | A caracteres | A tokens | A retenidos | B caracteres | B tokens | B retenidos | Desborde B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [unittest-sin-aislar](../../bench/results/continuidad/tests-sin-aislar.log) | 91693 | 275 | 5737 | 1434.25 | 23 (8.36 %) | 6000 | 1500.00 | 47 (17.09 %) | Sí |
| [unittest-candidato](../../bench/results/continuidad/tests-candidato.log) | 37062 | 73 | 5737 | 1434.25 | 17 (23.29 %) | 5989 | 1497.25 | 25 (34.25 %) | Sí |
| [banco-completo](../../bench/results/completo-3x-20261115.log) | 21252 | 8 | 5737 | 1434.25 | 3 (37.50 %) | 5963 | 1490.75 | 4 (50.00 %) | Sí |
| [banco-repo](../../bench/results/continuidad/precision-decimal-WDLEur/banco-repo.log) | 7925 | 1 | 5736 | 1434.00 | 0 (0.00 %) | 1432 | 358.00 | 1 (100.00 %) | — |
| [servidor-archivado](../../bench/results/continuidad/local-20261123-234028/especialistas/Qwen3.5-4B-Q4_K_M/servidor.log) | 123453 | 3 | 5738 | 1434.50 | 0 (0.00 %) | 2508 | 627.00 | 3 (100.00 %) | — |
| [blender-candidato](../../salidas/elefante-render-01/comparacion/candidato/blender.log) | 23243 | 0 | 5737 | 1434.25 | 0 (—) | 1663 | 415.75 | 0 (—) | — |
| [blender-angulos](../../salidas/goku-denoise-8xC21QhJ/angulos-original.log) | 61857 | 0 | 5737 | 1434.25 | 0 (—) | 1639 | 409.75 | 0 (—) | — |
| [fase2-control](../../bench/results/fase2_run1/ejecucion.log) | 3729 | 13 | 3729 | 932.25 | 13 (100.00 %) | 3729 | 932.25 | 13 (100.00 %) | — |

| Agregado | Muestras | Diagnósticos únicos | A caracteres | A tokens | A retenidos | B caracteres | B tokens | B retenidos | Reducción de mediana |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Corpus completo | 8 | 373 | 43888 | 10972.00 | 56 (15.01 %) | 28923 | 7230.75 | 93 (24.93 %) | 45.64 % |
| Salidas largas | 7 | 360 | 40159 | 10039.75 | 43 (11.94 %) | 25194 | 6298.50 | 80 (22.22 %) | 56.28 % |

La mediana de las salidas largas pasó de 5737 a 2508 caracteres. La auditoría de Fase 3 exige reducir la mediana al menos un 25 % y retener todos los diagnósticos antes de llevar la variante a una evaluación con el 4B.
