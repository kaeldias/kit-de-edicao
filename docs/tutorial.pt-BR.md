# Da gravação à exportação

Execute o instalador do [guia em português](../README.pt-BR.md). O exemplo abaixo cria um vídeo sintético, remove o segundo do meio e exporta um MP4 novo. Execute no PowerShell, na pasta do repositório. Se o diretório já existir, escolha outro.

No macOS e no Linux, use os mesmos comandos no terminal, substituindo .venv/Scripts/python.exe por .venv/bin/python. Crie a pasta com mkdir -p saidas/tutorial. Os dois comandos do FFmpeg são iguais.

    mkdir saidas/tutorial
    ffmpeg -f lavfi -i testsrc2=size=360x640:rate=24:duration=4 -f lavfi -i sine=frequency=440:sample_rate=48000:duration=4 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest saidas/tutorial/original.mp4
    ffmpeg -i saidas/tutorial/original.mp4 -filter_complex "[0:v]trim=start=0:end=1,setpts=PTS-STARTPTS[v0];[0:a]atrim=start=0:end=1,asetpts=PTS-STARTPTS[a0];[0:v]trim=start=2:end=4,setpts=PTS-STARTPTS[v1];[0:a]atrim=start=2:end=4,asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -c:a aac saidas/tutorial/cortado.mp4
    .venv/Scripts/python.exe ferramentas/normalizar_audio_2passos.py saidas/tutorial/cortado.mp4 saidas/tutorial/final.mp4
    .venv/Scripts/python.exe ferramentas/folha_revisao.py saidas/tutorial/final.mp4 saidas/tutorial/revisao --passo 1

O corte mantém os segundos 0–1 e 2–4. O FFmpeg junta áudio e vídeo e os codifica novamente. O arquivo final tem áudio normalizado. Assista e escute, sobretudo no corte. Consulte o [guia de revisão](revisao.md). Crie e revise legendas no editor e use o validador SRT para encontrar erros estruturais.

Na sua gravação, trabalhe com uma cópia e ajuste os tempos após rever a ação. Confira cada exportação na plataforma de destino. Registre as decisões na [nota de continuidade](skills.pt-BR.md) para outra IA continuar. Veja um exemplo pronto deste fluxo: a abertura de O Soldado Desarmado no [guia em português](../README.pt-BR.md).
