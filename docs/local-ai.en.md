# Local video and AI workflow

1. Plan a short action for each shot: subject, goal, reaction, framing, camera movement and continuity. Prepare references and use the structured prompts in `ferramentas/prompt_cinema_json.py`.
2. To generate images or video locally, try [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and compatible models such as [Wan 2.2](https://github.com/Wan-Video/Wan2.2). They are optional, independent, and have their own setup and license requirements. This repository does not install or integrate models automatically.
3. Check model, GPU and driver compatibility before downloading. Diffusion video can need a lot of memory and time, especially on shared-memory machines; Intel Arc and NPU acceleration are not guaranteed. Quantization does not guarantee compatibility or speed. Begin with a short test and check the specific documentation.
4. Assemble, review the action and visual coherence, treat audio and check captions. AI interpolation and upscaling can create artifacts: compare with the source and review manually.
5. Export, watch and listen to the final file. Use only material you have the right to use.

The examples here are creative guidance, not a promise of results or a hardware benchmark.
