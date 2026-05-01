# 🚀 Come installare Dante+ sul tuo computer

Benvenuto nel mondo di **Dante+**! Questo linguaggio di programmazione è stato creato appositamente per te: è completamente in italiano, è facile da leggere come una normale frase e, allo stesso tempo, è potente abbastanza da creare veri programmi, siti web e interfacce grafiche.

In questa guida vedremo passo per passo come scaricare e installare Dante+ sul tuo computer, che tu stia usando Windows, Mac o Linux. Non preoccuparti se non hai mai programmato prima: ti guideremo in ogni singolo passaggio.

---

## 🛠️ Prerequisiti: Cosa ti serve prima di iniziare

Dante+ è un linguaggio "interpretato", e il suo motore (l'interprete) è scritto in **Python**. Questo significa che, prima di poter usare Dante+, devi avere Python installato sul tuo computer.

Se non hai Python, segui questi passaggi:

### 🪟 Per gli utenti Windows
1. Vai sul sito ufficiale: [python.org/downloads](https://www.python.org/downloads/)
2. Clicca sul grande pulsante giallo **"Download Python 3.x.x"**.
3. Apri il file appena scaricato.
4. **⚠️ PASSAGGIO FONDAMENTALE:** Nella primissima schermata di installazione, in basso, assicurati di mettere la spunta sulla casella **"Add python.exe to PATH"** (Aggiungi Python al PATH). Se dimentichi questo passaggio, il computer non saprà dove trovare Python!
5. Clicca su "Install Now" e aspetta la fine dell'installazione.

### 🍎 Per gli utenti Mac (macOS)
1. Vai sul sito ufficiale: [python.org/downloads](https://www.python.org/downloads/)
2. Clicca sul pulsante per scaricare l'installer per macOS.
3. Apri il file `.pkg` scaricato e segui le istruzioni a schermo (basta cliccare "Continua" e "Accetta").
4. Alla fine dell'installazione, si aprirà una cartella: fai doppio clic sul file **"Install Certificates.command"** per permettere a Python di accedere a internet in modo sicuro.

### 🐧 Per gli utenti Linux
Se usi Linux (es. Ubuntu, Mint, Debian), probabilmente Python è già installato. Per sicurezza, apri il terminale e digita:
```bash
sudo apt update
sudo apt install python3 python3-pip
```

---

## 📥 Passo 1: Scaricare Dante+

Ora che hai Python, possiamo scaricare Dante+!

1. Scarica il file **`danteplus.zip`** che ti è stato fornito (o che trovi nella pagina ufficiale del progetto).
2. Trova il file scaricato (di solito nella cartella "Download" o "Scaricati").
3. **Estrai (decomprimi)** il file zip:
   - **Windows:** Clicca col tasto destro sul file `danteplus.zip` e scegli **"Estrai tutto..."**, poi clicca su "Estrai".
   - **Mac:** Fai doppio clic sul file `danteplus.zip` per estrarlo automaticamente.
   - **Linux:** Clicca col tasto destro e scegli "Estrai qui".
4. Ora avrai una cartella chiamata `danteplus`. Ti consigliamo di spostarla in un posto comodo, ad esempio sul Desktop (Scrivania) o nei Documenti.

---

## ⚙️ Passo 2: Installare Dante+

Adesso dobbiamo dire al tuo computer come riconoscere il comando `dante`.

### 🪟 Su Windows
1. Apri la cartella `danteplus` che hai appena estratto.
2. Clicca sulla barra degli indirizzi in alto (dove c'è scritto il percorso della cartella, es. `C:\Utenti\TuoNome\Desktop\danteplus`).
3. Cancella tutto, scrivi `cmd` e premi **Invio**. Si aprirà una finestra nera (il Prompt dei comandi).
4. In questa finestra nera, digita esattamente questo comando e premi Invio:
   ```cmd
   pip install -e .
   ```
   *(Attenzione: c'è uno spazio e un punto alla fine del comando!)*
5. Aspetta qualche secondo finché non vedi un messaggio di successo.

### 🍎 Su Mac o 🐧 Su Linux
1. Apri l'applicazione **Terminale** (su Mac la trovi in Applicazioni > Utility > Terminale).
2. Devi "navigare" dentro la cartella di Dante+. Se l'hai messa sul Desktop, scrivi:
   ```bash
   cd ~/Desktop/danteplus
   ```
   *(Se il tuo computer è in italiano, potrebbe essere `cd ~/Scrivania/danteplus`)*
3. Ora digita questo comando e premi Invio:
   ```bash
   pip3 install -e .
   ```
   *(Se ti dà un errore di permessi, prova con `sudo pip3 install -e .` e inserisci la password del tuo computer)*

---

## ✅ Passo 3: Verificare che funzioni

Ci siamo quasi! Controlliamo se tutto è andato a buon fine.

Sempre nel Terminale (o Prompt dei comandi), digita:
```bash
dante --versione
```

Se vedi apparire una scritta come **`Dante+ 1.0 — Il linguaggio di programmazione italiano`**, congratulazioni! 🎉 Hai installato Dante+ con successo.

---

## 💻 Passo 4: Scrivere il tuo primo programma

Ora che hai Dante+, proviamolo subito!

1. Apri un semplice editor di testo (Blocco Note su Windows, TextEdit su Mac, o meglio ancora scarica [Visual Studio Code](https://code.visualstudio.com/) che è fantastico per programmare).
2. Scrivi queste righe di codice:

```dante
# Questo è il mio primo programma in Dante+!

variabile nome = leggi("Come ti chiami? ")
stampa("Ciao " + nome + ", benvenuto nel mondo della programmazione!")

se nome == "Dante" allora
    stampa("Che bel nome, proprio come il Sommo Poeta!")
altrimenti
    stampa("Sei pronto a imparare a programmare in italiano?")
fine
```

3. Salva il file sul Desktop chiamandolo **`saluto.dante`**. (Assicurati che non si chiami `saluto.dante.txt`!).
4. Apri il Terminale / Prompt dei comandi, vai sul Desktop e avvia il tuo programma:
   ```bash
   cd Desktop
   dante saluto.dante
   ```

Il computer ti chiederà il tuo nome e ti saluterà in italiano!

---

## 🎮 Modalità Interattiva (La "Palestra" di Dante+)

Dante+ ha anche una modalità speciale dove puoi provare i comandi uno alla volta e vedere subito il risultato. È perfetta per imparare e fare esperimenti!

Per avviarla, apri il Terminale e digita semplicemente:
```bash
dante -i
```

Vedrai apparire il logo di Dante+. Ora puoi scrivere un comando, ad esempio:
```dante
stampa(5 + 10 * 2)
```
Premi Invio e vedrai subito il risultato (`25`). Quando hai finito di giocare, scrivi `esci()` e premi Invio.

---

## 📚 Dove imparare di più?

Dentro la cartella `danteplus` che hai scaricato, troverai:
- Una cartella **`esempi/`** piena di programmi già fatti da cui imparare (c'è una calcolatrice, un gioco per indovinare i numeri, un'app per il meteo e molto altro!).
- Un file **`README.md`** con tutta la documentazione ufficiale su come usare cicli, funzioni, classi e la libreria standard.

**Buon divertimento e buona programmazione con Dante+! 🇮🇹💻**
Se hai problemi, chiedi aiuto al tuo insegnante o cerca su internet gli errori che ti appaiono nel terminale.**
