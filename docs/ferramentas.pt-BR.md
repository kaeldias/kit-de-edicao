# Ferramentas por tarefa

Depois de instalar o kit, abra um terminal na pasta dele. Nos exemplos, substitua `PYTHON` por `.venv\Scripts\python.exe` no Windows ou `.venv/bin/python` no macOS e Linux. Troque nomes de arquivos pelos seus. Coloque os originais na pasta de projeto escolhida.

| Tarefa | Comando ou recurso | O que é necessário |
| --- | --- | --- |
| Organizar as gravações | `PYTHON ferramentas/inventariar_midia.py projeto-inicial/originais` | Incluído. FFprobe examina a pasta e mostra um JSON com duração, vídeo e áudio. |
| Preparar vídeo para edição | `PYTHON ferramentas/preparar_midia.py entrada.mp4 preparado.mp4` | Incluído. FFmpeg. Acrescente `--cpu` para codificação por CPU. |
| Analisar uma referência visual | `PYTHON ferramentas/analisar_referencia.py pasta_de_referencias` | Incluído. Forneça vídeos de referência e uma pasta para os resultados. |
| Transcrever falas | `PYTHON ferramentas/transcrever.py entrada.mp4 fala.json --idioma en` | Opcional. Instale `PYTHON -m pip install faster-whisper`; o modelo `small` é baixado no primeiro uso. Processamento por CPU, com marcação de palavras. Troque o modelo por `--modelo nome` e idioma por `--idioma en`. Revise os resultados. |
| Encontrar recados falados | `PYTHON ferramentas/notas_gravacao.py fala.json recados.json --inicio "nota de edição" --fim "fim da nota"` | Incluído. Diga “nota de edição” e finalize com “fim da nota”. Confira os tempos antes de cortar. Aceita JSON da transcrição acima. |
| Equilibrar volume | `PYTHON ferramentas/normalizar_audio_2passos.py entrada.wav saida.wav` | Incluído. FFmpeg com filtro loudnorm. O resultado deve ser escutado. |
| Cortar silêncios | `PYTHON ferramentas/cortar_silencios.py entrada.mp4 saida.mp4 --limiar -40 --duracao-minima 0.5` | Incluído. FFmpeg com silencedetect. Use `--listar` para ver os intervalos antes de cortar. Ouça o resultado antes de usar. |
| Criar perfil de estilo | `PYTHON ferramentas/configurar_perfil.py projeto-inicial` | Incluído. Pergunta ritmo, legenda, volume, fontes e cores e grava perfil.json no projeto. |
| Criar legenda curta | `PYTHON ferramentas/gerar_srt.py transcricao.json legenda.srt --palavras-por-legenda 3` | Incluído. Divide cada trecho em legendas de até N palavras. |
| Criar efeitos sonoros | `PYTHON ferramentas/gerar_sfx.py efeitos` | Incluído. Pasta de saída nova. Efeitos sintéticos para escolher e ajustar na montagem. |
| Conferir arquivo de legendas | `PYTHON ferramentas/validar_srt.py legenda.srt` | Incluído. Confere formato e tempos. Compare texto e sincronia com a fala. |
| Conferir antes de publicar | `PYTHON ferramentas/verificar_entrega.py video.mp4 --plataforma reels` | Incluído. FFmpeg. Confere tamanho, proporção, duração, rotação, formato de cor (yuv420p), codificação e volume (-14 LUFS ±2, pico até -1 dBTP) para reels, tiktok, shorts ou youtube. Use `--sem-volume` para ir mais rápido e `--duracao-max` se o limite da sua conta for outro. |
| Revisar a montagem | `PYTHON ferramentas/folha_revisao.py video.mp4 revisao` | Incluído. Gera quadros com tempo e um formulário de revisão. Assista ao vídeo e ouça o áudio também. |
| Planejar imagens e cenas | `PYTHON ferramentas/prompt_cinema_json.py --teste` | Incluído. Modelo de prompt para personagens, enquadramento e continuidade. |
| Detectar batidas musicais | `PYTHON ferramentas/batidas.py musica.mp3 batidas.json` | Opcional. Instale `PYTHON -m pip install librosa`. Veja [ferramentas de áudio](extensoes.pt-BR.md). |
| Medir tom de voz | `PYTHON ferramentas/medir_tom.py fala.wav 10` | Incluído. Estima a frequência fundamental mediana por trecho. Veja [ferramentas de áudio](extensoes.pt-BR.md). |
| Montar grade de quadros | `PYTHON ferramentas/juntar_quadros.py grade.jpg foto1.jpg foto2.jpg --colunas 2 --altura 480` | Incluído. O primeiro argumento é o arquivo de saída, que precisa ser novo. Veja [ferramentas de áudio](extensoes.pt-BR.md). |
| Separar voz e acompanhamento | `PYTHON ferramentas/separar_audio.py entrada.mp4 saida-separada` | Opcional. Instale `PYTHON -m pip install demucs`. Veja [ferramentas de áudio](extensoes.pt-BR.md). |
| Continuar com outra IA | Copie `docs/handoff-template.md` para o projeto e preencha decisões e próximos passos. | Incluído. O instalador cria um modelo em `projeto-inicial/CONTINUAR.md`. |
| Aprender edição | [Tutorial](tutorial.pt-BR.md), [revisão](revisao.md), [armadilhas](armadilhas.md) e [skills](skills.pt-BR.md) | Incluídos. O tutorial percorre o primeiro vídeo. |

