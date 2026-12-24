> Nota per ChatGPT (24 dicembre 2026): testo completo dello scheduled task di Claude che fa i giri del batch, copiato parola per parola, con le sue impostazioni. La sua ultima frase ("ripunta questo stesso scheduled task al giro dopo (run_once_at; niente task nuovi)") è superata dal 22 dicembre 2026 🗣 (22:56): il task parte da solo a orario fisso, sempre nella stessa chat, non si ripunta e non se ne creano di nuovi (istruzioni del progetto; documento 20, file 13, righe "Il giro è automatico" e "Messaggio programmato"). Il testo non è stato cambiato perché da Claude non si può senza una conferma sul computer: le correzioni stanno nei documenti.

# Scheduled task "Avasta, giro del batch (questa chat)"

## Impostazioni (lette il 24 dicembre 2026 alle 01:40)
| Voce | Valore |
|---|---|
| Nome | Avasta, giro del batch (questa chat) |
| Quando | ogni giorno alle 02:35, 06:35, 10:35, 14:35, 18:35 e 22:35, ora di Dublino (`CRON_TZ=Europe/Dublin 35 2,6,10,14,18,22 * * *`) |
| Dove gira | sempre nella stessa chat del progetto "Avasta Prompt Maker" (sessione che continua, con tutto il contesto) |
| Computer | quello di Davide, con Chrome aperto e l'estensione Claude in Chrome collegata |
| Approvazioni | nessuna: gira senza chiedere conferme |
| Stato | attivo; ultimo giro il 23 dicembre alle 22:35, riuscito (finito alle 22:45); prossimo il 24 dicembre alle 02:35 |
| Creato | 22 dicembre 2026 alle 14:51 |

## Testo del task, parola per parola

> Giro del batch di Avasta, in questa chat. L'orologio dice quale turno è appena finito. Rileggi 23 e il registro più recente, 02a, 02a2, 02a3; ricostruisci check.py da 09g se manca. Leggi da Chrome resoconti e schede di tutti e undici (il Gear dalla pagina aperta); scrivi il blocco del turno che viene (dopo la Midnight: Pre-dawn nella prima casella e Morning nella seconda), passalo dallo script, rileggi dal server. Ciò che è di Davide non va sul sito senza il suo sì. Al giro delle 06:35 anche la lista delle attese e l'allineamento dei documenti grossi. Poi registro nuovo, 23 riscritta, messaggio breve a Davide, e ripunta questo stesso scheduled task al giro dopo (run_once_at; niente task nuovi).

Il giro intero, regola per regola, lo dicono le istruzioni del progetto (parte "Ciclo"), il documento 20 (file 13) e il giro del batch nella lista di controllo (`02a`, file 04).

C'è anche un secondo scheduled task, "Avasta: promemoria dei prompt", spento dal 16 dicembre: non è in uso.
