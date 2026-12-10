# Edit and export a short video

Run the installer for your operating system described in the [README](../README.md). This example creates media without personal footage, removes the middle second, and exports a new MP4. Use PowerShell from the repository root. Choose a new directory if the example already exists.

On macOS and Linux, use the same commands in a terminal but replace .venv/Scripts/python.exe with .venv/bin/python and create the directory with mkdir -p saidas/tutorial. Both FFmpeg commands work with either shell.

    mkdir saidas/tutorial
    ffmpeg -f lavfi -i testsrc2=size=360x640:rate=24:duration=4 -f lavfi -i sine=frequency=440:sample_rate=48000:duration=4 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest saidas/tutorial/original.mp4
    ffmpeg -i saidas/tutorial/original.mp4 -filter_complex "[0:v]trim=start=0:end=1,setpts=PTS-STARTPTS[v0];[0:a]atrim=start=0:end=1,asetpts=PTS-STARTPTS[a0];[0:v]trim=start=2:end=4,setpts=PTS-STARTPTS[v1];[0:a]atrim=start=2:end=4,asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -c:a aac saidas/tutorial/cortado.mp4
    .venv/Scripts/python.exe ferramentas/normalizar_audio_2passos.py saidas/tutorial/cortado.mp4 saidas/tutorial/final.mp4
    .venv/Scripts/python.exe ferramentas/folha_revisao.py saidas/tutorial/final.mp4 saidas/tutorial/revisao --passo 1

The first cut keeps seconds 0–1 and 2–4. FFmpeg joins both audio and video and re-encodes the result. The final file contains normalized audio. Watch and listen to it, especially around the cut. See the [review checklist](review.en.md). Create or edit captions in your editor and use the SRT checker for structural errors.

For your own footage, work from a copy and adjust the start and end times after reviewing the action. Formats and codecs vary, so check each export on the intended platform. Maintain a [handoff note](skills.en.md) to share decisions with another AI agent. See a finished example of this workflow: the opening of O Soldado Desarmado in the [README](../README.md).
