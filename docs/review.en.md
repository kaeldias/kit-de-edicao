# Short video review

- Story: does the opening present a situation that makes sense? Are pauses and reactions clear?
- Pace and picture: do cuts follow the action, without confusing jumps? Are framing and color consistent?
- Captions: do they match the speech and remain readable on a phone, without covering faces or controls?
- Sound: understand each line at a comfortable volume; check noise, cuts, peaks, music and sync with the picture.
- Delivery: watch the full export on a phone and computer. Review personal information and rights.

A contact sheet helps find visual issues. It does not check motion, synchronization or speech intelligibility.

## Rubric (notas.json)

Score each item in `notas.json` from 0 to 10 and fix anything below 7, in at most 3 rounds. The 9 items are the same ones used by the `folha_revisao.py` tool:

- **Opening:** the opening presents a situation that makes sense.
- **Text readability:** captions match the speech and remain readable.
- **Face uncovered:** captions and elements do not cover faces or controls.
- **Pace:** cuts follow the action, without confusing jumps.
- **Picture:** framing and color are consistent.
- **Sound with picture:** each line is understood at a comfortable volume, in sync.
- **Faithful to what was said:** the content preserves the meaning of the speech.
- **AI look:** nothing betrays unreviewed artificial generation.
- **Privacy:** personal data and permissions checked.
