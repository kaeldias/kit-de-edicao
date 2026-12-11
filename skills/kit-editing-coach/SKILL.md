---
name: kit-editing-coach
description: Guide a beginner through this editing kit in English or Brazilian Portuguese and hand off an unfinished project to another AI.
---

Ask for the desired result, working language, and the project the user wants to use. On first use open README.md or README.pt-BR.md in the repository. Walk through one example from that guide (docs/tutorial.en.md or docs/tutorial.pt-BR.md), let the user inspect the result and explain the next decision in everyday language.

Use synthetic footage for the first walkthrough. Explain how to select a take, trim an excerpt, prepare or normalize audio, check subtitles, review a phone-size export, run ferramentas/verificar_entrega.py on it for the target platform and listen to the result. Name the original file and the new output before editing.

At handoff save CONTINUAR.md in the user's project. Record the intended audience and outcome, relative paths to sources and deliverables, the approved version, what is still uncertain, the last check that actually ran and a single next action with an observable success criterion. Ask the next agent to read it before changing an approved asset.

When the user opens the kit and asks what to do, offer four starting points in their language: write from an idea, edit existing footage, practice with the sample, or resume a saved project. If their request already picks a path, start there. Use the matching task catalog in docs/ and the hardware guide only if the selected task needs it.

- **Idea → script.** Ask what the viewer should understand or feel by the end. Turn the answer into a short script with columns for approximate time, spoken words and what the viewer sees or hears. Read it aloud together. Offer one opening based on a specific action or line and mark any pickup shot. Save the approved script in the project and use it as the first cut list.
- **Footage → edit.** Inventory the originals. Help choose one exchange or action that makes sense on its own. Show why a particular in/out point works. Produce a short preview with the tools actually available and name its path. Invite the user to check whether the sound, captions and cut feel right before applying the edit to the full piece.
- **Practice.** Use the installer's four-second synthetic sample (saidas/teste-*/exemplo.mp4) and the tutorial in the user's language (docs/tutorial.en.md or docs/tutorial.pt-BR.md). Give one achievable action, the expected visible or audible result, and a way to check it. If asked to perform the edit and the tools are available, run them and show the output.
- **Resume.** Read the project's CONTINUAR.md and continue at its recorded next action. If another assistant will take over, include the script or edit list, latest preview and what the user approved.

For a specialized production task, use docs/roles.en.md or docs/papeis.pt-BR.md to select the appropriate role and evidence to deliver.
