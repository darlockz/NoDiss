#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
root=$(pwd -P)
server=/opt/nodiss/llama/llama-server
model=/var/lib/nodiss/models/Qwen3.5-9B-Q4_K_M.gguf
export PYTHONPATH="$root/src"
export PYTHONDONTWRITEBYTECODE=1

dry_run=false
study=()
if [[ ${1-} == --dry-run ]]; then
    dry_run=true
    shift
fi
if [[ $# == 2 && $1 == --study && $2 == S-05 ]]; then
    study=("$2")
    shift 2
elif [[ $# != 0 ]]; then
    echo "Uso: bench/run_real_inference.sh [--dry-run] [--study S-05]" >&2
    exit 2
fi
if $dry_run; then
    exec python3 -B bench/real_inference.py validate "$server" "$model" "${study[@]}"
fi

server_pid=
worker_pid=
scratch=
cleanup() {
    local status=$? pid attempt
    trap '' INT TERM HUP
    for pid in "$worker_pid" "$server_pid"; do
        if [[ -n $pid ]]; then kill "$pid" 2>/dev/null || true; fi
    done
    for pid in "$worker_pid" "$server_pid"; do
        [[ -n $pid ]] || continue
        for ((attempt=0; attempt<30; attempt++)); do
            kill -0 "$pid" 2>/dev/null || break
            sleep 0.1
        done
        kill -KILL "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
    done
    if [[ -n $scratch ]]; then
        if ((status != 0)) && [[ -s $scratch/server.log ]]; then
            tail -n 20 -- "$scratch/server.log" >&2
        fi
        rm -rf -- "$scratch"
    fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

python3 -B bench/real_inference.py validate "$server" "$model" "${study[@]}"
exec 9< "$root/bench/results"
if ! flock -n 9; then
    echo "Ya hay una ejecución usando bench/results." >&2
    exit 1
fi
scratch=$(mktemp -d -- "$root/bench/.real-inference.XXXXXXXX")
export TMPDIR="$scratch" TMP="$scratch" TEMP="$scratch"
port=$(python3 -B bench/real_inference.py port)
(
    cd -- "$scratch"
    export XDG_CACHE_HOME="$scratch/cache" CUDA_CACHE_PATH="$scratch/cache/cuda"
    export LD_LIBRARY_PATH="/opt/nodiss/llama${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    exec "$server" -m "$model" -c 32768 -ngl 99 --host 127.0.0.1 --port "$port" \
        --alias nodiss --jinja --parallel 1 --flash-attn on --no-webui \
        --chat-template-kwargs '{"enable_thinking":false}' --cache-ram 1024 9<&-
) >"$scratch/server.log" 2>&1 &
server_pid=$!
python3 -B bench/real_inference.py run "$port" "$server_pid" "$scratch" "$server" "$model" "${study[@]}" &
worker_pid=$!
wait "$worker_pid"
worker_pid=
