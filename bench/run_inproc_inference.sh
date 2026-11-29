#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
exec 9< "$PWD/bench/results"
flock -n 9 || { echo "Ya hay una ejecución en bench/results." >&2; exit 1; }
source_tree=${LLAMA_CPP_SOURCE:-/home/nodiss/nodiss-train/llama.cpp}
libraries=${LLAMA_CPP_LIBRARIES:-$source_tree/build-cpu/bin}
scratch=$(mktemp -d "$PWD/bench/.inproc-build.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch"
export OMP_WAIT_POLICY="${OMP_WAIT_POLICY:-PASSIVE}"
threads=$(nproc)
if (( threads > 6 )); then threads=6; fi
g++ -std=c++17 -O2 -I"$source_tree/include" -I"$source_tree/ggml/include" \
    -I"$source_tree/vendor" -I"$source_tree/common" bench/inproc_worker.cpp \
    -L"$libraries" -Wl,-rpath,"$libraries" -l:libllama-common.so.0 -l:libllama.so.0 -o "$scratch/worker"
PYTHONPATH="$PWD/src" python3 -B bench/run_inproc_inference.py "$scratch/worker" \
    "$source_tree/models/templates/Qwen3.5-4B.jinja" --threads "${INPROC_THREADS:-$threads}" "$@"
