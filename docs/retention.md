# Retenção / Retention

Copie [o CSV fictício](../tools/retention.csv) para o projeto. Preserve o cabeçalho e o separador ponto e vírgula. Troque as duas linhas por dados agregados reais. Use um identificador por publicação, variante A, B ou C, janela em horas, ponto e duração em segundos. Use percentual entre 0 e 100. Omita dados ausentes. Visualizações e observação são opcionais.

~~~sh
python -X utf8 tools/retention.py "my-project/retention.csv"
~~~

O exemplo compara 64% e 72% aos três segundos, após 24 horas. A amplitude de oito pontos percentuais descreve as publicações. Diferenças de público, distribuição e duração também podem explicar o resultado. Registre o que quer testar na próxima abertura.

Copy the sample CSV into the project. Replace both fictional rows with aggregate data. Keep the header and semicolon delimiter. Use one ID per post, variant A/B/C, hours since publication, seconds for checkpoint and duration, and a percentage from 0 to 100. Skip missing measurements. Views and notes are optional.

Compare only matching series, platform, format, time window, checkpoint and metric definition. The sample shows an eight percentage point spread at three seconds. Audience, distribution and duration may also affect retention. No causal inference is made.
