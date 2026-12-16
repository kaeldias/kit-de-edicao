# Novidades / Changelog

Este arquivo registra as mudanças que afetam quem usa o kit. O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). Ainda não há versões numeradas; as entradas abaixo são agrupadas por data.

This file lists the changes that affect people using the kit. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). There are no numbered releases yet; entries are grouped by date.

## [Não publicado / Unreleased]

### Acrescentado / Added

- `ferramentas/verificar_entrega.py` confere o vídeo exportado para Reels, TikTok, Shorts ou YouTube: tamanho, proporção, duração, rotação do celular, formato de cor, codificação, volume e pico real. Diz como resolver cada item e tem `--json`, `--estrito` e `--sem-volume`.
- Código de conduta (`CODE_OF_CONDUCT.md`), com denúncia pelo próprio GitHub, sem e-mail pessoal.
- O instalador também roda como `install.ps1` e `install.sh`, os nomes do kit de escrita. `instalar.ps1` e `instalar.sh` continuam valendo, e o CI testa os dois nomes.
- `tools/diagnostico.py` confere Python, FFmpeg, ambiente do kit, skills e projeto inicial, diz como resolver o que falta e gera um resumo para issues.
- Testes automáticos em `tests/` para validar_srt, gerar_srt e cortar_silencios, rodados no CI.
- `CITATION.cff` para citar o kit em trabalhos acadêmicos.
- README com selos, sumário, início em três passos, tabela de ferramentas, opções do instalador e problemas comuns, em português e inglês.
- Índice da documentação em `docs/README.md`.
- `CONTRIBUTING.md`, modelos de issue e de pull request.
- Verificação automática de links nos arquivos Markdown (`tools/check_links.py`) e teste de `--help` de cada ferramenta.

### Corrigido / Fixed

- `tools/check_links.py` aceita links e âncoras com espaço ou acento codificado (`%20`, `%C3%A7`), que antes eram dados como quebrados.
- `preparar_midia.py`, `analisar_referencia.py` e `validar_srt.py` explicam em português quando o arquivo ou a pasta de entrada não existe, sem rastreamento de erro.
- `ferramentas/gerar_sfx.py` aceita `--help` e mostra o uso, em vez de criar uma pasta chamada `--help`.
- A skill kit-editing-coach lista os quatro pontos de partida que anuncia.
- O README em inglês aponta para o guia de IA local em inglês.

## 2026-12-16

### Acrescentado / Added

- Pesquisa de fontes e mídia com licença (`tools/kit_sources.py`, `tools/kit_media.py`), com cache para uso sem internet e guia em `docs/sources.md`.
- Comparação de retenção entre aberturas (`tools/retention.py`), com CSV fictício e guia em `docs/retention.md`.

## 2026-12-14

### Acrescentado / Added

- `tools/check_creative.py` localiza ferramentas opcionais, lista estilos e, com `--render`, gera e confere uma cena sintética.
- Testes de regressão sem internet rodados no CI.

## 2026-12-10

### Acrescentado / Added

- Corte de silêncios (`cortar_silencios.py`), perfil de estilo (`configurar_perfil.py`), legenda curta (`gerar_srt.py --palavras-por-legenda`) e guia de armadilhas.
- Abertura de O Soldado Desarmado como exemplo nos dois guias.
- Receitas bilíngues de edição, ferramentas de áudio e fluxo de legendas testado.
- Catálogo por tarefa, guia de hardware e instalação adaptada a NPU e assistentes de IA.
- Preparo de mídia portátil com alternativa testada na CPU.
- Nota de continuidade entre IAs em todos os sistemas.
- Instaladores para Windows, macOS e Linux, skills embarcadas e guias bilíngues para iniciantes.

### Corrigido / Fixed

- Ferramentas com mensagens de erro claras e documentação alinhada entre português e inglês.
- Importação das ferramentas como pacote e conferência de dependências no Windows.

## 2026-12-09

- Primeira versão pública do kit de edição audiovisual.
