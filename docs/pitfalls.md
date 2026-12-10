# Pitfalls

Field lessons from the kit. Each item describes the symptom, what the kit
does, and how to check before moving on.

## Missing hardware encoder

Symptom: preparing a video is slow, even with a graphics card.

The kit tests the hardware encoders and uses libx264 when none of them
works. `preparar_midia.py` tries the hardware encoder and falls back to
software if encoding fails. On Linux without Intel Quick Sync, falling
back to libx264 is expected behavior, not an error.

Check which encoder the kit picks:

    python ferramentas/codificador.py

To force CPU encoding, use `preparar_midia.py input.mp4 prepared.mp4 --cpu`.

## Two-pass loudness normalization

Symptom: the normalized volume comes out different from expected, or the
script refuses the file.

`normalizar_audio_2passos.py` measures the audio first and only then
applies loudnorm. A file of total silence has no valid measurement, and
the script reports a clean error without producing output. Listen to the
result: AAC can shift the peak after export. Check the exported file with
`folha_revisao.py`.

## Variable frame rate from phones

Symptom: audio drifts out of sync with video after preparation.

Phones record with variable frame rate. The kit does not force a constant
frame rate when preparing. Compare the rates with:

    ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate,avg_frame_rate -of default=noprint_wrappers=1 input.mp4

If `r_frame_rate` and `avg_frame_rate` differ a lot and there is drift,
convert to a constant frame rate before preparing:

    ffmpeg -i input.mp4 -vf fps=30 -c:a copy input-cfr.mp4

## Silence threshold

Symptom: silence cutting eats quiet speech, or keeps room noise.

`cortar_silencios.py` uses -40 dB by default. A threshold that is too
high cuts quiet speech; one that is too low keeps room noise. Run it
first with `--listar` to see the detected intervals and listen to the
segment before cutting. Adjust with `--limiar` and `--duracao-minima`.

## Subtitle too long

Symptom: the subtitle covers the picture or there is no time to read it
on a phone.

Split each segment into short subtitles:

    python ferramentas/gerar_srt.py transcript.json subtitles.srt --palavras-por-legenda 3

Check the file with `validar_srt.py` and compare text and sync against
the speech. The transcript must be a list of segments with `start`,
`end` and `text`; invalid JSON or a segment missing those fields gives a
clean error.

## The review sheet is not enough

Symptom: the review frames look right, but the final video has a problem
with motion, sync or speech.

`folha_revisao.py` produces frames and a review form. The sheet does not
check motion, sync or speech intelligibility. Watch the video and listen
to the full audio before approving.

## Existing output

Symptom: a tool refuses to run and asks for another output name.

The tools never overwrite the input or an existing output. Pick a new
name. To redo a test, delete the previous output or use another name.
