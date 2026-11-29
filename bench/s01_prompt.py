"""Mide el prompt de sistema con las sesiones CSV simuladas de F1-B."""
import json
from statistics import mean
from tempfile import TemporaryDirectory
from unittest.mock import patch

import fase1_comparacion as f1
from nodiss.tools import REGISTRY, validate


class PromptMock(f1.ContinuityMock):
    systems = []
    schemas = set()
    validity = []

    def chat(self, messages, tools=None):
        self.systems.append(sum(len(m["content"]) for m in messages if m["role"] == "system"))
        self.schemas.add(f1.serialized(tools))
        reply = super().chat(messages, tools)
        self.validity.extend(
            call.name in REGISTRY and not validate(REGISTRY[call.name], call.arguments)
            for call in reply.tool_calls
        )
        return reply


def main():
    with TemporaryDirectory(dir=f1.ROOT, prefix=".s01-") as scratch:
        with patch("tempfile.tempdir", scratch), patch.object(f1, "ContinuityMock", PromptMock):
            runs = [f1.run_case(case, "0", repetition, scratch)
                    for repetition in range(1, f1.REPETITIONS + 1) for case in f1.CASES]
    summary = f1.summarize(runs)
    print(json.dumps({
        "system_tokens_per_request": mean(PromptMock.systems) / 4,
        "schema_tokens_per_request": sorted(len(schema) / 4 for schema in PromptMock.schemas),
        "requests": summary["requests"],
        "input_tokens_per_request": summary["input_tokens"] / summary["requests"],
        "sessions_passed": summary["successes"],
        "sessions": summary["runs"],
        "valid_calls": sum(PromptMock.validity),
        "calls": len(PromptMock.validity),
    }, indent=2))


if __name__ == "__main__":
    main()
