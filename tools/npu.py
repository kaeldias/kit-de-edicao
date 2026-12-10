"""Discover local inference accelerators and verify Intel NPU execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import platform
import re
import subprocess
import sys


def command(*args):
    try:
        result = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=20)
        return result.stdout.strip() if result.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def detect():
    system = platform.system()
    if system == "Darwin":
        silicon = command("sysctl", "-n", "hw.optional.arm64") == "1"
        return ["Apple Neural Engine (Apple Silicon)"] if silicon else []
    if system == "Windows":
        expression = (
            "Get-CimInstance Win32_PnPEntity -Filter \"Present = TRUE\" | "
            "Where-Object { $_.PNPClass -eq 'ComputeAccelerator' -or "
            "$_.Name -match 'AI Boost|Ryzen AI|Hexagon|\\bNPU\\b|IPU Device' } | "
            "Select-Object Name,Manufacturer | ConvertTo-Json -Compress"
        )
        raw = command("powershell.exe", "-NoProfile", "-NonInteractive", "-Command", expression)
        if raw:
            devices = json.loads(raw)
            if isinstance(devices, dict):
                devices = [devices]
            return [f"{d.get('Manufacturer') or ''} {d.get('Name') or ''}".strip() for d in devices]
    if system == "Linux":
        names = []
        vendors = {"0x8086": "Intel", "0x1022": "AMD", "0x17cb": "Qualcomm"}
        for device in Path("/sys/class/accel").glob("accel[0-9]*/device"):
            vendor = device / "vendor"
            driver = (device / "driver").resolve().name
            name = vendors.get(vendor.read_text().strip(), "") if vendor.is_file() else ""
            names.append(f"{name} {driver}".strip())
        return names
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--setup", action="store_true", help="Install OpenVINO in the kit environment for a detected Intel NPU.")
    args = parser.parse_args()
    names = detect()
    print("AI accelerator inventory:", ", ".join(names) or "none identified")
    intel = any(re.search(r"intel", name, re.I) and re.search(r"NPU|AI Boost|ivpu|VPU", name, re.I) for name in names)
    if not intel:
        if names:
            print("See docs/hardware.en.md or docs/hardware.pt-BR.md for vendor-specific inference support.")
        return
    if not importlib.util.find_spec("openvino"):
        if not args.setup:
            print("Intel NPU detected. Run the installer to verify inference.")
            return
        if sys.prefix == sys.base_prefix:
            raise RuntimeError("Use the kit virtual environment to install OpenVINO.")
        subprocess.run([sys.executable, "-m", "pip", "install", "--only-binary=:all:", "openvino"], check=True)
    import numpy as np
    import openvino as ov
    from openvino import opset13 as ops

    core = ov.Core()
    param = ops.parameter([1, 16], np.float16)
    model = ov.Model([ops.relu(param)], [param])
    compiled = core.compile_model(model, "NPU")
    sample = np.arange(-8, 8, dtype=np.float16).reshape(1, 16)
    actual = compiled([sample])[compiled.output(0)]
    np.testing.assert_allclose(actual, np.maximum(sample, 0))
    print("Verified inference on Intel NPU (OpenVINO).")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"NPU setup or verification incomplete: {exc}. CPU editing remains available.", file=sys.stderr)
        sys.exit(1)
