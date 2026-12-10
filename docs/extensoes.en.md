# Audio and analysis tools

The examples use `python` from the virtual environment created by the installer. On Windows, use `.venv\Scripts\python.exe`. On macOS and Linux, use `.venv/bin/python`. Run commands from the kit root.

## Image sheets

`python ferramentas/juntar_quadros.py sheet.jpg image1.jpg image2.jpg --colunas 2 --altura 480` creates a grid; the first argument is the output file, which must be new. Pillow is installed with the kit. Use `ferramentas/folha_revisao.py` to inspect frames across a video.

## Voice pitch

`python ferramentas/medir_tom.py speech.wav 10` estimates the median fundamental frequency in Hz for each ten-second segment. A zero indicates too few voiced frames. Noise and music can affect the estimate. FFmpeg and NumPy are installed during basic setup.

## Music beats

Install the optional dependency in the virtual environment with `python -m pip install librosa`, then run `python ferramentas/batidas.py music.mp3 beats.json` with a new output filename. The JSON includes estimated BPM, beats and onsets. The `compassos` list groups beats by four starting at the first detected beat, which may not be the actual musical downbeat.

## Voice and accompaniment separation

Optionally install Demucs in the virtual environment with `python -m pip install demucs`, checking PyTorch availability for your system. Run `python ferramentas/separar_audio.py input.mp4 separated-audio`, choosing an output directory that does not already exist. Processing uses the CPU and produces `voz.wav` and `fundo.wav`. Demucs may download model weights on its first run, requiring internet access and disk space. Listen for separation artifacts before using the tracks.