Para corte, montagem e mixagem com uma linha do tempo, use um editor compatível com seu sistema. Para geração de cenas e ferramentas adicionais de IA, consulte o [guia de IA local](video-ia-local.md) e siga a instalação e as licenças dos projetos escolhidos. Modelos, vídeos e vozes pertencem aos respectivos projetos e exigem arquivos próprios.

O kit público reúne recursos gerais. Projetos específicos, logins, mídia de família e gravações pessoais do kit original exigem material do próprio usuário.

## Áudio, voz e transcrição por acelerador

Para preparar dependências opcionais, use o Python do ambiente do kit indicado acima. Cada projeto externo pode exigir outras versões de Python, drivers, armazenamento e licença.

**Separar voz e música.** Demucs é um projeto externo. Instale com `PYTHON -m pip install demucs`, depois execute `PYTHON -m demucs --two-stems vocals -d cpu -o separacao entrada.wav`. O modelo é baixado na primeira execução e os arquivos de voz e acompanhamento ficam em subpastas de `separacao`. Ouça a separação antes de usar. Confira a instalação e a licença no [projeto Demucs](https://github.com/facebookresearch/demucs).

**Transcrição Intel em CPU, GPU ou NPU.** Instale `PYTHON -m pip install openvino-genai huggingface-hub`. Para baixar um modelo, execute `PYTHON -c "from huggingface_hub import snapshot_download; snapshot_download('OpenVINO/whisper-small-int8-ov', local_dir='saidas/modelos/whisper-small-int8-ov')"`. Depois execute:

```text
PYTHON ferramentas/transcrever_openvino.py entrada.wav transcricao.json --modelo saidas/modelos/whisper-small-int8-ov --dispositivo CPU
```

Troque `CPU` por `GPU` ou `NPU` após consultar os dispositivos com `PYTHON -c "import openvino as ov; print(ov.Core().available_devices)"`, verificar a NPU com `PYTHON tools/npu.py` e consultar [hardware](hardware.pt-BR.md). O script salva trechos com tempos, sem tempos por palavra. Em outro processador, use a transcrição faster-whisper indicada na tabela. `PYTHON ferramentas/indice_transcricao_local.py transcricao.json` mostra um índice compacto e `--contexto ID` recupera o trecho com vizinhos.

**Voz sintética e clonagem.** O kit local usa Chatterbox e Kokoro, projetos externos que dependem de modelos e ambientes próprios. Comece pelas instruções oficiais de [Chatterbox](https://github.com/resemble-ai/chatterbox) ou [Kokoro](https://github.com/hexgrad/kokoro), instale os requisitos para o sistema e gere um trecho curto antes de produzir o roteiro. O áudio de referência pertence a cada pessoa. Confira autorização e licença de voz, modelo e conteúdo.

## Cenas, modelagem e acabamento

**Cenas por IA.** Instale o [ComfyUI](https://github.com/Comfy-Org/ComfyUI) pelas instruções de seu sistema. Para Wan 2.2, abra o modelo de fluxo compatível com a versão e siga o [tutorial oficial Wan](https://docs.comfy.org/tutorials/video/wan/wan2_2); coloque os modelos nas pastas indicadas pelo tutorial e teste um clipe pequeno. O fluxo e os modelos são instalados à parte. Hardware, memória e versões determinam o que pode rodar.

**Modelagem e animação.** Instale [Blender](https://www.blender.org/download/), crie um projeto, modele ou importe personagens e cenários, faça rig e animação na linha do tempo e renderize um teste curto. Os personagens, rigs e cenas pessoais do kit local dependem dos arquivos de cada projeto.

**Fluidez, ampliação e som.** RIFE, SeedVR2 e MMAudio são extensões/modelos independentes de ComfyUI. Instale cada um pelo respectivo projeto, confirme dependências e licença, carregue o fluxo compatível e compare uma amostra com o clipe original antes de processar o vídeo todo. As configurações variam conforme versão e hardware. Para fluxo de edição e critérios de revisão, use o [guia de IA](video-ia-local.md) e a [rubrica](revisao.md).

## Cobertura do kit local

Estão incluídos os recursos da tabela, inventário, índice de transcrição e instruções entre IAs. Os módulos externos acima ampliam separação de áudio, voz, vídeo por IA e 3D. Scripts feitos para episódios específicos, interfaces de publicação em contas pessoais e modelos com distribuição própria precisam de adaptação ou instalação independente. Consulte o projeto original antes de redistribuir componentes de terceiros.

**Criar legenda inicial.** Depois de transcrever, execute PYTHON ferramentas/gerar_srt.py transcricao.json legenda.srt. Revise texto, divisões e sincronia no editor e confira com PYTHON ferramentas/validar_srt.py legenda.srt.

**Reduzir ruído da gravação.** Para comparar uma limpeza de fala com o áudio original, use o [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) em um ambiente separado. Exporte um trecho de voz em WAV a 48 kHz, processe com a versão indicada pelo projeto e compare palavras com sons de “s” e “f” em volumes semelhantes. Guarde a alternativa que preservar melhor as palavras.

**Usar uma IA auxiliar local.** Com [Ollama](https://ollama.com/download) instalado, execute `ollama list` para conferir os modelos disponíveis. Escolha um que caiba na memória do computador, rode `ollama run NOME_DO_MODELO` e peça uma revisão específica, como “Qual frase deste roteiro é difícil de dizer em voz alta?”. Entregue apenas o trecho necessário. Leia a sugestão antes de aplicá-la. O projeto continua em CONTINUAR.md para qualquer assistente.

Veja também [batidas, tom de voz, grade de quadros e separação de voz](extensoes.pt-BR.md) e os [papéis da IA na produção](papeis.pt-BR.md).
