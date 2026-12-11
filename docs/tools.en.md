# Tools by task

After installation, open a terminal in the kit directory. Replace `PYTHON` with `.venv\Scripts\python.exe` on Windows or `.venv/bin/python` on macOS and Linux. Replace sample paths with your own files. The scripts use Portuguese names and output messages.

| Task | Command or resource | Requirements |
| --- | --- | --- |
| Inventory source clips | `PYTHON ferramentas/inventariar_midia.py projeto-inicial/originais` | Included. FFprobe inspects the folder and prints JSON with duration, video and audio information. |
| Prepare footage | `PYTHON ferramentas/preparar_midia.py input.mp4 prepared.mp4` | Included. FFmpeg. Add `--cpu` for CPU encoding. |
| Analyze visual references | `PYTHON ferramentas/analisar_referencia.py reference_folder` | Included. Supply reference videos and a folder for the generated results. |
| Transcribe speech | `PYTHON ferramentas/transcrever.py input.mp4 speech.json --idioma en` | Optional. Install `PYTHON -m pip install faster-whisper`. The `small` model downloads on first use. Uses CPU and word timestamps. Change the model with `--modelo name`. Review the output. |
| Find spoken edit notes | `PYTHON ferramentas/notas_gravacao.py speech.json notes.json --inicio "edit note" --fim "end note"` | Included. Say the chosen markers while recording and review the suggested cut times. Accepts the transcription JSON above. |
| Normalize volume | `PYTHON ferramentas/normalizar_audio_2passos.py input.wav output.wav` | Included. FFmpeg with loudnorm filter. Listen to the result. |
| Cut silences | `PYTHON ferramentas/cortar_silencios.py input.mp4 output.mp4 --limiar -40 --duracao-minima 0.5` | Included. FFmpeg with silencedetect. Use `--listar` to see the intervals before cutting. Listen to the result before using it. |
| Create a style profile | `PYTHON ferramentas/configurar_perfil.py projeto-inicial` | Included. Asks for pace, subtitle style, volume, fonts and colors and writes perfil.json in the project. |
| Create short subtitles | `PYTHON ferramentas/gerar_srt.py transcript.json subtitles.srt --palavras-por-legenda 3` | Included. Splits each segment into subtitles of up to N words. |
| Generate sound effects | `PYTHON ferramentas/gerar_sfx.py effects` | Included. Use a new output folder. Pick and adjust the synthetic effects during editing. |
| Validate subtitles | `PYTHON ferramentas/validar_srt.py subtitles.srt` | Included. Checks SRT structure and timing. Compare text and synchronization against speech. |
| Check before publishing | `PYTHON ferramentas/verificar_entrega.py video.mp4 --plataforma reels` | Included. FFmpeg. Checks size, aspect ratio, duration, rotation, color format (yuv420p), codec and loudness (-14 LUFS ±2, true peak up to -1 dBTP) for reels, tiktok, shorts or youtube. Add `--sem-volume` to skip the slower loudness pass and `--duracao-max` if your account has another limit. |
| Review an edit | `PYTHON ferramentas/folha_revisao.py video.mp4 review` | Included. Produces timestamped frames and a review form. Watch and listen to the full export too. |
| Plan shots | `PYTHON ferramentas/prompt_cinema_json.py --teste` | Included. Prompt template for characters, framing and continuity. |
| Detect music beats | `PYTHON ferramentas/batidas.py music.mp3 beats.json` | Optional. Install `PYTHON -m pip install librosa`. See [audio tools](extensoes.en.md). |
| Measure voice pitch | `PYTHON ferramentas/medir_tom.py speech.wav 10` | Included. Estimates the median fundamental frequency per segment. See [audio tools](extensoes.en.md). |
| Build a frame grid | `PYTHON ferramentas/juntar_quadros.py sheet.jpg image1.jpg image2.jpg --colunas 2 --altura 480` | Included. The first argument is the new output file. See [audio tools](extensoes.en.md). |
| Separate voice and accompaniment | `PYTHON ferramentas/separar_audio.py input.mp4 separated-audio` | Optional. Install `PYTHON -m pip install demucs`. See [audio tools](extensoes.en.md). |
| Hand off to another AI | Copy `docs/handoff-template.md` into the project and record decisions and next steps. | Included. The installer creates `projeto-inicial/CONTINUAR.md`. |
| Learn editing | [Tutorial](tutorial.en.md), [review](review.en.md), [pitfalls](pitfalls.md) and [skills](skills.en.md) | Included. The tutorial walks through a first video. |

