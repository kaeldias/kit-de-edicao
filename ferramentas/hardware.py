"""Verifica codificação de vídeo e mostra o caminho de atualização de drivers."""
import argparse
import platform
import subprocess
import webbrowser

if __package__:
    from . import codificador
else:
    import codificador


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drivers", action="store_true", help="Abrir as opções oficiais de atualização de drivers.")
    args = parser.parse_args()
    encoder = codificador.args()[1]
    print(f"FFmpeg H.264 encoder selected after a functional test: {encoder}")
    print("The CPU remains available with --cpu in preparar_midia.py.")
    if not args.drivers:
        return
    system = platform.system()
    if system == "Windows":
        print("Windows Update > Advanced options > Optional updates > Driver updates")
        subprocess.run(["cmd", "/c", "start", "", "ms-settings:windowsupdate-options"], check=True)
    elif system == "Darwin":
        print("System Settings > General > Software Update")
        subprocess.run(["open", "x-apple.systempreferences:com.apple.Software-Update-Settings.extension"], check=True)
    else:
        print("Use your distribution's driver manager and software updates. Ubuntu NVIDIA guide:")
        url = "https://ubuntu.com/os/docs/latest/how-to/graphical-interface/gpu-drivers/install-nvidia-drivers/"
        print(url)
        webbrowser.open(url)


if __name__ == "__main__":
    main()
