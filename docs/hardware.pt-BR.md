# O que instalar neste computador

Execute o instalador descrito no [guia inicial](../README.pt-BR.md). Ele prepara Python e FFmpeg, cria um ambiente próprio e testa os recursos que consegue usar. Você pode começar com um vídeo curto na CPU.

| O que o kit encontra | O que acontece na instalação | Como usar |
|---|---|---|
| CPU com FFmpeg/libx264 | Prepara o caminho básico de edição | Para forçar esse caminho, use `ferramentas/preparar_midia.py entrada.mp4 saida.mp4 --cpu` com o Python do kit. |
| Codificador Intel QSV, NVIDIA NVENC, AMD AMF ou Apple VideoToolbox | O FFmpeg tenta codificar quadros e seleciona o primeiro que funciona | O preparo de mídia usa a seleção. Se o arquivo real falhar com a GPU, tenta novamente na CPU. |
| NPU Intel identificada | Instala o OpenVINO no ambiente do kit quando necessário. Compila um pequeno modelo na NPU, executa e confere o resultado numérico | Procure a mensagem `Verified inference on Intel NPU`. Para medir um modelo OpenVINO compatível, use o `benchmark_app` do ambiente com `-m modelo.xml -d NPU`. |
| Outra NPU identificada ou Mac com Apple Silicon | Mostra o dispositivo ou a arquitetura. A disponibilidade para inferência depende do sistema, do modelo e do runtime | Para um modelo compatível, consulte [AMD Ryzen AI](https://ryzenai.docs.amd.com/), [Qualcomm QNN](https://onnxruntime.ai/docs/execution-providers/QNN-ExecutionProvider.html) ou [Apple Core ML](https://developer.apple.com/documentation/coreml). Esses caminhos precisam de validação no dispositivo. |

**Drivers.** No Windows, acrescente `-Drivers` ao instalador para abrir o Windows Update. Em Opções avançadas → Atualizações opcionais, escolha o driver oferecido para seu dispositivo. No macOS, use `--drivers` para abrir a Atualização de Software. No Linux, a opção mostra a orientação da distribuição. Reinicie se o sistema pedir e execute o instalador outra vez para repetir os testes. [Microsoft](https://support.microsoft.com/en-gb/windows/hardware/drivers/automatically-get-recommended-and-updated-hardware-drivers) · [Apple](https://support.apple.com/108382) · [Ubuntu](https://documentation.ubuntu.com/server/how-to/graphics/install-nvidia-drivers/) · [Drivers para a NPU Intel](https://docs.openvino.ai/2026/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.html)

**Diagnóstico.** Com o Python do kit, execute `ferramentas/hardware.py` para verificar o codificador ou `tools/npu.py` para verificar a NPU. O inventário depende dos dispositivos que o sistema expõe. Se o download ou o teste de inferência falhar, a edição básica continua disponível. O teste confirma uma operação pequena. Cada modelo de transcrição, imagem ou vídeo precisa de seu próprio teste antes de escolhê-lo para uma produção.

## Ferramentas para a tarefa escolhida

Com o Python do kit, execute `tools/add_tool.py timeline` para ver o comando que instala o Kdenlive. Acrescente `--install` para executá-lo. Escolha `audio` para Audacity, `3d` para Blender, `transcribe` para faster-whisper ou `whisper-openvino` para transcrição de um modelo Whisper compatível com OpenVINO. Os aplicativos gráficos usam winget, Homebrew ou o repositório da distribuição (apt/dnf). As bibliotecas de transcrição ficam no ambiente Python do kit. No primeiro uso, confira o tamanho e a licença do modelo que você escolher.
