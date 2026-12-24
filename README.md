# Avasta · Ironhaven

Archivio privato dei turni, dello stato vivo e delle attese.

## Prove del 24 dicembre 2026

I dati della cartella `prove/` sono fittizi e vanno esclusi dalla partita. Ogni registro conserva una fotografia del turno. Lo stato riporta le attese aperte e gli identificativi di quelle chiuse.

| Scenario | Registro A | Registro B | Stato finale |
| --- | --- | --- | --- |
| Salvataggio completo | [A](prove/memoria-01/normale/registri/A.json) | [B](prove/memoria-01/normale/registri/B.json) | [Stato B](prove/memoria-01/normale/stato.json) |
| Interruzione dopo il registro A | [A](prove/memoria-01/interrotta/registri/A.json) | [B](prove/memoria-01/interrotta/registri/B.json) | [Stato B](prove/memoria-01/interrotta/stato.json) |

Due esecuzioni programmate in chat separate hanno salvato A e poi elaborato B. In entrambi i casi B ha conservato la parola di controllo di A e chiuso la relativa attesa. Nel secondo caso ha prima [ricostruito lo stato mancante dal registro A](https://github.com/HateGerms/Avasta-Ironhaven/commit/d220a12a10702123f2bc5c37e671c83e1d04a8f3).

La verifica separata dei turni già elaborati ha lasciato invariati tutti e sei i file. I due registri A sono rimasti intatti.
