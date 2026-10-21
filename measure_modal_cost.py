"""Reconcile manually recorded Modal usage with published compute rates; no cloud calls."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

# Published standard Function rates, verified 2026-10-20: https://modal.com/pricing
CPU_USD_PER_CORE_SECOND = Decimal("0.0000131")
MEMORY_USD_PER_GIB_SECOND = Decimal("0.00000222")


def summarize(usage):
    values = {}
    for key in ("cpu_core_seconds", "memory_gib_seconds", "gross_compute_charge_usd"):
        value = Decimal(str(usage[key]))
        if not value.is_finite() or value < 0:
            raise ValueError(f"{key} must be finite and nonnegative")
        values[key] = value
    count = usage["completed_analyses"]
    if type(count) is not int or count <= 0:
        raise ValueError("completed_analyses must be a positive integer")
    if not isinstance(usage["evidence"], str) or not usage["evidence"].strip():
        raise ValueError("Record the provider measurement interval and evidence")
    calculated = (values["cpu_core_seconds"] * CPU_USD_PER_CORE_SECOND
                  + values["memory_gib_seconds"] * MEMORY_USD_PER_GIB_SECOND)
    observed = values["gross_compute_charge_usd"]
    return dict(evidence=usage["evidence"], completed_analyses=count,
        rate_source="https://modal.com/pricing", rates_checked="2026-10-20",
        cpu_usd_per_core_second=str(CPU_USD_PER_CORE_SECOND),
        memory_usd_per_gib_second=str(MEMORY_USD_PER_GIB_SECOND),
        cpu_core_seconds=str(values["cpu_core_seconds"]), memory_gib_seconds=str(values["memory_gib_seconds"]),
        calculated_standard_compute_usd=str(calculated), observed_gross_compute_usd=str(observed),
        observed_gross_compute_usd_per_analysis=str(observed / count),
        observed_minus_calculated_usd=str(observed - calculated),
        note="Provider evidence is supplied by the operator, not fetched or verified here. Include startup, idle, and failures in the interval. Credits, builds, egress, regional premiums and other apps need separate accounting.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("usage", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = summarize(json.loads(args.usage.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Preserve previous measurements and never overwrite input evidence.
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2)


if __name__ == "__main__":
    main()
