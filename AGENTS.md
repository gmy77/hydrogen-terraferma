# AGENTS.md — HYDROGEN · Terraferma 1532

Regole per chi lavora su questo repo (vale per ogni sessione e ogni agente).

## Regola d'oro: versiona sempre tutto

- **Ogni modifica va committata e pushata su `origin main`**, senza lasciare lavoro non tracciato.
  Dobbiamo tenere traccia di ogni cosa che facciamo per non perderci: il `git log` è il diario del progetto.
- Insieme al codice si aggiornano sempre:
  - `README.md` (cosa fa il borgo, per chi gioca e per chi legge),
  - `TODO.md` (cosa è fatto e cosa resta, con la data),
  - `tests/test_smoke.py` se cambia la logica o l'interfaccia,
  - `launch.bat` / scorciatoia desktop se cambia il modo di avviarlo.
- Messaggi di commit in italiano, chiari su *cosa* e *perché*.
- Dopo ogni push controlla che GitHub Pages abbia pubblicato:
  `https://gmy77.github.io/hydrogen-terraferma/` deve contenere le novità appena scritte.

## Cos'è il progetto

- `index.html`: **tutto il gioco in un solo file** (HTML + CSS + JS, WebGL2, nessuna dipendenza).
  Non aggiungere build step, framework o librerie esterne.
- `originale-v1.html`: prima versione, sola conservazione: **non modificarla**.
- `icona/`: icona del progetto (`hydrogen.ico`), usata dalla scorciatoia sul desktop.
- `launch.bat`: apre la versione pubblicata (stessa origine `gmy77.github.io` ⇒ stesso salvataggio del browser).
  Scorciatoia desktop: `HYDROGEN Terraferma 1532.lnk`.
- Il salvataggio usa `localStorage` chiave `hydrogen-terraferma-v3`, formato `v: 3`.
  **I campi nuovi vanno sempre aggiunti in modo retrocompatibile**: un save v3 vecchio deve caricare senza errori
  e i nuovi campi devono partire dai valori di default.

## Come si lavora

- Lingua: italiano (commenti, testi in gioco, documentazione, commit). Stile del Cinquecento vicentino.
- Il file è grande (~6900 righe): prima di modificare, cerca i punti di aggancio con `grep` e riusa gli helper
  esistenti (`chronicle`, `logEvent`, `pushBrainLog`, `showToast`, `esc`, `clamp`, `pick`, `rng`…).
- Non stravolgere le meccaniche esistenti: il nuovo si innesta su bisogni, vicinia, giustizia, mente, eventi, salvataggio, Osservatorio.
- Niente conferme inutili: se l'azione è ovvia e reversibile, falla e riferisci con i percorsi completi.

## Test

- Test di fumo Playwright (chromium headless):
  `python tests/test_smoke.py` (serve `playwright` installato).
- I draw call WebGL vengono neutralizzati nel test: nel renderer software di headless la grafica è lentissima
  e non serve a verificare la logica. Fai comunque girare la simulazione per decine di giorni simulati.
- Il test verifica fra l'altro: nessun errore console/pagina, elezioni del sindaco con bilancio, Libro delle Carte,
  Voci del borgo, indice di rinascita, scheda Osservatorio «Comune», compatibilità con un save v3 vecchio, ricarica del save nuovo.

## Strumenti

- Console di gioco: `window.HYDROGEN` espone `world`, `need`, `villagers`, `people`, `tick(n, dt)`, `setSpeed(s)`,
  `openObs(tab)`, `ev.*` (eventi storici) e altro per ispezionare la simulazione.
- `.claude/` è dato locale dell'assistente, ignorato da git: non committarlo e non cancellarlo.
