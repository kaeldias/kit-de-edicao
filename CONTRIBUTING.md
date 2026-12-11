# Como contribuir / Contributing

[Português](#português) · [English](#english)

## Português

Obrigado por ajudar a melhorar o kit. Ao participar, siga o [código de conduta](CODE_OF_CONDUCT.md). Relatos de problemas, correções de texto e ferramentas novas são bem-vindos.

### Relatar um problema

[Abra uma issue](https://github.com/kaeldias/kit-de-edicao/issues/new/choose) e informe o sistema operacional, o comando que você rodou e a mensagem de erro completa. Se o problema acontece com um vídeo, descreva o arquivo (duração, resolução, celular ou câmera) em vez de anexar gravações pessoais.

### Enviar uma mudança

1. Crie uma branch a partir de `main`.
2. Faça a mudança e rode as verificações abaixo.
3. Abra um pull request explicando o que muda para quem usa o kit e como você conferiu.

### Verificações no seu computador

Rode o instalador com o teste e depois as verificações, a partir da pasta do kit:

```bash
bash instalar.sh --test                       # macOS ou Linux
.venv/bin/python tools/check_links.py         # links dos arquivos Markdown
.venv/bin/python -m unittest discover -s tests   # testes rápidos das ferramentas
.venv/bin/python tools/diagnostico.py         # confere se o kit está pronto
```

No Windows, use `powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste` e `.venv\Scripts\python.exe tools\check_links.py`. Ao mexer em uma ferramenta, rode-a com `--help` e com um vídeo sintético, como no [README](README.pt-BR.md#experimente-sem-arquivos-pessoais). Os mesmos testes rodam no GitHub em Windows, macOS e Linux a cada envio.

### Combinados do projeto

- Use apenas mídia sintética ou material que você tem direito de publicar. Não envie gravações pessoais, dados de família, senhas ou tokens.
- Nomes de scripts, opções e mensagens das ferramentas ficam em português.
- As ferramentas nunca sobrescrevem a entrada nem uma saída existente. Mantenha esse comportamento.
- Ao criar ou mudar uma função que não depende do FFmpeg, acrescente um teste em `tests/`.
- Cada guia existe em português e em inglês. Ao mudar um, atualize o outro e o [índice da documentação](docs/README.md).
- Registre mudanças visíveis para quem usa o kit em [CHANGELOG.md](CHANGELOG.md).
- Ao enviar uma contribuição, você concorda em licenciá-la nos mesmos termos do kit: MIT para código e CC BY 4.0 para textos. Veja [LICENSE.md](LICENSE.md).

## English

Thank you for helping improve the kit. By taking part, you agree to follow the [code of conduct](CODE_OF_CONDUCT.md). Bug reports, text fixes and new tools are welcome.

### Report a problem

[Open an issue](https://github.com/kaeldias/kit-de-edicao/issues/new/choose) with your operating system, the command you ran and the full error message. If the problem happens with a video, describe the file (duration, resolution, phone or camera) instead of attaching personal footage.

### Send a change

1. Create a branch from `main`.
2. Make the change and run the checks below.
3. Open a pull request explaining what changes for people using the kit and how you checked it.

### Checks on your computer

Run the installer with its test, then the checks, from the kit folder:

```bash
bash instalar.sh --test                       # macOS or Linux
.venv/bin/python tools/check_links.py         # links in Markdown files
.venv/bin/python -m unittest discover -s tests   # quick tool tests
.venv/bin/python tools/diagnostico.py         # checks the kit is ready
```

On Windows, use `powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste` and `.venv\Scripts\python.exe tools\check_links.py`. When you change a tool, run it with `--help` and with a synthetic clip, as in the [README](README.md#try-without-personal-files). The same checks run on GitHub on Windows, macOS and Linux for every push.

### Project conventions

- Use only synthetic media or material you have the right to publish. Do not commit personal recordings, family data, passwords or tokens.
- Tool script names, options and messages stay in Portuguese.
- Tools never overwrite their input or an existing output. Keep that behavior.
- When you add or change a function that does not depend on FFmpeg, add a test in `tests/`.
- Every guide exists in Portuguese and English. When you change one, update the other and the [documentation index](docs/README.md).
- Record user-visible changes in [CHANGELOG.md](CHANGELOG.md).
- By contributing, you agree to license your work under the kit's terms: MIT for code and CC BY 4.0 for texts. See [LICENSE.md](LICENSE.md).
