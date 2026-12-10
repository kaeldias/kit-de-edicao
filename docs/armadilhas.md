# Armadilhas

Lições de campo do kit. Cada item descreve o sintoma, o que o kit faz e
como conferir antes de seguir.

## Codificador de hardware ausente

Sintoma: a preparação do vídeo fica lenta, mesmo com placa de vídeo.

O kit testa os codificadores de hardware e usa libx264 quando nenhum
funciona. `preparar_midia.py` tenta o codificador de hardware e volta para
o software se a codificação falhar. No Linux sem Intel Quick Sync, o
fallback para libx264 é o comportamento esperado, não um erro.

Confira qual codificador o kit escolhe:

    python ferramentas/codificador.py

Para forçar CPU, use `preparar_midia.py entrada.mp4 preparado.mp4 --cpu`.

## Normalização em dois passos

Sintoma: o volume normalizado sai diferente do esperado, ou o script
recusa o arquivo.

`normalizar_audio_2passos.py` mede o áudio primeiro e só depois aplica o
loudnorm. Um arquivo de silêncio total não tem medição válida e o script
avisa com erro limpo, sem gerar saída. Ouça o resultado: o AAC pode mudar
o pico depois da exportação. Confira o arquivo exportado com
`folha_revisao.py`.

## Taxa de quadros variável de celular

Sintoma: o áudio sai de sincronia com o vídeo depois do preparo.

Celulares gravam com taxa de quadros variável. O kit não força taxa
constante no preparo. Compare as taxas com:

    ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate,avg_frame_rate -of default=noprint_wrappers=1 entrada.mp4

Se `r_frame_rate` e `avg_frame_rate` divergirem muito e houver deriva,
converta para taxa constante antes de preparar:

    ffmpeg -i entrada.mp4 -vf fps=30 -c:a copy entrada-cfr.mp4

## Limiar de silêncio

Sintoma: o corte de silêncio come fala baixa, ou mantém ruído de sala.

`cortar_silencios.py` usa -40 dB por padrão. Limiar alto demais corta
fala baixa; limiar baixo demais mantém ruído. Rode primeiro com
`--listar` para ver os intervalos detectados e ouça o trecho antes de
cortar. Ajuste com `--limiar` e `--duracao-minima`.

## Legenda longa demais

Sintoma: a legenda cobre a imagem ou não dá tempo de ler no celular.

Divida cada trecho em legendas curtas:

    python ferramentas/gerar_srt.py transcricao.json legenda.srt --palavras-por-legenda 3

Confira o arquivo com `validar_srt.py` e compare texto e sincronia com a
fala. A transcrição precisa ser uma lista de segmentos com `start`, `end`
e `text`; JSON inválido ou segmento sem esses campos dá erro limpo.

## Folha de revisão não basta

Sintoma: os quadros da revisão parecem certos, mas o vídeo final tem
problema de movimento, sincronia ou fala.

`folha_revisao.py` gera quadros e um formulário. A folha não verifica
movimento, sincronia nem inteligibilidade da fala. Assista ao vídeo e
ouça o áudio inteiro antes de aprovar.

## Saída existente

Sintoma: a ferramenta recusa rodar e pede outro nome de saída.

As ferramentas nunca sobrescrevem a entrada nem uma saída existente.
Escolha um nome novo. Para refazer um teste, apague a saída anterior ou
use outro nome.
