"""Offline comparison using installed Ollama models and a fixed synthetic example."""
import argparse
import json
import time
import urllib.request
import unicodedata

ORIGINAL = "Na quarta-feira, vamos ler João 3 com as sete igrejas."
FACTS = ("quarta-feira", "João 3", "sete igrejas", "ler")


def compare(model):
    prompt = ("Revise para fala natural em português brasileiro. Preserve dia, ação, "
              "referência e quantidade. Não acrescente informação. Responda somente "
              "com a frase. Se já estiver natural, repita o original.\n" + ORIGINAL)
    body = dict(model=model, prompt=prompt, stream=False, keep_alive=0,
                options=dict(seed=17, temperature=0, num_predict=96))
    start = time.monotonic()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
                                 json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=180) as r:
        result = json.load(r)
    answer = unicodedata.normalize("NFC", result["response"].strip())
    if not answer:
        raise ValueError("Resposta vazia")
    return dict(model=result["model"], seconds=round(time.monotonic()-start, 2),
                text=answer, exact=answer == ORIGINAL,
                missing_literals=[x for x in FACTS if x.casefold() not in answer.casefold()])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("models", nargs="*", default=["gemma3:1b", "qwen3:4b-instruct-2507-q4_K_M"])
    errors = 0
    print(ORIGINAL)
    for name in cli.parse_args().models:
        try:
            print(json.dumps(compare(name), ensure_ascii=False), flush=True)
        except (OSError, ValueError, KeyError) as error:
            errors += 1
            print(name, str(error))
    raise SystemExit(bool(errors))
