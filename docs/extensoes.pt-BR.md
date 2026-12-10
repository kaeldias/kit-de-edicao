# Ferramentas de análise e áudio

Os exemplos usam `python` do ambiente virtual criado pelo instalador. No Windows, use `.venv\Scripts\python.exe`. No macOS e Linux, use `.venv/bin/python`. Execute os comandos na raiz do kit.

## Folhas de imagens

`python ferramentas/juntar_quadros.py grade.jpg foto1.jpg foto2.jpg --colunas 2 --altura 480` cria uma grade; o primeiro argumento é o arquivo de saída, que precisa ter um nome novo. Pillow já faz parte da instalação. Para examinar um vídeo ao longo do tempo, use `ferramentas/folha_revisao.py`.

## Tom de voz

`python ferramentas/medir_tom.py fala.wav 10` estima a frequência fundamental mediana, em Hz, a cada dez segundos. Retorna zero em trechos sem quadros de voz suficientes. O resultado é uma estimativa, afetada por ruído e música. Exige FFmpeg e NumPy, instalados na configuração básica.

## Batidas musicais

Instale a dependência opcional no ambiente virtual com `python -m pip install librosa`. Depois execute `python ferramentas/batidas.py musica.mp3 batidas.json`. O arquivo deve ser novo. O JSON contém BPM, batidas e ataques estimados. A lista `compassos` considera grupos de quatro batidas a partir da primeira batida detectada, que pode não coincidir com o início musical real.

## Separação de voz e acompanhamento

Instale opcionalmente Demucs no ambiente virtual com `python -m pip install demucs`, observando a disponibilidade do PyTorch para seu sistema. Execute `python ferramentas/separar_audio.py entrada.mp4 saida-separada`, com uma pasta de saída que ainda não exista. O processamento usa CPU e produz `voz.wav` e `fundo.wav`. Na primeira execução, o Demucs pode baixar pesos de modelo e exigir acesso à internet e espaço em disco. Voz e fundo podem conter artefatos e precisam ser ouvidos antes de usar.
