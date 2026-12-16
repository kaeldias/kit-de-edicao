# Fontes e mídia / Sources and media

~~~sh
python -X utf8 tools/kit_sources.py livro "Dom Casmurro"
python -X utf8 tools/kit_sources.py artigo "urban history"
python -X utf8 tools/kit_sources.py doi 10.1038/nature12373
python -X utf8 tools/kit_sources.py lugar Manaus
python -X utf8 tools/kit_sources.py audio rain
python -X utf8 tools/kit_sources.py imagem Manaus
python -X utf8 tools/kit_sources.py video rain
python -X utf8 tools/kit_sources.py video rain --offline
~~~

| Tipo / type | Ordem das fontes / providers in order |
|---|---|
| livro / book | Open Library → Crossref |
| artigo / paper | Crossref → OpenAlex |
| doi | Crossref → DOI.org |
| lugar / place | GeoNames via Open-Meteo → Portuguese Wikipedia |
| audio, imagem / sound, image | Openverse → Wikimedia Commons |
| video | Wikimedia Commons → Pexels → Pixabay |

## Português

A consulta envia o termo público ao provedor escolhido e, se necessário, aos seguintes. Use palavras-chave curtas. Guarde documentos, nomes privados e credenciais fora dos termos. O comando só busca metadados. Confira fonte, tentativas, cache e resultados no JSON. O código de saída 2 indica argumento inválido ou ausência de resultado.

Confira a edição e a página antes de citar. Coordenadas modernas exigem conferência histórica. Para mídia, abra a página original, confira os termos e registre título, autoria, URL, licença, versão e alterações. Openverse e Commons filtram CC0, domínio público, CC BY e CC BY-SA. Verifique se a licença exige compartilhar adaptações nos mesmos termos.

## English

The command sends public keywords to each provider it needs. Keep private text and credentials out of queries. It returns metadata only. JSON fields include fonte (provider), tentativas (failed attempts), cache and resultados (results). Exit code 2 means invalid input or no results.

Check the edition and page before citing. Verify modern coordinates against historical sources. Review each media item on its original page. Record title, creator, URL, license version and edits. Openverse and Commons filter for public domain, CC0, CC BY and CC BY-SA. Check attribution and share-alike requirements.

## Limites locais / Local limits

- Python 3.10+, SQLite. Cache de 24 h / 24-hour cache. --offline usa apenas o cache / cached results only.
- LOCALAPPDATA ou / or ~/.cache → creative-kits/apis-v1/consultas.db. Registros vencidos podem permanecer / expired records may remain on disk.
- 20 consultas por fonte ao dia, intervalo de 2 s / 20 requests per provider per local day, 2 s apart. Cotas externas podem variar / provider quotas vary.
- Vídeo opcional / optional video providers. Use PEXELS_API_KEY and PIXABAY_API_KEY via local environment variables only. [Pexels](https://www.pexels.com/license/) · [Pixabay](https://pixabay.com/service/license-summary/).
