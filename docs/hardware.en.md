# What gets installed on this computer

Run the installer in the [getting started guide](../README.md). It sets up Python and FFmpeg, creates a local environment and tests available accelerators. A CPU is enough to start editing a short video.

| Available hardware | Installer behavior | How to use it |
|---|---|---|
| CPU with FFmpeg/libx264 | Provides the baseline editing path | Run the kit's Python with `ferramentas/preparar_midia.py input.mp4 output.mp4 --cpu` to force CPU encoding. |
| Intel QSV, NVIDIA NVENC, AMD AMF or Apple VideoToolbox encoder | Tries encoding frames and selects the first working encoder | Media preparation uses the selected encoder and retries on CPU if the real export fails. |
| Identified Intel NPU | Installs OpenVINO into the kit environment if needed, then compiles a small model, executes it on the NPU and checks the result | Look for `Verified inference on Intel NPU`. To measure a compatible OpenVINO model, run the environment's `benchmark_app -m model.xml -d NPU`. |
| Other identified NPU or Apple Silicon Mac | Reports the device or architecture. Inference support depends on the OS, model and runtime | Consult [AMD Ryzen AI](https://ryzenai.docs.amd.com/), [Qualcomm QNN](https://onnxruntime.ai/docs/execution-providers/QNN-ExecutionProvider.html) or [Apple Core ML](https://developer.apple.com/documentation/coreml). These paths require device-specific validation. |

**Drivers.** Add `-Drivers` on Windows to open Windows Update. Choose the appropriate driver under Advanced options → Optional updates. On macOS, `--drivers` opens Software Update. On Linux, it shows distribution guidance. Restart if requested, then rerun the installer to repeat the checks. [Microsoft](https://support.microsoft.com/en-gb/windows/hardware/drivers/automatically-get-recommended-and-updated-hardware-drivers) · [Apple](https://support.apple.com/108382) · [Ubuntu](https://documentation.ubuntu.com/server/how-to/graphics/install-nvidia-drivers/) · [Intel NPU drivers](https://docs.openvino.ai/2026/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.html)

**Diagnostics.** Run the kit's Python with `ferramentas/hardware.py` to check the encoder or `tools/npu.py` to check inference. Discovery depends on what the OS exposes. If the download or inference check fails, basic editing remains available. The test confirms a small operation. Test each transcription, image or video model separately before using it in production.

## Install tools for your task

Using the kit's Python, run `tools/add_tool.py timeline` to preview the command for Kdenlive. Add `--install` to execute it. Choose `audio` for Audacity, `3d` for Blender, `transcribe` for faster-whisper or `whisper-openvino` to transcribe with a compatible OpenVINO Whisper model. Desktop apps use winget, Homebrew or your distribution repository (apt/dnf). Transcription packages go into the kit's Python environment. Check the download size and license of your chosen model before first use.
