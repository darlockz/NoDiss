#!/bin/sh
# Instala la voz: dictado (whisper.cpp) y lectura en voz alta (Piper), en el procesador.
#   sudo nodiss-voz-setup [medium-q5_0|small|large-v3-turbo-q5_0]
# medium-q5_0 (≈540 MB, por defecto): 1 % de palabras mal en español con audio de auricular
# Bluetooth y ~2 s por frase con la ventana ajustada; small acierta menos (4-6 %).
# También baja el detector de voz (Silero, <1 MB) que evita frases inventadas con el silencio.
# Variables: NODISS_VOZ_PIPER=es_MX-claude-high (voz de Piper), NODISS_SIN_PIPER=1 (solo dictado).
# Para la ISO: NODISS_WHISPER_GENERICO=1 compila para cualquier procesador con AVX2 (no solo
# el de este equipo) y NODISS_SOLO_BINARIO=1 no descarga modelos ni instala Piper.
# No usa la gráfica.
set -eu
MODEL=${1:-medium-q5_0}
BIN_DIR=${NODISS_WHISPER_DIR:-/usr/lib/nodiss/whisper}
MODEL_DIR=${NODISS_VOZ_DIR:-/var/lib/nodiss/voz}
if [ ! -x "$BIN_DIR/whisper-cli" ]; then
    for t in git cmake c++; do
        command -v "$t" >/dev/null || { echo "Falta $t (sudo apt install git cmake g++)" >&2; exit 1; }
    done
    NATIVE=ON
    [ "${NODISS_WHISPER_GENERICO:-0}" = 1 ] && NATIVE=OFF
    W=$(mktemp -d)
    trap 'rm -rf "$W"' EXIT
    git clone -q --depth 1 https://github.com/ggml-org/whisper.cpp "$W/whisper.cpp"
    cmake -S "$W/whisper.cpp" -B "$W/build" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=$NATIVE \
        -DWHISPER_BUILD_TESTS=OFF -DWHISPER_BUILD_SERVER=OFF >/dev/null
    cmake --build "$W/build" -j "$(nproc)" --target whisper-cli >/dev/null
    install -D -m 755 "$W/build/bin/whisper-cli" "$BIN_DIR/whisper-cli"
fi
[ "${NODISS_SOLO_BINARIO:-0}" = 1 ] && { echo "whisper-cli en $BIN_DIR"; exit 0; }
command -v curl >/dev/null || { echo "Falta curl (sudo apt install curl)" >&2; exit 1; }
VAD=ggml-silero-v6.2.0.bin
if [ ! -s "$MODEL_DIR/$VAD" ]; then
    mkdir -p "$MODEL_DIR"
    curl -fL --progress-bar -o "$MODEL_DIR/$VAD.parte" "https://huggingface.co/ggml-org/whisper-vad/resolve/main/$VAD"
    mv "$MODEL_DIR/$VAD.parte" "$MODEL_DIR/$VAD"
    chmod 644 "$MODEL_DIR/$VAD"
fi
F=ggml-$MODEL.bin
if [ ! -s "$MODEL_DIR/$F" ]; then
    mkdir -p "$MODEL_DIR"
    curl -fL --progress-bar -o "$MODEL_DIR/$F.parte" "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/$F"
    mv "$MODEL_DIR/$F.parte" "$MODEL_DIR/$F"
    chmod 644 "$MODEL_DIR/$F"
fi
if [ "${NODISS_SIN_PIPER:-0}" != 1 ]; then
    PIPER_DIR=${NODISS_PIPER_DIR:-/usr/lib/nodiss/piper}
    VOICE=${NODISS_VOZ_PIPER:-es_MX-claude-high}
    if [ ! -x "$PIPER_DIR/bin/piper" ]; then
        python3 -m venv "$PIPER_DIR" || { echo "Falta python3-venv (sudo apt install python3-venv)" >&2; exit 1; }
        "$PIPER_DIR/bin/pip" install -q piper-tts
    fi
    # es_MX-claude-high → es/es_MX/claude/high
    LANG_=${VOICE%%-*}; REST=${VOICE#*-}; NAME=${REST%-*}; QUAL=${REST##*-}
    for f in "$VOICE.onnx" "$VOICE.onnx.json"; do
        [ -s "$MODEL_DIR/$f" ] && continue
        curl -fL --progress-bar -o "$MODEL_DIR/$f.parte" \
            "https://huggingface.co/rhasspy/piper-voices/resolve/main/${LANG_%%_*}/$LANG_/$NAME/$QUAL/$f"
        mv "$MODEL_DIR/$f.parte" "$MODEL_DIR/$f"
        chmod 644 "$MODEL_DIR/$f"
    done
    echo "Lectura en voz alta lista ($VOICE). Prueba: nodiss habla \"hola\""
fi
echo "Dictado listo: $BIN_DIR/whisper-cli con $MODEL_DIR/$F. Prueba: nodiss dicta"
