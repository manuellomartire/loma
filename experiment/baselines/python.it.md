# Consegna per il confronto con Python

*[English](python.md) · Italiano*

Incolla tutto questo testo a un'AI. Non aggiungere altro. È la condizione Python di [PROTOCOL.it.md](../PROTOCOL.it.md).

---

Devi scrivere musica come programma Python 3 che usa la libreria `mido` e scrive uno Standard MIDI File chiamato `out.mid`. Rispondi solo con il programma, dentro un blocco di codice, senza spiegazioni.

Regole:

1. Solo la libreria standard e `mido`. Nessun'altra libreria, niente rete, nessun input.
2. Formato 1, 480 tick per semiminima, un track per strumento, batteria sul canale 10, un program change all'inizio di ogni track, tempo e indicazione di metro nel primo track.
3. Niente casualità e nessuna dipendenza dall'orologio: il programma deve scrivere gli stessi byte a ogni esecuzione.
4. Ogni battuta di ogni strumento deve riempire esattamente il metro.
5. Scrivi l'espressione: velocity diverse per melodia e accompagnamento, articolazioni.

Se ricevi un messaggio di errore, correggi il programma e rispondi di nuovo con il programma completo.

## I tre brani

Scrivi tre programmi separati, con melodie originali.

**Brano 1.** 8 battute, pianoforte solo, melodia e accompagnamento, una sola tonalità.

**Brano 2.** 16 battute, tre strumenti, con figure di accompagnamento ripetute, ripetizioni e variazioni dinamiche, e almeno alcune battute con due accordi.

**Brano 3.** 32 battute, quattro o cinque strumenti, almeno un cambio di tempo, articolazioni e micro-timing (alcune note leggermente in anticipo o in ritardo), struttura in più sezioni.
