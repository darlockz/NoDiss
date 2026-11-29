"""Afinado LoRA del modelo pequeño con conversaciones correctas de NoDiss.

    ~/nodiss-train/venv/bin/python train/train_lora.py datos.jsonl salida/ [--epochs 2]

- datos.jsonl: lo que guarda `bench/run.py --save-traces` (una conversación por
  línea, con sus herramientas). Solo aciertos; nunca tareas de reserva.
- Se entrena solo sobre los mensajes del asistente: el prompt, las herramientas y
  los resultados quedan enmascarados.
- El modelo base va en 4 bits (bitsandbytes) para caber en 8 GB; el LoRA va en las
  capas MLP y o_proj del modelo de lenguaje, que llama.cpp convierte uno a uno.

Necesita la gráfica libre: pare antes nodiss-llm (train/run_training.sh lo hace y
lo restaura al salir).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from pathlib import Path

import os

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import torch  # noqa: E402
from transformers import AutoTokenizer, BitsAndBytesConfig  # noqa: E402

TARGETS = r".*language_model.*\.(gate_proj|up_proj|down_proj|o_proj)$"


def to_template(msgs: list) -> list:
    """Mensajes de NoDiss → forma que espera la plantilla de Qwen (argumentos como dict)."""
    out = []
    for m in msgs:
        m = dict(m)
        if m.get("role") == "system" and m.get("content") == "[conversación nueva]":
            continue
        if m.get("tool_calls"):
            calls = []
            for tc in m["tool_calls"]:
                fn = dict(tc["function"])
                if isinstance(fn.get("arguments"), str):
                    try:
                        fn["arguments"] = json.loads(fn["arguments"])
                    except ValueError:
                        fn["arguments"] = {}
                calls.append({"type": "function", "id": tc.get("id"), "function": fn})
            m["tool_calls"] = calls
        out.append(m)
    return out


def render(tok, msgs, tools, gen=False) -> str:
    return tok.apply_chat_template(msgs, tools=tools, tokenize=False, add_generation_prompt=gen,
                                   enable_thinking=False)


def build_example(tok, rec: dict, max_len: int):
    """input_ids y labels (−100 fuera de los turnos del asistente), o None si no encaja."""
    msgs = to_template(rec["messages"])
    tools = rec.get("tools") or None
    full = tok(render(tok, msgs, tools), add_special_tokens=False)["input_ids"]
    if len(full) > max_len:
        return None
    labels = [-100] * len(full)
    trained = 0
    for i, m in enumerate(msgs):
        if m["role"] != "assistant":
            continue
        start = len(tok(render(tok, msgs[:i], tools, gen=True), add_special_tokens=False)["input_ids"])
        end = len(tok(render(tok, msgs[:i + 1], tools), add_special_tokens=False)["input_ids"])
        if not (0 <= start < end <= len(full)):
            return None                       # la plantilla no es prefijo-estable aquí: fuera
        labels[start:end] = full[start:end]
        trained += end - start
    if trained == 0:
        return None
    return {"input_ids": full, "labels": labels}


def chunked_ce(hidden, target, head, chunk: int = 256):
    """Entropía cruzada por trozos con checkpointing: los logits (vocabulario de 248k)
    de 2.000 posiciones en fp32 son ~2 GB; así solo vive en memoria un trozo."""
    from torch.utils.checkpoint import checkpoint

    def part(h, t):
        return torch.nn.functional.cross_entropy(head(h).float(), t, reduction="sum")
    total = 0.0
    for i in range(0, hidden.shape[0], chunk):
        total = total + checkpoint(part, hidden[i:i + chunk], target[i:i + chunk], use_reentrant=False)
    return total / hidden.shape[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--base", default=str(Path.home() / "nodiss-train/Qwen3.5-4B"))
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--max-len", type=int, default=7168)
    ap.add_argument("--limit", type=int, default=0, help="usar solo N ejemplos (pruebas)")
    ap.add_argument("--dry", action="store_true", help="solo preparar datos y contar tokens")
    ap.add_argument("--longest", action="store_true", help="usar los ejemplos más largos (prueba de memoria)")
    args = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(args.base)
    recs = [json.loads(l) for l in open(args.data, encoding="utf-8") if l.strip()]
    assert not any(r.get("level") == "reserva" for r in recs), "hay tareas de reserva en los datos"
    random.seed(0)
    random.shuffle(recs)
    if args.limit and not args.longest:
        recs = recs[:args.limit]
    examples = [e for e in (build_example(tok, r, args.max_len) for r in recs) if e]
    if args.longest:
        examples = sorted(examples, key=lambda e: -len(e["input_ids"]))[:args.limit or len(examples)]
    n_tok = sum(len(e["input_ids"]) for e in examples)
    n_lab = sum(sum(1 for x in e["labels"] if x != -100) for e in examples)
    print(f"{len(examples)}/{len(recs)} ejemplos · {n_tok} tokens · {n_lab} entrenados "
          f"· máx {max(len(e['input_ids']) for e in examples)}", flush=True)
    if args.dry:
        return

    from peft import LoraConfig, get_peft_model
    try:
        from transformers import AutoModelForImageTextToText as AutoM
    except ImportError:
        from transformers import AutoModelForCausalLM as AutoM
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)
    model = AutoM.from_pretrained(args.base, quantization_config=bnb, dtype=torch.bfloat16,
                                  device_map={"": 0})
    # Sin prepare_model_for_kbit_training: pasaba a fp32 la tabla de embeddings (248k ×
    # 2560, +1,2 GB) y no cabía en 8 GB. El checkpointing se activa a mano.
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05,
                                             target_modules=TARGETS, task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    # Captura de los estados finales sin output_hidden_states (que guardaría las 33 capas).
    captured = []
    final_norm = next(m for n, m in model.named_modules() if n.endswith("language_model.norm"))
    final_norm.register_forward_hook(lambda mod, inp, out: captured.append(out))
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=args.lr, weight_decay=0.0)
    total = math.ceil(len(examples) * args.epochs / args.accum)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / max(1, total // 10)) * max(0.1, 1 - s / max(1, total)))
    model.train()
    step, t0, seen, run_loss = 0, time.time(), 0, 0.0
    order = []
    for ep in range(math.ceil(args.epochs)):
        o = list(range(len(examples)))
        random.shuffle(o)
        order += o
    order = order[:int(len(examples) * args.epochs)]
    for k, idx in enumerate(order):
        e = examples[idx]
        ids = torch.tensor([e["input_ids"]], device="cuda")
        # Solo hacen falta los logits de las posiciones entrenadas: con 248k de vocabulario
        # y 6k tokens, calcularlos todos son varios GB (no cabía en 8 GB).
        lab = e["labels"]
        pos = [i for i in range(len(lab) - 1) if lab[i + 1] != -100]
        keep = torch.tensor(pos, device="cuda")
        target = torch.tensor([lab[i + 1] for i in pos], device="cuda")
        captured.clear()
        model(input_ids=ids, logits_to_keep=1)          # el hook guarda la salida de la norma final
        hidden = captured[0][0, keep]                   # estados finales de las posiciones entrenadas
        if k < 2:
            print(f"  tras la pasada: {torch.cuda.memory_allocated() / 2**30:.2f} GB "
                  f"(pico {torch.cuda.max_memory_allocated() / 2**30:.2f}) · {len(e['input_ids'])} tokens", flush=True)
        loss = chunked_ce(hidden, target, model.get_output_embeddings()) / args.accum
        loss.backward()
        run_loss += loss.item()
        seen += 1
        if seen % args.accum == 0 or k == len(order) - 1:
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            mem = torch.cuda.max_memory_allocated() / 2**30
            print(f"paso {step}/{total} · pérdida {run_loss:.4f} · {time.time() - t0:.0f} s · "
                  f"VRAM máx {mem:.1f} GB", flush=True)
            run_loss = 0.0
    Path(args.out).mkdir(parents=True, exist_ok=True)
    model.save_pretrained(args.out)
    print("guardado en", args.out)


if __name__ == "__main__":
    main()
