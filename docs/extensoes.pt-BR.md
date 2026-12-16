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

## Teste de cena

O inventário funciona com Python 3 e sem rede. Ele procura executáveis no PATH e conta pastas de estilo com STYLE.md, excluindo modelos internos. Uma ferramenta encontrada ainda pode precisar de configuração.

    python tools/check_creative.py
    python tools/check_creative.py --library "/caminho/lemo-opuscar" --render

A segunda chamada executa código da biblioteca indicada. Use uma cópia confiável do [Lemo Opuscar](https://github.com/lemomo-ai/lemo-opuscar) com as dependências básicas e o navegador instalados conforme o projeto. Confira Node, FFmpeg e FFprobe no PATH. Sem --library, o programa usa LEMO_OPUSCAR_HOME ou a pasta lemo-opuscar do usuário.

O teste desenha uma linha crescente e verifica H.264, 360 × 640, 24 fps, 24 quadros decodificados e variação entre eles. Os arquivos temporários são removidos ao sair. O JSON informa o resultado. Código 1 indica falha na prova. Confira som, legibilidade e ritmo na produção real.

Para uma viagem, confira a rota antes de usar map-explainer. Para um álbum histórico, confira a procedência das imagens antes de escolher vintage-collage. Em um relato breve, experimente watercolor. Leia o STYLE.md escolhido e faça uma prova com uma só cena antes do filme completo.

Para pesquisa pública, [Agent Reach](https://github.com/Panniantong/Agent-Reach) é opcional. Remova informações pessoais antes de consultar e volte à fonte original. Antes de habilitar uma skill, examine seus scripts e rode `skillspector scan CAMINHO --no-llm --format json` com [SkillSpector](https://github.com/NVIDIA/SkillSpector). A análise estática pode deixar passar problemas. [Ponytail](https://github.com/StarQuant/ponytail-skill) pode ajudar a simplificar scripts. Preserve os testes e as decisões de montagem.
