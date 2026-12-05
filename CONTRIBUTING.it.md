# Contribuire a LOMA

*[English](CONTRIBUTING.md) · Italiano*

LOMA promette una cosa: lo stesso sorgente dà gli stessi byte. Ogni regola qui serve a mantenere verificabile quella promessa.

## Prima di cominciare

- Un bug, un dubbio sulla specifica o una proposta: apri prima una issue. Per un punto in cui `SPEC.it.md` si può leggere in due modi usa il modello "Specification ambiguity": sono le segnalazioni più utili che il progetto possa ricevere.
- Stai scrivendo un tuo compilatore: leggi [IMPLEMENTING.it.md](IMPLEMENTING.it.md).

## Le verifiche

```
python3 -m unittest discover -s tests
python3 conformance/run.py --cmd "python3 -m loma"
python3 conformance/run.py --cmd "node js/loma.js"
python3 tools/fuzz_compare.py --count 5000
python3 tools/fuzz_midi.py --count 5000
```

Devono passare tutte. Python 3.9 o successivo e Node.js 18 o successivo; nessun'altra dipendenza.

## Regole per una modifica

1. **Le due implementazioni insieme.** Un cambiamento di comportamento entra in `loma/` e in `js/loma.js` nella stessa pull request, con gli stessi codici di errore, righe e messaggi.
2. **Prima la specifica.** Se il comportamento cambia, `SPEC.md` e `SPEC.it.md` cambiano nella stessa pull request. Il codice che fa qualcosa che la specifica non dice è un bug, anche quando sembra ragionevole.
3. **I file attesi non si rigenerano per far passare un test.** `tools/make_conformance.py` riscrive i byte attesi partendo dal compilatore di riferimento: lanciarlo è un cambiamento della specifica. Una pull request che cambia un `.mid` o un `.sha256` esistente deve dire perché nella descrizione.
4. **I vecchi file conservano i loro byte.** Un costrutto nuovo richiede una nuova versione del linguaggio nell'intestazione (`loma 1.3`); sotto un'intestazione più vecchia è l'errore `E020`.
5. **Niente casualità, niente virgola mobile, niente dipendenza dalla piattaforma** in ciò che arriva agli eventi o ai byte.
6. **Documenti in due lingue.** `X.md` è in inglese, `X.it.md` in italiano, con la stessa struttura.

## Commit e pull request

- Un argomento per commit, e un messaggio che dica che cosa cambia e perché: "decompiler: keep lyrics of a drums track without notes", non "fix" o "update".
- Un argomento per pull request. Una pull request che cambia insieme il linguaggio, il playground e la documentazione non si può rivedere.
- I test girano a ogni push e a ogni pull request (Linux, Windows, macOS; Python da 3.9 a 3.13; Node.js 18 e 22). Una pull request si unisce quando sono verdi.

## Versioni

- **Linguaggio** (`loma X.Y` nell'intestazione): cresce solo per aggiunte. Un file valido in una versione dà gli stessi byte in tutte le successive.
- **Compilatore** (`loma --version`): `MAJOR.MINOR.PATCH`. Una nuova versione del linguaggio alza MINOR; le correzioni e gli strumenti che non cambiano i byte di nessun file valido alzano PATCH.
- Una release è un tag `vX.Y.Z` su un commit con i test verdi, con la sua sezione in `CHANGELOG.it.md`.
