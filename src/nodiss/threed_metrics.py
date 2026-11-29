"""Muestras del equipo durante una etapa 3D. No mantiene un servicio residente."""
from pathlib import Path
import subprocess
import threading
import time


def cpu_ticks():
    ticks = [int(n) for n in Path("/proc/stat").read_text().splitlines()[0].split()[1:9]]
    return sum(ticks), ticks[3] + ticks[4]


class ResourceMeter:
    def __enter__(self):
        self.started = time.monotonic()
        self.first_cpu = cpu_ticks()
        self.stop = threading.Event()
        self.gpu_available = True
        self.samples = []
        self.thread = threading.Thread(target=self._sample, daemon=True)
        self.thread.start()
        return self

    def _sample(self):
        while True:
            values = {}
            try:
                mem = {}
                for line in Path("/proc/meminfo").read_text().splitlines():
                    key, rest = line.split(":", 1)
                    mem[key] = int(rest.split()[0])
                values["ram_used_gib"] = (mem["MemTotal"] - mem["MemAvailable"]) / 1048576
                values["swap_used_gib"] = (mem["SwapTotal"] - mem["SwapFree"]) / 1048576
            except (OSError, ValueError, KeyError):
                pass
            if self.gpu_available:
                try:
                    query = subprocess.run(
                        ["nvidia-smi", "--id=0",
                         "--query-gpu=utilization.gpu,memory.used,power.draw,temperature.gpu",
                         "--format=csv,noheader,nounits"],
                        capture_output=True, text=True, timeout=2, check=True)
                    for key, raw in zip(("gpu_pct", "vram_mib", "gpu_w", "gpu_c"), query.stdout.split(",")):
                        try:
                            values[key] = float(raw.strip())
                        except ValueError:
                            pass
                except (OSError, subprocess.SubprocessError):
                    self.gpu_available = False
            self.samples.append(values)
            if self.stop.wait(1):
                break

    def __exit__(self, *_):
        elapsed = time.monotonic() - self.started
        total, idle = cpu_ticks()
        ticks = total - self.first_cpu[0]
        self.stop.set()
        self.thread.join()
        self.result = {"elapsed_s": round(elapsed, 3), "samples": len(self.samples)}
        if ticks:
            self.result["system_cpu_avg_pct"] = round(100 * (1 - (idle - self.first_cpu[1]) / ticks), 1)
        for key in ("ram_used_gib", "swap_used_gib", "gpu_pct", "vram_mib", "gpu_w", "gpu_c"):
            data = [row[key] for row in self.samples if key in row]
            self.result[key] = ({"avg": round(sum(data) / len(data), 2), "peak": round(max(data), 2)}
                                if data else None)
