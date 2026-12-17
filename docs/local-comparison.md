# Local comparison / Comparação local

Run **python tools/comparar.py** from the kit root with Python 3.10+ and Ollama running locally. Check **ollama list** first. Pass two installed text model names to override the defaults. The test runs sequentially on loopback with a fixed synthetic sentence, seed 17 and temperature zero. Each model is released after use. Loading time is included. Compare the answer with the original. Literal checks can flag valid paraphrases and miss additions. One sentence cannot rank models.

Na raiz do kit, execute **python tools/comparar.py** com Python 3.10+ e Ollama local. Consulte **ollama list** e passe dois nomes de modelos instalados para trocar os padrões. O teste usa uma frase fixa, semente 17 e temperatura zero. Libera cada modelo após a resposta e inclui o carregamento no tempo. Confira data, ação, referência, quantidade e acréscimos. A ausência literal pode ser uma paráfrase correta. Uma frase não basta para eleger um vencedor.

## Optional TokenEconomizer / Uso opcional

Follow the [Microsoft installation guide](https://github.com/microsoft/TokenEconomizer/blob/52adbe20c64e518efb108bccaffcc0da271130cf/plugin/README.md) for your host. Review hooks and local transcript access first. Configure only the current project from its root with the plugin CLI.

Antes de habilitar, revise os hooks e o acesso aos registros locais. Siga o guia acima e configure o projeto a partir da raiz. No Windows, use o lançador **plugin/scripts/te.cmd** do repositório da Microsoft.

    te config set microskills=envfacts toolprune=off loopguard=off repomap=off history_import=off
    te config show

This limits learning to environment facts without model calls for distillation. Keep tool selection and code maps under your existing workflow. Measure comparable tasks before claiming savings. To restore inherited values after a fresh setup, use the command below. Restore earlier overrides if applicable.

O aprendizado fica restrito a fatos do ambiente, sem chamar um modelo para extraí-los. Mantenha a seleção de ferramentas e os mapas de código no fluxo habitual. Meça tarefas comparáveis antes de estimar economia. Para voltar aos valores herdados em uma instalação nova, use o comando abaixo. Se já havia configuração, restaure os valores anteriores.

    te config unset microskills toolprune loopguard repomap history_import
