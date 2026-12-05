# Protocollo di confronto: LOMA, ABC e Python

*[English](PROTOCOL.md) · Italiano*

[README.it.md](README.it.md) misura se un'AI sa scrivere LOMA. Questo protocollo misura l'affermazione che conta di più: se LOMA è per un'AI un modo **migliore** di produrre MIDI rispetto a ciò che esiste già. È fissato prima di raccogliere qualsiasi dato, così che i risultati non possano modellare le regole. **Non è ancora stata fatta nessuna prova con questo protocollo.**

## Le tre condizioni

| Condizione | Prompt | Il modello risponde con | Come diventa MIDI |
|---|---|---|---|
| LOMA | [prompt.it.md](prompt.it.md) | un file `.loma` | `python3 -m loma compile` |
| ABC | [baselines/abc.it.md](baselines/abc.it.md) | un file `.abc` | `abc2midi FILE -o OUT` |
| Python | [baselines/python.it.md](baselines/python.it.md) | un programma Python | `python3 FILE` scrive `out.mid`, con la libreria `mido` |

I tre prompt danno le stesse tre consegne. Cambiano solo le parole che nominano un costrutto di LOMA: "pattern" diventa "figure di accompagnamento ripetute" e "micro-timing (`o=`)" diventa "micro-timing (alcune note leggermente in anticipo o in ritardo)". Il prompt di LOMA deve insegnare il linguaggio, perché nessun modello lo conosce; gli altri due si appoggiano a ciò che il modello sa già. Questa differenza fa parte di ciò che si misura, ed è il motivo per cui la dimensione del prompt è contata fra i costi.

## Regole di una prova

1. Una conversazione nuova per ogni brano e ogni condizione, con il solo prompt. Nessun prompt di sistema, impostazioni predefinite; annota modello, data e lingua del prompt.
2. Salva ogni risposta così com'è: `submissions/MODELLO/CONDIZIONE/BRANO/attemptN.EXT`.
3. Convalida con lo strumento della condizione. Un file è **valido** quando lo strumento termina con stato 0 e scrive un file MIDI con almeno una nota. Per ABC, un avviso di `abc2midi` sulla lunghezza di una battuta conta come errore: LOMA rifiuta lo stesso sbaglio.
4. Se non è valido, incolla al modello **solo** l'output dello strumento e salva la risposta successiva. Al massimo cinque tentativi. Niente si corregge a mano.
5. Almeno cinque prove per ogni modello, brano e condizione: una prova sola non dice nulla su un modello che risponde ogni volta in modo diverso.
6. Annota le versioni di `abc2midi`, `mido` e Python: a differenza di LOMA, il loro output può cambiare con la versione.

## Che cosa si misura

| Indicatore | Come |
|---|---|
| Valido al primo tentativo | quota delle prove |
| Tentativi fino al file valido | da 1 a 5, oppure "mai" |
| Rispetto della consegna | battute, strumenti e gli altri requisiti, contati sul file MIDI con lo stesso programma per le tre condizioni |
| Errori silenziosi | battute le cui note non sommano al metro, nei file validi: uno strumento che le accetta nasconde un errore del modello |
| Costo | caratteri del prompt e di ogni risposta, sommati sui tentativi |
| Riproducibilità | la stessa risposta compilata 20 volte, e su una seconda macchina: uno SHA-256 o più |
| Ascolto | a mano, senza conoscere la condizione: i file sono rinominati da un'altra persona |

## Che cosa conterebbe contro LOMA

Il risultato si pubblica qualunque sia. LOMA non ha ragione d'essere come formato per le AI se, per gli stessi modelli, ABC o Python sono validi al primo tentativo più spesso, rispettano la consegna altrettanto bene e costano meno caratteri. La riproducibilità da sola non basta: anche un programma Python con ingressi fissi e una versione della libreria bloccata è riproducibile.

## Che cosa questo protocollo non mostra

Usa tre consegne brevi in un solo stile, e una manciata di modelli in un dato momento. Non dice nulla sui brani lunghi, sugli altri generi, né sui modelli usciti dopo.
