# Scrivere un proprio compilatore LOMA

*[English](IMPLEMENTING.md) · Italiano*

I due compilatori di questo repository hanno lo stesso autore. Un errore di lettura della specifica può stare in entrambi, e nessun test qui dentro può trovarlo. Un compilatore scritto da un'altra persona, partendo dalla sola specifica, è l'unica verifica che il progetto non può darsi da solo. Questa pagina è per chi vuole provarci.

## La regola che gli dà valore

**Lavora da [SPEC.it.md](SPEC.it.md) e da [spec/grammar.ebnf](spec/grammar.ebnf). Non leggere `loma/` né `js/loma.js`.** Se guardi il codice per sciogliere un dubbio, il tuo compilatore eredita la sua lettura e smette di essere una verifica indipendente. Quando la specifica non risponde a una domanda, quello è un risultato: segnalalo (vedi sotto) invece di tirare a indovinare o di guardare.

Va bene qualsiasi linguaggio. L'algoritmo usa solo interi: la virgola mobile non serve in nessun punto.

## I tre comandi

Il programma di conformità guida un compilatore dalla riga di comando:

```
CMD compile FILE -o OUT        stato 0, scrive il file MIDI
CMD expand FILE --json         stato 0, JSON canonico degli eventi sullo standard output (SPEC §15)
CMD check FILE --json          stato 1 se ci sono errori, array JSON di {"code", "line"} sullo standard output
```

## Un percorso a tappe

1. **I vettori derivati a mano.** `conformance/hand/` contiene tre piccoli file con i byte attesi scritti e spiegati uno per uno, ricavati dalla specifica e non prodotti da un compilatore. Comincia da `minimal`.
2. **Linguaggio 0.1.** I casi `conformance/valid/0*.loma`. Confronta prima il tuo `expand --json` con il file `.events.json`: si legge e ti dice quale evento è sbagliato. I byte vengono dopo.
3. **Le versioni successive**, in ordine: `2xx` (0.2), `3xx` (0.3), `4xx` (1.0), `5xx` (1.1), `6xx` (1.2).
4. **Gli errori.** `conformance/errors/`. La specifica richiede solo il primo errore di un file (MUST); l'elenco completo è raccomandato (SHOULD):

   ```
   python3 conformance/run.py --cmd "./my-compiler" --first-error-only
   python3 conformance/run.py --cmd "./my-compiler"
   ```

Un compilatore che implementa solo fino a una certa versione si può misurare lo stesso: i casi delle versioni successive falliscono, gli altri contano.

## Quando i tuoi byte sono diversi

Le possibilità sono tre, e solo una è un tuo bug:

- il tuo compilatore non segue la specifica: correggilo;
- la specifica si può leggere in due modi, e tu hai scelto l'altro: **è un difetto della specifica**;
- la specifica è chiara, e il compilatore di riferimento non la segue: **è un difetto del compilatore di riferimento e della suite**.

Per la seconda e la terza apri una issue con il modello "Specification ambiguity": la sezione della specifica, il sorgente più piccolo che lo mostra, che cosa produci tu, che cosa si aspetta la suite, e come leggi il testo. Non adattarti in silenzio alla suite: il disaccordo è il risultato.

## Farlo sapere al progetto

Apri una issue con il nome del tuo compilatore, il suo linguaggio, le versioni di LOMA che copre e l'output di `conformance/run.py`. Un'implementazione indipendente che supera la suite sarà elencata nel README; così le ambiguità che ha trovato.
