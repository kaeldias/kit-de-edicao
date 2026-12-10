# Novidades / Changelog

Este arquivo registra as mudanças que afetam quem usa o kit. O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). Ainda não há versões numeradas; as entradas abaixo são agrupadas por data.

This file lists the changes that affect people using the kit. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). There are no numbered releases yet; entries are grouped by date.

## [Não publicado / Unreleased]

### Acrescentado / Added

- README com selos, sumário, início em três passos, tabela de ferramentas, opções do instalador e problemas comuns, em português e inglês.
- Índice da documentação em `docs/README.md`.
- `CONTRIBUTING.md`, modelos de issue e de pull request.
- Verificação automática de links nos arquivos Markdown (`tools/check_links.py`) e teste de `--help` de cada ferramenta.

### Corrigido / Fixed

- `ferramentas/gerar_sfx.py` aceita `--help` e mostra o uso, em vez de criar uma pasta chamada `--help`.
- A skill kit-editing-coach lista os quatro pontos de partida que anuncia.
- O README em inglês aponta para o guia de IA local em inglês.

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
