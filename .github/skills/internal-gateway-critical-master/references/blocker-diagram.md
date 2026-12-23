# Blocker Diagram Template

Load this file when the report has at least one 🛑 finding. Every 🛑 finding
gets exactly one diagram with this shape, placed after the suggestion line.

````markdown
```mermaid
flowchart TD
    subgraph Now["❌ Problem: how it works today"]
        A1["Step<br/>concrete detail"] --> A2["Step<br/>concrete detail"]
        A2 --> A3["Damage: effect<br/>number, estimate, or observable effect"]
    end
    subgraph After["✅ Change: how it will work"]
        B1["Step<br/>concrete detail"] --> B2["Step<br/>concrete detail"]
        B2 --> B3["Result: expected outcome<br/>how to verify it"]
    end
    Now -->|"What to change: where<br/>which change"| After
```
````

## Rules

- Use two subgraphs only. Each is a straight chain of two to four steps.
- Give each step two lines: the action and one concrete detail, such as a
  field, value, time, amount, file, or quoted passage.
- End the ❌ chain with the damage: a number, an estimate, or a concrete
  observable effect. Do not invent precision.
- End the ✅ chain with the result and how to verify it.
- Label the arrow with what to change and where.
- Localize every label. Italian subgraph titles are `❌ Problema: come
  funziona oggi` and `✅ Cambiamento: come funzionerà`.
- Use no colors, styles, classes, or other diagram types.

## Decision blocker

When the remedy is a user choice, the ✅ chain shows the decision path, not a
chosen option:

1. The criterion the choice must meet.
2. The options, in one step.
3. How to verify the choice against the criterion.

Label the arrow with the decision and when it must be made.

## Final syntax check

Check the exact diagram after translating and editing labels, before sending
the report.

- **Local parser available:** Parse the final Mermaid source, not just the
  Markdown fence. Fix any syntax error and parse it again. Use only tools
  allowed in report-only mode; do not install a parser or upload the diagram.
- **No local parser:** Check each quoted node, subgraph, and edge label for
  its closing quote and delimiter: `A["label"]`, `subgraph Now["label"]`,
  `-->|"label"|`. Check both `end` lines and the closing Markdown fence.
  Rephrase labels with embedded double quotes. Mark syntax as unverified.

## Example

```mermaid
flowchart TD
    subgraph Now["❌ Problema: come funziona oggi"]
        A1["Certificato TLS di api-clienti<br/>rinnovo manuale una volta l'anno"] --> A2["Scadenza il 12 marzo<br/>nessun avviso configurato"]
        A2 --> A3["Il certificato scade<br/>i client rifiutano la connessione"]
        A3 --> A4["Danno: API clienti irraggiungibile<br/>stima 2-4 ore fino al rinnovo manuale"]
    end
    subgraph After["✅ Cambiamento: come funzionerà"]
        B1["Certificato TLS di api-clienti<br/>rinnovo automatico 30 giorni prima"] --> B2["Controllo giornaliero<br/>avviso sotto i 14 giorni residui"]
        B2 --> B3["Il nuovo certificato è attivo<br/>prima della vecchia scadenza"]
        B3 --> B4["Risultato: nessuna interruzione<br/>verifica: data di scadenza letta con openssl"]
    end
    Now -->|"Cosa cambiare: ingress.yaml<br/>rinnovo automatico e avviso"| After
```
