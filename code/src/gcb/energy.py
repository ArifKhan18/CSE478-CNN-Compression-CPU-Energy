"""Energy measurement.

Two meters with one interface (start() / stop() -> joules + metadata):

  RaplMeter       - MEASURED CPU-package energy from the Intel/AMD RAPL counters exposed by Linux
                    powercap (/sys/class/powercap/intel-rapl:*/energy_uj). This is the meter used for
                    all inference numbers in the paper. Needs bare-metal Linux and read permission:
                        sudo chmod -R a+r /sys/class/powercap/intel-rapl
  CodeCarbonMeter - CodeCarbon's OfflineEmissionsTracker. Used for training/compression energy on the
                    GPU machine (NVML for the GPU) and as a cross-check for RaplMeter.

IMPORTANT (validity): on Windows, in WSL2 and in cloud VMs (Kaggle/Colab) RAPL is not available, and
CodeCarbon silently falls back to "TDP x constant load" for the CPU. Energy is then just a rescaled
duration and must NOT be reported as measured CPU energy. Every reading therefore carries a `mode`
field: "rapl" (measured) or "codecarbon:<cpu power source>" - check it before using a number.
"""
from __future__ import annotations

import time
from pathlib import Path

RAPL_ROOT = Path("/sys/class/powercap")


class RaplMeter:
    mode = "rapl"

    def __init__(self) -> None:
        # top-level package domains only (intel-rapl:0, intel-rapl:1, ...), not sub-domains or psys
        self.domains = []
        for d in sorted(RAPL_ROOT.glob("intel-rapl:[0-9]*")):
            if d.name.count(":") == 1 and (d / "name").read_text().strip().startswith("package"):
                self.domains.append((d / "energy_uj", int((d / "max_energy_range_uj").read_text())))
        if not self.domains:
            raise RuntimeError("no RAPL package domain found")
        self._read()  # raises PermissionError early if not readable

    @staticmethod
    def available() -> bool:
        try:
            RaplMeter()
            return True
        except Exception:
            return False

    def _read(self) -> list[int]:
        return [int(p.read_text()) for p, _ in self.domains]

    def start(self) -> None:
        self._e0, self._t0 = self._read(), time.perf_counter()

    def stop(self) -> dict:
        e1, t1 = self._read(), time.perf_counter()
        uj = 0
        for a, b, (_, wrap) in zip(self._e0, e1, self.domains):
            uj += b - a if b >= a else b + wrap - a  # the counter wraps around
        return {"joules": uj / 1e6, "seconds": t1 - self._t0, "mode": self.mode}


class CodeCarbonMeter:
    """CPU+GPU+RAM energy as reported by CodeCarbon (kWh converted to joules)."""

    def __init__(self, country_iso_code: str = "BGD") -> None:
        from codecarbon import OfflineEmissionsTracker

        self._make = lambda: OfflineEmissionsTracker(
            country_iso_code=country_iso_code, measure_power_secs=1, save_to_file=False, log_level="error",
        )
        self.mode = "codecarbon"

    def start(self) -> None:
        self._trk = self._make()
        self._t0 = time.perf_counter()
        self._trk.start()

    def stop(self) -> dict:
        self._trk.stop()
        d = self._trk.final_emissions_data
        # use the tracker's own duration: wall time around start()/stop() includes its set-up cost,
        # which would bias power = joules / seconds
        seconds = float(getattr(d, "duration", 0.0) or 0.0) or (time.perf_counter() - self._t0)
        kwh = lambda name: float(getattr(d, name, 0.0) or 0.0)
        cpu_source = "unknown"
        try:  # which power source CodeCarbon really used for the CPU (RAPL vs TDP estimate)
            cpu_source = ",".join(type(h).__name__ + ":" + str(getattr(h, "_mode", "")) for h in self._trk._hardware)
        except Exception:
            pass
        cpu_j = kwh("cpu_energy") * 3.6e6
        gpu_j = kwh("gpu_energy") * 3.6e6
        ram_j = kwh("ram_energy") * 3.6e6
        total_j = kwh("energy_consumed") * 3.6e6
        # On CPU-only inference (e.g. Windows EMI / RAPL), report CPU package energy without
        # CodeCarbon's estimated constant RAM energy so idle subtraction yields net CPU energy.
        joules = cpu_j if (gpu_j == 0.0 and cpu_j > 0.0) else total_j
        return {
            "joules": joules,
            "total_joules_with_ram": total_j,
            "cpu_joules": cpu_j,
            "gpu_joules": gpu_j,
            "ram_joules": ram_j,
            "seconds": seconds,
            "mode": f"codecarbon:{cpu_source}",
        }


class NullMeter:
    """Used when nothing else works (keeps the pipeline runnable); energy is reported as NaN."""

    mode = "none"

    def start(self) -> None:
        self._t0 = time.perf_counter()

    def stop(self) -> dict:
        return {"joules": float("nan"), "seconds": time.perf_counter() - self._t0, "mode": self.mode}


def best_meter(prefer: str = "auto"):
    """auto: RAPL if readable, else CodeCarbon, else NullMeter."""
    if prefer in ("auto", "rapl") and RaplMeter.available():
        return RaplMeter()
    if prefer == "rapl":
        raise RuntimeError("RAPL requested but not available (bare-metal Linux + read permission needed)")
    if prefer in ("auto", "codecarbon"):
        try:
            return CodeCarbonMeter()
        except Exception as e:  # pragma: no cover
            print(f"[energy] CodeCarbon unavailable: {e}")
    return NullMeter()


def idle_power_watts(meter, seconds: float) -> float:
    """Average power while this process sleeps; subtracted to obtain net (model-attributable) energy."""
    meter.start()
    time.sleep(seconds)
    r = meter.stop()
    return r["joules"] / r["seconds"]
