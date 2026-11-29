# Qué modelo usar y por qué

Investigación hecha el 12 de noviembre de 2026. Las cifras de benchmarks son
las que publican los fabricantes o los sitios citados; ninguna la medí yo.
Este campo cambia cada pocos meses: conviene repetir la revisión antes de
fijar una versión.

## Qué se le pide al modelo

Un «piloto automático» del sistema no necesita escribir bien: necesita
**elegir la herramienta correcta y rellenar sus argumentos sin errores**, varias
veces seguidas, y caber en el equipo. Los criterios, por orden:

1. Fiabilidad en llamadas a herramientas (tool calling) y tareas de varios pasos.
2. Caber entero en 8 GB de VRAM con contexto suficiente para un bucle de agente.
3. Licencia que permita redistribuirlo dentro de una distro.
4. Buen soporte en un motor que se pueda integrar como servicio del sistema.
5. Español.

## Candidatos para 8 GB de VRAM

| Modelo | Archivo Q4 | Licencia | Tool calling | Veredicto |
|---|---|---|---|---|
| **Qwen3.5-9B** | 5.6–5.7 GB | Apache 2.0 | BFCL-V4 66.1 y TAU2-Bench 79.1 (cifras de Qwen) | **Elegido** |
| Qwen3.5-4B | 2.7 GB | Apache 2.0 | TAU2-Bench 79.9 (cifra de Qwen) | Reserva para equipos con menos memoria |
| Gemma 4 12B | 7.1 GB | Apache 2.0 | Nativo | No deja sitio para contexto en 8 GB |
| Gemma 4 E4B | 4.6–5.0 GB | Apache 2.0 | Nativo | Alternativa si se quiere audio e imagen |
| Granite 4.2 8B | 5.4 GB | Apache 2.0 | BFCL v4 52.39 (cifra de IBM) | Por debajo de Qwen en el mismo tamaño |
| Ministral 3 8B | 5.2 GB | Apache 2.0 | Nativo, sin cifras publicadas | Sin datos para preferirlo |
| MiMo-V2.6 9B | 6.6 GB | MIT | Destilado de Qwen 9B, de noviembre de 2026 | Demasiado nuevo; vigilar |
| gpt-oss-20b | 12.1 GB | Apache 2.0 | Nativo | No cabe |

Por qué Qwen3.5-9B:

- Es la recomendación que más se repite para 8 GB en las guías de octubre y
  noviembre de 2026, y la RTX 5060 aparece nombrada en ese escalón.
- En pruebas publicadas con una RTX 3070 de 8 GB corre entero en GPU a
  54–58 tokens/s y ocupa unos 7 GB con 32K de contexto.
- Las generaciones más nuevas de Qwen (3.6 y 3.8) no tienen modelos abiertos
  por debajo de 27B, así que 3.5 sigue siendo la última en este tamaño.
- Frente a Gemma 4 12B, la comparación directa que encontré le da a Qwen la
  ventaja en llamadas agénticas a herramientas y a Gemma en multimodal.
- Incluye visión (con un archivo `mmproj` aparte, ~0.9 GB). Faro no la usa
  todavía; queda disponible para leer capturas de pantalla más adelante.

Lo que hay que saber antes de confiar en él:

- Un 9B se equivoca. Una prueba independiente sobre servidores MCP reales
  concluye que los modelos por debajo de 7B emiten llamadas mal formadas y que
  la fiabilidad alta empieza en tamaños que no caben en 8 GB. Por eso Faro
  valida cada llamada, devuelve el error al modelo para que corrija, recupera
  llamadas escritas como texto y pide confirmación ante lo delicado.
- BFCL-V4 y TAU2 son cifras del fabricante. La clasificación independiente de
  Berkeley no incluía aún estos modelos en su última actualización.

## Ajustes elegidos

| Ajuste | Valor | Motivo |
|---|---|---|
| Cuantización | Q4_K_M | Es el mínimo recomendado: por debajo, las llamadas a herramientas se degradan antes que el chat. Q5/Q6 no dejan contexto en 8 GB. |
| Thinking | Apagado | Un reporte en llama.cpp con este mismo modelo y 8 GB midió 73 % de llamadas perfectas en 3.4 s sin thinking frente a 44 % en 72 s con él. Los Qwen3.5 pequeños ya lo traen apagado por defecto. |
| Contexto | 16 384 (32 768 si la GPU no pinta el escritorio) | El bucle acumula herramientas, llamadas y resultados. Faro recorta salidas viejas para no pasarse. |
| Caché KV | q8_0 | Reduce la VRAM por token de contexto con pérdida mínima. |
| Temperatura | 0.6, top_p 0.8, top_k 20 | Qwen recomienda 0.7 sin thinking; la bajo un poco porque aquí importa la precisión de los argumentos, no la variedad. |
| Llamadas en paralelo | Desactivadas | Una acción por paso: más fácil de auditar y de confirmar. |
| Herramientas | 16, esquemas cortos (~2K tokens) | Menos herramientas y más claras dan menos errores en modelos pequeños. |

