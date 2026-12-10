"""Install an optional task tool using the kit environment or the system package manager."""
import argparse
import platform
import shlex
import shutil
import subprocess
import sys

# Key, Windows package ID, Homebrew cask and Linux package.
DESKTOP = {
    "timeline": ("KDE.Kdenlive", "kdenlive", "kdenlive"),
    "audio": ("Audacity.Audacity", "audacity", "audacity"),
    "3d": ("BlenderFoundation.Blender", "blender", "blender"),
}
PYTHON = {"transcribe": "faster-whisper", "whisper-openvino": "openvino-genai"}


def command(task):
    if task in PYTHON:
        if sys.prefix == sys.base_prefix:
            raise ValueError("Run this command with the kit's virtual environment / Use o Python do ambiente do kit.")
        return [sys.executable, "-m", "pip", "install", PYTHON[task]]
    windows, mac, linux = DESKTOP[task]
    os_name = platform.system()
    if os_name == "Windows" and shutil.which("winget"):
        return ["winget", "install", "--exact", "--source", "winget", "--id", windows]
    if os_name == "Darwin" and shutil.which("brew"):
        return ["brew", "install", "--cask", mac]
    if os_name == "Linux":
        import os
        for manager in ("apt-get", "dnf"):
            if shutil.which(manager):
                prefix = [] if os.geteuid() == 0 else ["sudo"]
                return prefix + [manager, "install", linux]
    raise ValueError("Use your system package manager / Use o gerenciador do sistema: " + linux)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=sorted(DESKTOP.keys() | PYTHON.keys()))
    parser.add_argument("--install", action="store_true", help="Run the displayed command / Executar o comando")
    args = parser.parse_args()
    try:
        cmd = command(args.task)
        display = subprocess.list2cmdline(cmd) if platform.system() == "Windows" else shlex.join(cmd)
        print(display, flush=True)
        if args.install:
            subprocess.run(cmd, check=True)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
