# Modelos Manim / Manim templates

Seis cenas originais editáveis para Manim Community 0.19: `Cronologia`, `RotaMissionaria`, `Genealogia`, `Santuario`, `ExplicacaoTeologica` e `GraficoAcademico`.

A cronologia é temática e não fixa datas. A rota de Atos 13 é esquemática; a genealogia mostra um recorte de Rute 4:18–22; o santuário é uma simplificação de Êxodo 25–27. O gráfico contém apenas valores fictícios. Revise texto, referências, interpretação e dados antes de publicar. Ajuste duração e tipografia à narração e à tela final.

Execute na pasta deste arquivo, com Manim Community 0.19 instalado e FFmpeg disponível:

```powershell
python -m manim -ql --media_dir "$env:TEMP\manim-modelos17" cenas.py Cronologia
```

Troque o nome da classe para renderizar outra cena; use `-qh` para qualidade superior.

## English

Six editable Manim Community 0.19 scenes are provided in `cenas.py`; their class names are listed above. The timeline is thematic and contains no dates; the Acts 13 route and sanctuary are schematic. The genealogy is an excerpt and the chart uses fictional data. Review references, interpretation, typography and data before publication. Run the command above, substituting the desired class name; use `-qh` for higher quality.