## Motor: llama.cpp, no Ollama

- Ollama usa llama.cpp por debajo; al quitar la capa intermedia se gana control
  sobre plantilla de chat, cuantización del caché y contexto, que es justo lo
  que hay que ajustar aquí.
- `llama-server` es un binario que se integra limpio como servicio de systemd
  y habla la API de OpenAI, incluidas las herramientas.
- La documentación de Unsloth advierte que sus GGUF de Qwen3.5 no funcionan en
  Ollama por el archivo de visión separado.
- Las descargas oficiales de llama.cpp para Linux traen CPU y Vulkan, pero no
  CUDA. Faro instala la de Vulkan (vale para NVIDIA, AMD e Intel) e incluye
  `scripts/build-llama-cuda.sh` para compilar con CUDA.

## «Modificar el modelo»: qué hice y qué no

No toqué los pesos. Sin haber medido el modelo en tareas reales no hay nada
que optimizar con criterio, y aquí no podía ni descargarlo. Lo que sí está
hecho es la parte de integración, que es donde más se gana con un modelo
pequeño: los ajustes de la tabla, el intérprete de respaldo y la validación.

El paso siguiente con sentido es un **LoRA sobre las herramientas de Faro**:
`~/.local/share/faro/audit.jsonl` guarda cada llamada con su resultado, que es
el dato de entrenamiento que hace falta. Con unas semanas de uso real se puede
afinar con Unsloth en la propia RTX 5060 y volver a cuantizar a GGUF.

## Base del sistema

**Debian 13 + KDE Plasma 6.3 + live-build.** Plasma trae de serie lo que pide
el diseño (barra inferior, menú, bandeja) y `live-build` es la vía documentada
para generar una imagen propia con instalador.

El inconveniente es la RTX 5060: Debian 13 empaqueta el driver NVIDIA 550, que
no reconoce la serie 50. NVIDIA publica un repositorio propio para Debian 13
con versiones nuevas; `faro-nvidia-setup` lo añade e instala `nvidia-open`.
Si esto da guerra, la alternativa es rehacer la base sobre Kubuntu, donde el
driver viene en los repositorios; el código de Faro no cambia.

## Modelo externo (DeepSeek u otro)

El cliente de Faro habla la API de OpenAI, así que cualquier servicio
compatible sirve. Está en `[cloud]` de la configuración, apagado. Se usa con
`faro --cloud "…"`. Al activarlo, lo que el agente lee (archivos, salidas de
comandos) viaja a ese servicio. El nombre del modelo y la URL que vienen de
ejemplo hay que comprobarlos con el proveedor.

## Fuentes

- [Best Local LLM by VRAM (vdf.ai)](https://vdf.ai/blog/best-local-llm-by-vram/)
- [Best Local LLM for Agents and Tool Calling (vdf.ai)](https://vdf.ai/blog/best-local-llm-for-agents-tool-calling/)
- [Best Small Language Models (vdf.ai)](https://vdf.ai/blog/best-small-language-models/)
- [Best Local LLMs for 8GB VRAM: Real Hardware Benchmarks (localllm.in)](https://localllm.in/blog/best-local-llms-8gb-vram-2025)
- [Best Local AI Models 2026 by VRAM (PCSP)](https://pcserverandparts.com/news/best-local-ai-models-2026/)
- [Gemma vs Qwen, octubre 2026 (betterclaw)](https://www.betterclaw.io/blog/gemma-vs-qwen-modelo-local-gpu)
- [Best Small Local Models for Tool Calling 2026 (PromptQuorum)](https://www.promptquorum.com/power-local-llm/best-local-models-tool-calling-2026)
- [Best Ollama Models, noviembre 2026 (Morph)](https://www.morphllm.com/best-ollama-models)
- [llama.cpp #20837: Qwen3.5 9B, thinking y tool calls](https://github.com/ggml-org/llama.cpp/issues/20837)
- [Qwen 3.5 9B setup guide (InsiderLLM)](https://insiderllm.com/guides/qwen-3-5-9b-setup-guide/)
- [Qwen3.5: ajustes recomendados (Unsloth)](https://unsloth.ai/docs/models/qwen3.5.md)
- [SoAIHQ/Qwen3.5-9B-GGUF (Hugging Face)](https://huggingface.co/SoAIHQ/Qwen3.5-9B-GGUF)
- [llamaup: no hay binarios CUDA oficiales para Linux](https://github.com/keypaa/llamaup)
- [NvidiaGraphicsDrivers (wiki de Debian)](https://wiki.debian.org/NvidiaGraphicsDrivers)
- [Repositorio de NVIDIA para Debian 13 (foro de NVIDIA)](https://forums.developer.nvidia.com/t/dc-apt-repos-for-debian-13-pretty-please/341676)
