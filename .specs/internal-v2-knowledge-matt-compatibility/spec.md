# Specifica decisionale: compatibilità Matt Pocock con il nuovo layout

**Stato: implementazione completata; verifica del comportamento dei consumatori
`not-run`.** Sono stati aggiornati la sorgente e le sole proiezioni elencate
in questa decisione. Non sono state eseguite prove su copie isolate o
migrazioni.

## Obiettivo

Fare in modo che le skill Matt Pocock rispettino il nuovo layout nei
repository che lo adottano, senza dipendere da `internal-knowledge` o da
`internal-v2-knowledge` per produrre specifiche, ticket, glossari e decisioni.
Nei repository che non lo adottano continuano a valere le regole esistenti.
La nuova skill può essere realizzata e verificata separatamente.

Fonte: [specifica di internal-v2-knowledge](/Users/diego.lagosmorales/Documents/AI/ai-projects/ai-cloud-strategy/.specs/internal-v2-knowledge/spec.md),
sezioni «Matt Pocock compatibility» e «Acceptance checks».

## Conflitto verificato

La trasformazione avviene nella [sorgente del normalizzatore](../../.github/skills/local-agent-sync-external-resources/scripts/sync_external_resources_core.py).
Le prove di parità confrontano il candidato con le copie distribuite, quindi il
rilascio A aggiorna nella stessa attività solo le proiezioni approvate qui sotto.
Gli originali upstream e le installazioni dei consumatori restano invariati.

I [test dei candidati](../../.github/skills/local-agent-sync-external-resources/tests/scripts/test_candidate.py)
invece confrontano il testo generato con quello distribuito: il blocco dei
percorsi, i blocchi di `domain-modeling` e il corpo di `grill-with-docs`.
Cambiare il testo prodotto dal flusso ordinario lasciando ferme le copie
rompe quei confronti. Il test mirato ha confermato il conflitto prima
dell'aggiornamento delle proiezioni e ora passa.

## Requisiti già chiusi

- Cambiare solo la personalizzazione locale, mai il testo originale di
  Matt né le configurazioni dei consumatori. Mantenere la parità fra il
  candidato ordinario e il distribuito; nessuna esclusione per far passare i
  controlli.
- Conservare i riferimenti espliciti e i tracker locali o remoti configurati.
  Per il nuovo assetto usare `specs/` e `issues/` nell'unità di lavoro;
  la specifica di progetto segue `domains/<d>/projects/<p>/specs/<feature>/spec.md`.
  Un dominio senza progetti usa `domains/<d>/specs/<feature>/spec.md` e
  `domains/<d>/issues/`.
  Rilevare l'adozione leggendo `AGENTS.local.md` alla radice, se esiste;
  leggere `AGENTS.md` solo se `AGENTS.local.md` non esiste. Il file selezionato
  deve dichiarare esplicitamente il nuovo layout. Non inferire l'adozione dalla
  sola presenza di cartelle. Non creare cartelle al bisogno di un'altra unità,
  né duplicare una fonte durevole.
- Il valore predefinito per i ticket locali di implementazione resta temporaneo sotto
  `tmp/.issues/`: `tmp/.issues/<d>/projects/<p>/<feature>/<NN>-<slug>.md` per
  un progetto e `tmp/.issues/<d>/<feature>/<NN>-<slug>.md` per un dominio senza
  progetti. Le configurazioni locali esplicite e i tracker remoti prevalgono.
  Non spostare documenti esistenti.
- Usare `GLOSSARY.md` e tenere le decisioni in `docs/adr/` all'ambito
  competente; quelle trasversali vanno in `docs/adr/` alla radice. Niente
  marcatori di gestione nei documenti nuovi; corpi e numeri delle decisioni
  accettate restano invariati. Ogni scrittura richiede il consenso previsto
  dal repository consumatore.
- Verificare i consumatori del contratto di percorsi: Setup e il suo modello
  `issue-tracker-local.md`, Ask Matt, To Tickets, Code Review e To Spec.
  Su To Spec preservare il contratto delle verifiche. Per la parte conoscenza
  verificare `domain-modeling` (incluso `ADR-FORMAT.md`) e `grill-with-docs`.
  Per la sola sezione Wayfinding del template Setup, usare
  `tmp/.wayfinder/<effort>/` preservando il testo del flusso. Non cambiare
  Wayfinding nelle skill, configurazioni di invocazione, pin o normalizzazioni
  indipendenti.

## Decisioni chiuse

- **Rilascio A.** Aggiornare normalizzatore e proiezioni autorizzate insieme;
  mantenere i controlli di parità. Questa eccezione circoscritta non modifica
  gli originali upstream e non distribuisce le modifiche alle installazioni
  dei consumatori.
- **Segnale di adozione.** Leggere `AGENTS.local.md` alla radice se esiste;
  leggere `AGENTS.md` solo quando `AGENTS.local.md` non esiste. Il file
  selezionato deve dichiarare esplicitamente il nuovo layout. La sola presenza
  di cartelle non basta. Se il file selezionato non dichiara il layout,
  preservare il comportamento attuale; non ripiegare su `AGENTS.md` quando
  esiste `AGENTS.local.md`.
- **Precedenza.** Riferimenti e configurazioni espliciti, locali o remoti,
  prevalgono sui valori predefiniti del layout. Se le destinazioni esplicite
  confliggono e il proprietario non è chiaro, fermarsi prima di scrivere.
- **Ticket locali.** Il valore predefinito resta sotto `tmp/.issues/`, organizzato per
  dominio/progetto/feature; non diventano contenuto durevole del repository.
  Le configurazioni locali esplicite e i tracker remoti configurati restano
  prevalenti.
- **Percorsi Wayfinding nel template Setup.** Su scelta esplicita dell'utente,
  la sola sezione Wayfinding di `issue-tracker-local.md` usa
  `tmp/.wayfinder/<effort>/` per mappe e ticket. Il testo del flusso resta
  invariato; non si spostano record esistenti e non si cambia Wayfinding nelle
  skill.
- **Autorizzazione di modifica.** Per questo rilascio sono autorizzati la
  sorgente locale e le sole proiezioni protette seguenti:
  `mattpocock-setup-matt-pocock-skills/SKILL.md`,
  `mattpocock-setup-matt-pocock-skills/issue-tracker-local.md`,
  `mattpocock-ask-matt/SKILL.md`,
  `mattpocock-to-tickets/SKILL.md`,
  `mattpocock-code-review/SKILL.md`,
  `mattpocock-to-spec/SKILL.md`,
  `mattpocock-domain-modeling/SKILL.md`,
  `mattpocock-domain-modeling/ADR-FORMAT.md` e
  `mattpocock-grill-with-docs/SKILL.md`. Nessun altro bundle o file protetto
  rientra nell'autorizzazione.

## Condizioni per chiudere la decisione

- Il rilascio mantiene i controlli di parità e preserva i contenuti non
  interessati. I test nativi verificano la normalizzazione, la sostituzione
  degli override obsoleti, l'idempotenza e la parità delle proiezioni.
- La prova di continuità dei consumatori richiede un'autorizzazione separata e
  resta `not-run`; i test di trasformazione non dimostrano il comportamento
  del modello.
- Nessun aggiornamento automatico a installazioni esistenti né spostamento
  di documenti.
