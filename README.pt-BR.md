# Kit de edição local

[![Testes de instalação](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml/badge.svg)](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB)](https://www.python.org/downloads/)
[![Sistemas](https://img.shields.io/badge/sistemas-Windows%20%7C%20macOS%20%7C%20Linux-555)](#instalação)
[![Código MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-green)](LICENSES/MIT.txt)
[![Textos CC BY 4.0](https://img.shields.io/badge/textos-CC%20BY%204.0-lightgrey)](LICENSES/CC-BY-4.0.txt)

Edite vídeos curtos no seu computador com Python e FFmpeg, sozinho ou com a ajuda de uma IA. O kit prepara mídia, normaliza o áudio, corta silêncios, gera e confere legendas SRT e monta folhas de revisão. Os comandos rodam localmente; arquivos pessoais não precisam ser enviados a serviços externos.

[English](README.md) · [Baixar ZIP](https://github.com/kaeldias/kit-de-edicao/archive/refs/heads/main.zip) · [Tutorial](docs/tutorial.pt-BR.md) · [Toda a documentação](docs/README.md) · [Continuidade entre IAs](AGENTS.md) · [Novidades](CHANGELOG.md)

## Sumário

- [Comece em três passos](#comece-em-três-passos)
- [Exemplo: O Soldado Desarmado](#exemplo-o-soldado-desarmado)
- [Use com sua IA](#use-com-sua-ia)
- [O que vem no kit](#o-que-vem-no-kit)
- [Instalação](#instalação)
- [Experimente sem arquivos pessoais](#experimente-sem-arquivos-pessoais)
- [Fluxo de edição](#fluxo-de-edição)
- [Ferramentas adicionais](#ferramentas-adicionais)
- [Teste de cena sem material pessoal](#teste-de-cena-sem-material-pessoal)
- [Pesquisa de fontes e mídia](#pesquisa-de-fontes-e-mídia)
- [Documentação](#documentação)
- [Problemas comuns](#problemas-comuns)
- [Contribuir](#contribuir)
- [Uso, publicação e licença](#uso-publicação-e-licença)

## Comece em três passos

1. [Baixe o ZIP](https://github.com/kaeldias/kit-de-edicao/archive/refs/heads/main.zip) e extraia.
2. Abra o terminal na pasta extraída e rode o instalador do seu sistema:

   ```powershell
   # Windows
   powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste
   ```

   ```bash
   # macOS ou Linux
   bash instalar.sh --test
   ```

3. Abra a pasta inteira no seu assistente e peça: “Tenho uma ideia para um Reel e nunca escrevi um roteiro. Me guie até o primeiro corte.”

**Prefere instalar pelo chat?** Extraia o ZIP, abra a pasta inteira no seu assistente e cole: “Leia o README.pt-BR.md desta pasta, execute o instalador adequado ao meu sistema e me guie no primeiro exercício.” Se o aplicativo pedir permissão para usar o terminal, confira o comando exibido.

## Exemplo: O Soldado Desarmado

Da cena ao corte.

![Abertura animada do episódio, com Desmond no alojamento e um close de sua reação](exemplos/soldado-desarmado/abertura.gif)

“Tá vendo aquele cara quase levando uma bota na cara? É, esse sou eu.” Na abertura de Sael Dias, vemos Desmond de fora antes de descobrir que é ele quem conta a história. Repare no corte para o rosto e em como a expressão muda enquanto a pergunta ainda está na tela. Trecho sem som da Parte 1, com as legendas da montagem original. O roteiro desta abertura está comentado no [kit de escrita](https://github.com/kaeldias/kit-de-escrita/blob/main/README.pt-BR.md).

## Use com sua IA

[English version of these instructions](README.md#use-with-your-ai-assistant)

Depois de rodar o instalador, abra a **pasta extraída inteira** no aplicativo. As skills ficam registradas dentro dela.

| Aplicativo | Onde começar |
|---|---|
| Codex | Abra a pasta como projeto e inicie um chat. O Codex encontra as skills em `.agents/skills`. |
| Claude Code | Abra o terminal na pasta e execute `claude`. As skills ficam em `.claude/skills`. |
| VS Code com GitHub Copilot | Use **Arquivo → Abrir Pasta** e abra o chat do Copilot no modo agente. O kit registra as skills em `.github/skills`. |
| Google Antigravity | Abra a pasta como workspace e inicie um chat do agente. As skills ficam em `.agents/skills`. |

Experimente dizer **“Tenho uma ideia para um Reel e nunca escrevi um roteiro. Me guie até o primeiro corte.”** Se já gravou, diga **“Tenho dois takes. Me ajude a escolher a abertura.”** A IA usa o material disponível, explica uma decisão por vez e registra onde você parou. Se a skill não aparecer, abra um novo chat na pasta e peça para ler `AGENTS.md` e `skills/kit-editing-coach/SKILL.md`. Você usa a conta ou extensão do assistente escolhido.

Para aprender passo a passo, este primeiro pedido funciona em qualquer um dos aplicativos:

> Use kit-editing-coach. Me acompanhe no primeiro exemplo, uma etapa por vez. Explique o que muda em cada etapa e me deixe conferir o resultado. Salve nosso progresso no CONTINUAR.md do meu projeto para eu continuar com outra IA.

| Skill | Para que serve |
|---|---|
| [kit-editing-coach](skills/kit-editing-coach/SKILL.md) | Acompanha quem está começando, da ideia ou da gravação até a exportação, e registra a continuidade em `CONTINUAR.md`. |
| [brag-slim](skills/brag-slim/SKILL.md) | Planeja um vídeo curto de demonstração para um site ou aplicativo. Skill de terceiros, com [licença MIT](skills/brag-slim/LICENSE). |

## O que vem no kit

| Tarefa | Ferramenta | Precisa de |
|---|---|---|
| Organizar as gravações | `ferramentas/inventariar_midia.py` | FFprobe |
| Preparar cópias para edição, com GPU ou CPU | `ferramentas/preparar_midia.py` | FFmpeg |
| Cortar silêncios | `ferramentas/cortar_silencios.py` | FFmpeg |
| Equilibrar o volume em dois passos | `ferramentas/normalizar_audio_2passos.py` | FFmpeg |
| Transcrever falas | `ferramentas/transcrever.py`, `ferramentas/transcrever_openvino.py` | Opcional: faster-whisper ou OpenVINO |
| Encontrar recados falados na gravação | `ferramentas/notas_gravacao.py` | Transcrição em JSON |
| Gerar e conferir legendas SRT | `ferramentas/gerar_srt.py`, `ferramentas/validar_srt.py` | Incluído |
| Criar efeitos sonoros sintéticos | `ferramentas/gerar_sfx.py` | Incluído |
| Revisar a montagem em quadros | `ferramentas/folha_revisao.py`, `ferramentas/juntar_quadros.py` | FFmpeg e Pillow |
| Conferir o vídeo exportado para Reels, TikTok, Shorts ou YouTube | `ferramentas/verificar_entrega.py` | FFmpeg |
| Analisar um vídeo de referência | `ferramentas/analisar_referencia.py` | FFmpeg |
| Planejar cenas para IA | `ferramentas/prompt_cinema_json.py`, `ferramentas/curvas_movimento.py` | Incluído |
| Medir tom de voz, detectar batidas, separar voz | `ferramentas/medir_tom.py`, `ferramentas/batidas.py`, `ferramentas/separar_audio.py` | Opcional: librosa ou Demucs |
| Gravar um perfil de estilo do projeto | `ferramentas/configurar_perfil.py` | Incluído |
| Conferir codificador, NPU e programas de apoio | `ferramentas/hardware.py`, `tools/npu.py`, `tools/add_tool.py` | Incluído |

O [catálogo por tarefa](docs/ferramentas.pt-BR.md) traz o comando completo de cada linha e o que conferir no resultado. Os nomes dos scripts, as opções e as mensagens estão em português.

## Instalação

O kit funciona em computadores de diferentes marcas com Windows, macOS ou Linux. Para exportar em H.264, basta a CPU e uma versão do FFmpeg com libx264.

### Windows

Abra o PowerShell na pasta do repositório e execute:

    powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste

### macOS e Linux

Abra o terminal na pasta do repositório e execute:

    bash instalar.sh --test

### Opções do instalador

| Windows | macOS e Linux | O que faz |
|---|---|---|
| `-Teste` | `--test` | Cria um vídeo sintético de quatro segundos em `saidas` e confere o preparo. |
| `-Drivers` | `--drivers` | Abre a atualização de drivers do sistema. Veja [hardware](docs/hardware.pt-BR.md). |
| `-PularSkills` | `--skip-skills` | Instala sem registrar as skills nas pastas dos assistentes. |

O instalador também atende pelos nomes `install.ps1` e `install.sh`, os mesmos do kit de escrita, com as mesmas opções. No Windows, `-Test` e `-SkipSkills` valem como `-Teste` e `-PularSkills`.

### O que o instalador faz

O instalador cria um ambiente Python isolado, registra as skills embarcadas e tenta instalar Python, suporte a venv e FFmpeg quando faltam. Usa winget no Windows, Homebrew no macOS, apt ou dnf em sistemas Linux compatíveis. Em outros sistemas, instale os requisitos pelo gerenciador disponível. O teste cria um vídeo sintético em saidas. Os [testes de instalação](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml) mostram o resultado mais recente em cada sistema.

Também cria projeto-inicial com pastas para originais, edições e exportações, além de uma nota de continuidade entre IAs. A reinstalação preserva a nota e o trabalho existente. Essa pasta fica ignorada pelo Git.

Use .venv/Scripts/python.exe no Windows ou .venv/bin/python no macOS/Linux para executar as ferramentas. Para exportar diretamente pela CPU, execute `ferramentas/preparar_midia.py entrada.mp4 saida.mp4 --cpu` com o Python do ambiente.

### Requisitos

- Python 3.10 ou posterior e FFmpeg/FFprobe disponíveis no PATH. Para HDR, o FFmpeg precisa dos filtros `zscale` e `tonemap`.
- Instale as dependências na pasta do projeto: `python -m pip install -r requirements.txt`. A instalação busca pacotes na internet; não inclui modelos de IA.
- O preparo testa os codificadores disponíveis e usa a CPU quando necessário. O instalador também verifica a presença de uma NPU.

## Experimente sem arquivos pessoais

No terminal, na pasta do kit, crie um vídeo sintético e rode:

```powershell
mkdir saidas
ffmpeg -f lavfi -i testsrc2=size=360x640:rate=24:duration=4 -f lavfi -i sine=frequency=440:sample_rate=48000:duration=4 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest saidas/exemplo.mp4
python ferramentas/preparar_midia.py saidas/exemplo.mp4 saidas/preparado.mp4
python ferramentas/normalizar_audio_2passos.py saidas/preparado.mp4 saidas/normalizado.mp4
python ferramentas/folha_revisao.py saidas/normalizado.mp4 saidas/revisao --passo 1
python ferramentas/gerar_sfx.py saidas/efeitos
```

As ferramentas exigem destinos novos. A folha reúne quadros com tempos e cria um formulário de revisão. Os efeitos são sintetizados localmente. A normalização define o volume, mas não remove ruído; escute e confira o áudio final, inclusive após compressão AAC. Para outros formatos e alvos: `python ferramentas/normalizar_audio_2passos.py --help`.

O [tutorial](docs/tutorial.pt-BR.md) continua daqui: corta um trecho do vídeo sintético e exporta um MP4 novo.

## Fluxo de edição

1. Mantenha os originais em uma pasta separada. Prepare cópias para edição; a conversão HDR para SDR deve ser conferida visualmente.
2. Monte o vídeo em seu editor. Planeje a abertura, preserve o sentido das falas e use cortes e efeitos a serviço da história.
3. Acrescente legendas revisadas, legíveis e afastadas das bordas e dos controles das plataformas. Para criar um rascunho, transcreva o áudio e converta os trechos para SRT com os comandos do [catálogo](docs/ferramentas.pt-BR.md).
4. Normalize se necessário, gere a folha, assista e escute o vídeo completo. Verifique sincronização, cortes, textos, privacidade e qualidade em uma tela pequena. A folha não substitui essa revisão.
5. Exporte uma cópia adequada ao destino e confira o arquivo exportado com `python ferramentas/verificar_entrega.py video.mp4 --plataforma reels` (ou `tiktok`, `shorts`, `youtube`). A ferramenta aponta tamanho, proporção, duração, rotação do celular, formato de cor, codificação e volume fora do esperado, e diz como resolver. Veja [guia de revisão](docs/revisao.md).

## Ferramentas adicionais

```powershell
# A pasta de entrada deve conter MP4 e ainda não ter resultados anteriores
python ferramentas/analisar_referencia.py pasta_de_referencias --gerar-guia
python ferramentas/prompt_cinema_json.py --teste
python ferramentas/curvas_movimento.py
python ferramentas/validar_srt.py exemplos/legenda.srt
```

A análise de referência amostra imagens e estima cortes, cores e variação visual; não transcreve nem identifica a intenção ou movimento real da câmera. As medições são aproximações que precisam de revisão humana. O exemplo de prompt descreve uma personagem fictícia e serve como ponto de partida, sem garantir consistência. Curvas Bézier são funções para uso em scripts; não criam movimento real em uma cena estática. O validador SRT verifica estrutura, ordem e sobreposições, mas não confere o texto, sincronia com a fala ou adequação visual.

Leia [fluxo de vídeo e IA local](docs/video-ia-local.md) para conhecer ferramentas opcionais e limitações de hardware. Nenhum modelo é incluído ou baixado automaticamente.

## Teste de cena sem material pessoal

Rode `python tools/check_creative.py` para localizar ferramentas opcionais e listar os estilos disponíveis. Com o Lemo Opuscar instalado e revisado, use `python tools/check_creative.py --render` para gerar e validar um vídeo temporário. [Preparação, critérios e escolha de estilo](docs/extensoes.pt-BR.md#teste-de-cena).

## Pesquisa de fontes e mídia

Use Python 3.10+ na raiz do kit. A consulta retorna até cinco registros e tenta outra fonte em caso de erro ou falta de resultados. [Exemplos, licenças e uso sem internet](docs/sources.md).

~~~sh
python -X utf8 tools/kit_sources.py audio rain
python -X utf8 tools/kit_sources.py video rain
python -X utf8 tools/retention.py
~~~

O último comando compara duas aberturas com dados fictícios. [Como medir a retenção](docs/retention.md).

## Documentação

| Guia | Para quê |
|---|---|
| [Tutorial: da gravação à exportação](docs/tutorial.pt-BR.md) | Primeira edição, com um vídeo sintético. |
| [Ferramentas por tarefa](docs/ferramentas.pt-BR.md) | O comando certo para cada tarefa. |
| [Quem faz o quê na edição](docs/papeis.pt-BR.md) | Trabalhar com uma IA em papéis de produção. |
| [Revisão de vídeo curto](docs/revisao.md) | Conferir antes de aprovar e publicar. |
| [Armadilhas](docs/armadilhas.md) | Quando algo sai diferente do esperado. |
| [Hardware, NPU e drivers](docs/hardware.pt-BR.md) | Usar GPU ou NPU. |
| [Ferramentas de análise e áudio](docs/extensoes.pt-BR.md) | Tom de voz, batidas, grade de quadros e separação de voz. |
| [Vídeo e IA local](docs/video-ia-local.md) | Gerar imagens e vídeo no próprio computador. |
| [Skills e continuidade](docs/skills.pt-BR.md) | Passar o projeto de uma IA para outra. |

O [índice da documentação](docs/README.md) mostra cada guia em português e em inglês.

## Problemas comuns

Comece pelo diagnóstico. Ele não altera nada e diz o que falta e como resolver:

```bash
python tools/diagnostico.py
```

- A preparação ficou lenta, o áudio saiu de sincronia ou a ferramenta recusou a saída: veja [armadilhas](docs/armadilhas.md).
- A GPU ou a NPU não foi usada: veja [hardware](docs/hardware.pt-BR.md) e rode `ferramentas/hardware.py` com o Python do kit.
- A skill não apareceu no assistente: abra um novo chat na pasta e peça para ler `AGENTS.md` e `skills/kit-editing-coach/SKILL.md`.

Se o problema continuar, [abra uma issue](https://github.com/kaeldias/kit-de-edicao/issues/new/choose) com o comando, a mensagem de erro e o resumo final do diagnóstico.

## Contribuir

Correções, relatos de problemas e sugestões são bem-vindos. Veja [como contribuir](CONTRIBUTING.md) para rodar as verificações no seu computador antes de enviar uma mudança. As mudanças de cada versão ficam em [CHANGELOG.md](CHANGELOG.md). Quem participa segue o [código de conduta](CODE_OF_CONDUCT.md).

## Uso, publicação e licença

`saidas/` e formatos comuns de mídia são ignorados pelo Git, mas revise todos os arquivos antes de publicar: regras de exclusão não garantem privacidade e arquivos já rastreados precisam de atenção adicional. O código está sob MIT e os textos e modelos próprios sob CC BY 4.0; consulte [LICENSE.md](LICENSE.md). Dependências têm licenças próprias.

O [kit de escrita](https://github.com/kaeldias/kit-de-escrita/blob/main/README.pt-BR.md) complementa este kit com briefings, roteiros e continuidade.
