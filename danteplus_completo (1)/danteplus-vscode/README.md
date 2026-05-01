# Dante+ per Visual Studio Code

**L'estensione ufficiale per il linguaggio di programmazione italiano Dante+.**

Questa estensione trasforma VS Code nell'ambiente di sviluppo ideale per scrivere ed eseguire programmi `.dante`.

---

## Funzionalità

### ▶️ Pulsante Run (Esegui)

Apri qualsiasi file `.dante` in VS Code e troverai:

- **Pulsante ▶ in alto a destra** nella barra del titolo dell'editor
- **Tasto F5** per eseguire immediatamente
- **Tasto Ctrl+F5** (Cmd+F5 su Mac) come alternativa
- **Click destro** sul file → "Esegui file Dante+"

Il programma viene eseguito nel **terminale integrato** di VS Code.

### 🎨 Syntax Highlighting

Colorazione sintattica completa per tutti i costrutti di Dante+:

| Elemento | Colore |
|---|---|
| Parole chiave (`se`, `mentre`, `per`, `funzione`...) | Rosso |
| Dichiarazioni (`variabile`, `classe`, `importa`...) | Viola |
| Stringhe | Azzurro |
| Numeri | Blu |
| Booleani (`vero`, `falso`, `nulla`) | Rosso grassetto |
| Moduli standard (`matematica`, `rete`...) | Arancione |
| Funzioni built-in (`stampa`, `leggi`...) | Viola |
| Commenti | Grigio corsivo |

### 💡 Completamento Automatico (IntelliSense)

Mentre scrivi, VS Code suggerisce:

- Tutte le parole chiave di Dante+
- Snippet pronti per i costrutti più comuni
- Completamento dei nomi dei moduli

### 📖 Documentazione al Passaggio del Mouse

Passa il mouse su qualsiasi parola chiave (`se`, `funzione`, `stampa`, ecc.) per vedere:

- Descrizione della parola chiave
- Esempio di utilizzo con syntax highlighting

### ✂️ Snippets

Digita il prefisso e premi Tab per espandere:

| Prefisso | Espansione |
|---|---|
| `var` | `variabile nome = valore` |
| `se` | Blocco `se...allora...fine` |
| `sea` | Blocco `se...allora...altrimenti...fine` |
| `per` | Ciclo `per i da 1 a 10` |
| `perin` | Ciclo `per elemento in lista` |
| `mentre` | Ciclo `mentre condizione` |
| `fun` | Definizione funzione |
| `classe` | Definizione classe completa |
| `prova` | Blocco `prova...cattura...fine` |
| `httpget` | Richiesta HTTP GET completa |
| `dbconn` | Template database SQLite |
| `main` | Template programma principale |
| `header` | Intestazione file |

### 🎨 Temi

Due temi ottimizzati per Dante+:

- **Dante+ Scuro** — tema scuro ispirato a GitHub Dark
- **Dante+ Chiaro** — tema chiaro pulito e leggibile

Attivali da: `File → Preferenze → Tema colore → Dante+ Scuro/Chiaro`

---

## Installazione

### Metodo 1: Installa dal file .vsix (consigliato)

1. Scarica il file `danteplus-1.0.0.vsix` dalla cartella dell'estensione
2. Apri VS Code
3. Vai su **Estensioni** (Ctrl+Shift+X)
4. Clicca sui **tre puntini** (⋯) in alto a destra
5. Seleziona **"Installa da VSIX..."**
6. Scegli il file `danteplus-1.0.0.vsix`
7. Riavvia VS Code

### Metodo 2: Installa manualmente (sviluppatori)

```bash
# Copia la cartella dell'estensione in:
# Windows: %USERPROFILE%\.vscode\extensions\danteplus-1.0.0\
# macOS/Linux: ~/.vscode/extensions/danteplus-1.0.0/

cp -r danteplus-vscode ~/.vscode/extensions/danteplus-1.0.0/
```

Poi riavvia VS Code.

---

## Configurazione

Vai su `File → Preferenze → Impostazioni` e cerca "Dante+" per configurare:

| Impostazione | Default | Descrizione |
|---|---|---|
| `danteplus.percorsoInterprete` | `dante` | Percorso del comando dante |
| `danteplus.terminaleIntegrato` | `true` | Usa il terminale integrato |
| `danteplus.pulisciTerminale` | `false` | Pulisci il terminale prima di ogni esecuzione |

### Se `dante` non viene trovato

Se il comando `dante` non è nel PATH, imposta il percorso completo:

**Windows:**
```json
"danteplus.percorsoInterprete": "C:\\Python311\\Scripts\\dante.exe"
```

**macOS/Linux:**
```json
"danteplus.percorsoInterprete": "/usr/local/bin/dante"
```

Oppure usa Python direttamente:
```json
"danteplus.percorsoInterprete": "python3 /percorso/completo/danteplus/dante.py"
```

---

## Uso rapido

1. Crea un nuovo file `.dante` (Ctrl+Shift+P → "Nuovo file .dante")
2. Scrivi il tuo codice
3. Premi **F5** per eseguirlo
4. Il risultato appare nel terminale integrato

---

## Requisiti

- Visual Studio Code 1.74 o superiore
- Dante+ installato (`pip install -e .` nella cartella danteplus)
- Python 3.8 o superiore

---

## Segnalazione problemi

Visita [danteplus.it](https://danteplus.it) per documentazione e supporto.

---

*Dante+ — Il linguaggio di programmazione italiano 🇮🇹*
