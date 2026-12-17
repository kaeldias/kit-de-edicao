# Kit de edição local

[Baixar ZIP](https://github.com/kaeldias/kit-de-edicao/archive/refs/heads/main.zip) · [Testes de instalação](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml) · [Continuidade entre IAs](AGENTS.md)

## O Soldado Desarmado · Da cena ao corte

![Abertura animada do episódio, com Desmond no alojamento e um close de sua reação](exemplos/soldado-desarmado/abertura.gif)

“Tá vendo aquele cara quase levando uma bota na cara? É, esse sou eu.” Na abertura de Sael Dias, vemos Desmond de fora antes de descobrir que é ele quem conta a história. Repare no corte para o rosto e em como a expressão muda enquanto a pergunta ainda está na tela. Trecho sem som da Parte 1, com as legendas da montagem original.

Primeira vez aqui? Extraia o ZIP, abra o terminal na pasta extraída e execute o instalador abaixo para seu sistema.

**Prefere instalar pelo chat?** Extraia o ZIP, abra a pasta inteira no seu assistente e cole: “Leia o README.pt-BR.md desta pasta, execute o instalador adequado ao meu sistema e me guie no primeiro exercício.” Se o aplicativo pedir permissão para usar o terminal, confira o comando exibido.

[English](README.md) · [Tutorial de edição do início à exportação](docs/tutorial.pt-BR.md) · [Skills e continuidade](docs/skills.pt-BR.md)

O kit funciona em computadores de diferentes marcas com Windows, macOS ou Linux. Para exportar em H.264, basta a CPU e uma versão do FFmpeg com libx264.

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

[Catálogo por tarefa](docs/ferramentas.pt-BR.md) · [Hardware, NPU e drivers](docs/hardware.pt-BR.md) · [Kit de escrita em português](https://github.com/kaeldias/kit-de-escrita/blob/main/README.pt-BR.md)

## Instalação rápida

Abra um terminal na pasta do repositório. No Windows, execute:

    powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste

No macOS ou Linux, execute:

    bash instalar.sh --test

O instalador cria um ambiente Python isolado, registra as skills embarcadas e tenta instalar Python, suporte a venv e FFmpeg quando faltam. Usa winget no Windows, Homebrew no macOS, apt ou dnf em sistemas Linux compatíveis. Em outros sistemas, instale os requisitos pelo gerenciador disponível. O teste cria um vídeo sintético em saidas. Os testes de instalação no início deste guia mostram o resultado mais recente em cada sistema.

Também cria projeto-inicial com pastas para originais, edições e exportações, além de uma nota de continuidade entre IAs. A reinstalação preserva a nota e o trabalho existente. Essa pasta fica ignorada pelo Git.

Use .venv/Scripts/python.exe no Windows ou .venv/bin/python no macOS/Linux para executar as ferramentas. Para exportar diretamente pela CPU, execute `ferramentas/preparar_midia.py entrada.mp4 saida.mp4 --cpu` com o Python do ambiente.

Ferramentas para preparar vídeos, normalizar o áudio, gerar efeitos sonoros e revisar o resultado. Os comandos rodam localmente; arquivos pessoais não precisam ser enviados a serviços externos.

## Requisitos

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

## Fluxo de edição

1. Mantenha os originais em uma pasta separada. Prepare cópias para edição; a conversão HDR para SDR deve ser conferida visualmente.
2. Monte o vídeo em seu editor. Planeje a abertura, preserve o sentido das falas e use cortes e efeitos a serviço da história.
3. Acrescente legendas revisadas, legíveis e afastadas das bordas e dos controles das plataformas. Para criar um rascunho, transcreva o áudio e converta os trechos para SRT com os comandos do [catálogo](docs/ferramentas.pt-BR.md).
4. Normalize se necessário, gere a folha, assista e escute o vídeo completo. Verifique sincronização, cortes, textos, privacidade e qualidade em uma tela pequena. A folha não substitui essa revisão.
5. Exporte uma cópia adequada ao destino e confira o arquivo exportado. Veja [guia de revisão](docs/revisao.md).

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

## Uso e publicação

`saidas/` e formatos comuns de mídia são ignorados pelo Git, mas revise todos os arquivos antes de publicar: regras de exclusão não garantem privacidade e arquivos já rastreados precisam de atenção adicional. O código está sob MIT e os textos e modelos próprios sob CC BY 4.0; consulte [LICENSE.md](LICENSE.md). Dependências têm licenças próprias.

## Aprender com uma IA

Depois da instalação, abra a pasta do kit no Codex, Claude Code ou Antigravity e experimente este primeiro pedido:

> Use kit-editing-coach. Me acompanhe no primeiro exemplo, uma etapa por vez. Explique o que muda em cada etapa e me deixe conferir o resultado. Salve nosso progresso no CONTINUAR.md do meu projeto para eu continuar com outra IA.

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

- [Comparação local e TokenEconomizer opcional](docs/local-comparison.md)
- [Seis cenas editáveis em Manim](exemplos/manim/README.md)