Use a timeline editor compatible with your operating system for cutting, assembly and mixing. For generated scenes and other AI tools, see the [local AI guide](local-ai.en.md) and follow the installation and licenses of the selected projects. Models, source footage and voices require files from the user.

## Audio, voice and accelerator transcription

Use the environment's Python shown above to install optional dependencies. External projects can require specific Python versions, drivers, storage and licenses.

**Separate vocals and music.** Install the external Demucs package with `PYTHON -m pip install demucs`, then run `PYTHON -m demucs --two-stems vocals -d cpu -o separated input.wav`. The model downloads on first use. Vocal and accompaniment files appear in subfolders under `separated`. Listen to the result. See the [Demucs project](https://github.com/facebookresearch/demucs) for installation and licensing.

**Intel CPU, GPU or NPU transcription.** Install `PYTHON -m pip install openvino-genai huggingface-hub`, then download a model using `PYTHON -c "from huggingface_hub import snapshot_download; snapshot_download('OpenVINO/whisper-small-int8-ov', local_dir='saidas/modelos/whisper-small-int8-ov')"`. Run:

```text
PYTHON ferramentas/transcrever_openvino.py input.wav transcript.json --modelo saidas/modelos/whisper-small-int8-ov --dispositivo CPU --idioma en
```

Replace `CPU` with `GPU` or `NPU` after listing devices using `PYTHON -c "import openvino as ov; print(ov.Core().available_devices)"`, checking the NPU with `PYTHON tools/npu.py` and reading the [hardware guide](hardware.en.md). The script saves timed segments, without word timestamps. For other processors, use the faster-whisper option in the table. `PYTHON ferramentas/indice_transcricao_local.py transcript.json` lists short indexed segments, and `--contexto ID` includes neighboring segments.

**Synthetic voice and voice cloning.** The local kit uses external Chatterbox and Kokoro projects with their own models and environments. Start with the official [Chatterbox](https://github.com/resemble-ai/chatterbox) or [Kokoro](https://github.com/hexgrad/kokoro) instructions, install their system requirements and generate a short sample. Reference audio belongs to its owner. Check voice permissions and model and content licenses.

## Scenes, modeling and finishing

**AI-generated scenes.** Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) following its system instructions. For Wan 2.2, open the matching workflow and follow the [official Wan tutorial](https://docs.comfy.org/tutorials/video/wan/wan2_2); place models in the folders it specifies and test a short clip. Workflows and models need a separate installation. Available memory, hardware and versions determine compatibility.

**Modeling and animation.** Install [Blender](https://www.blender.org/download/), create a project, model or import characters and environments, rig and animate them on the timeline, and render a short test. Personal characters, rigs and scenes require the user's own project files.

**Motion, upscaling and sound.** RIFE, SeedVR2 and MMAudio are independent ComfyUI extensions/models. Follow each project's installation, dependencies and license, load a compatible workflow and compare a short sample with the source before processing an entire video. Settings vary with version and hardware. See the [AI guide](local-ai.en.md) and [review rubric](review.en.md).

## Coverage from the local kit

The table, media inventory, transcript index and AI handoff instructions are included. The optional projects above add audio separation, voice, AI video and 3D. Episode-specific scripts, personal account publishing interfaces and separately distributed models require adaptation or independent installation. Review upstream terms before redistributing third-party components.

**Create initial subtitles.** After transcription run PYTHON ferramentas/gerar_srt.py transcript.json subtitles.srt. Review wording, line breaks and synchronization in your editor, then check PYTHON ferramentas/validar_srt.py subtitles.srt.

**Reduce recording noise.** To compare speech cleanup against the original, use [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) in a separate environment. Export a voice excerpt as a 48 kHz WAV, process it with the version recommended by the project and compare words containing “s” and “f” at similar loudness. Keep the version that preserves intelligibility.

**Use a local AI helper.** With [Ollama](https://ollama.com/download) installed, run `ollama list` to check available models. Choose a model that fits the computer's memory, start `ollama run MODEL_NAME` and ask a specific question such as “Which line of this script is hard to say aloud?” Share only the necessary excerpt and review the suggestion before applying it. Keep progress in CONTINUAR.md for the next assistant.

See also [beats, voice pitch, frame grids and stem separation](extensoes.en.md) and [production roles for the assistant](roles.en.md).
