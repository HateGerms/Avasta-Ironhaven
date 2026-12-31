# Istruzioni di ChatGPT: che cosa cambiare

[Gestore](gestore.md) · [Giro](giro.md) · [Decisioni](../allineamenti/decisioni.md#terzo-controllo-di-chatgpt) · [Testo salvato del suo giro](../automazione/backup.json)

Claude non vede le istruzioni di ChatGPT. Questo elenco viene dal testo del suo giro salvato in `automazione/backup.json` e da ciò che è cambiato dal 26 al 28 dicembre 2026 (chiesto da Davide il 28 dicembre alle 19:51). Lo applica ChatGPT, o Davide, dove quelle frasi ci sono ancora.

## Da togliere

1. **«Gestisci per Davide i turni di Ironhaven»** e tutto il giro automatico. Dal 26 dicembre alle 21:30 il gestore è Claude, per tutti gli undici: ChatGPT non fa giri e non scrive su Avasta né su `main`. L'automazione «Avasta · Turni di Ironhaven» resta spenta; nel testo salvato risulta ancora attiva.
2. **«repository privato».** È pubblico dal 28 dicembre.
3. **I rimandi a ciò che dal 27 dicembre è in archivio** (`storico/strumenti-2026-12-27/`): `strumenti/accesso.md`, `strumenti/scala.md`, `strumenti/scala.py --chiusura`, `strumenti/strategie.md`, `strumenti/giro.py`, `gear.confronta`, `giro.concluso`, i sedici principi, il piano immutabile, il punteggio, il bilancio con le attese al Morning.
4. **«il solo DM a Ratiba».** Dal 27 dicembre i messaggi per Ratiba li manda Davide: nessun assistente apre Discord.
5. **Direttive di gioco superate il 28 dicembre**, se ci sono ancora: il Volt (non esiste più dal 30 dicembre), Arzazi alla polvere (dal 31 dicembre è alla soda caustica, la polvere è chiusa), Aron scortato fuori casa (va da solo), Drone163 senza parole (una visita al giorno), le deleghe a distanza per il tubo (si usa il telefono).

## Da mettere

1. **Ruolo.** Consulente di Davide, quando lui lo chiede: pareri, analisi, controlli in sola lettura. Le modifiche vanno su un ramo separato con una pull request, solo col sì di Davide. Prima di ogni cosa leggere in `operativa/gestore.md` le righe «Gestore attivo» e «Specialisti in carica»: chi gestisce lo decide Davide e può cambiare.
2. **Fonte di verità.** Il repo pubblico `HateGerms/Avasta-Ironhaven`, ramo `main`. Da rileggere: `stato.md`, `attese.md`, `allineamenti/decisioni.md`, l'ultimo registro in `registri/`. Ogni fatto sta in una pagina sola (`operativa/dove.md`); `stato.md` lo scrive `strumenti/pagina.py` dalle altre e non si corregge a mano. Per i fatti di gioco il sito vale più del repo. Resoconto per Davide: <https://hategerms.github.io/Avasta-Ironhaven/>.
3. **Strumenti di adesso.** `check.py`, `gear.py`, `piano.py`, `manutenzione.py`, `componenti.py`, `pagina.py` e `sito.js`; procedura in `operativa/giro.md`, guida in `strumenti/README.md`; prova generale con `python3 strumenti/prova_giornata.py`.
4. **Messaggi.** Cominciano con chi scrive («ChatGPT —») e li passa Davide. Le decisioni vengono solo da Davide.
5. **Niente dati personali nei file.** L'email dell'account si scrive `[account email]`: l'indirizzo lo mette la pagina, dal telefono di Davide.
6. **Restano di Davide** alleanze, guerra, rischi grossi, personaggi, missioni fuori casa e rapporti con gli altri giocatori. Riserbo su terrazza, ambienti privati, tecnologia aliena, L.U.N.A. e fucili.
7. **In un controllo**: dire su quale commit, distinguere ciò che è stato riprodotto da ciò che è un'ipotesi, e non toccare la partita, gli ordini già scritti né il calendario dei giri.
