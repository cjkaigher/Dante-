# Dante+ — Il Linguaggio di Programmazione Italiano

Benvenuto in **Dante+**, un linguaggio di programmazione completo, interpretato e scritto interamente in italiano. Progettato per essere intuitivo per chi si avvicina alla programmazione per la prima volta (come studenti di liceo o università), ma abbastanza potente da essere utilizzato per scopi pratici reali grazie alla sua ricca libreria standard.

Dante+ unisce la semplicità e la potenza di Python con una sintassi naturale e leggibile in lingua italiana.

## Indice

1. [Caratteristiche Principali](#caratteristiche-principali)
2. [Installazione](#installazione)
3. [Guida Rapida alla Sintassi](#guida-rapida-alla-sintassi)
4. [Tipi di Dato](#tipi-di-dato)
5. [Strutture di Controllo](#strutture-di-controllo)
6. [Funzioni e Classi](#funzioni-e-classi)
7. [Gestione degli Errori](#gestione-degli-errori)
8. [Libreria Standard](#libreria-standard)
9. [Programmi di Esempio](#programmi-di-esempio)

---

## Caratteristiche Principali

Dante+ offre un ambiente di programmazione moderno e completo:

*   **Sintassi 100% Italiana**: Dalle parole chiave (`se`, `mentre`, `funzione`) ai messaggi di errore, tutto è rigorosamente in italiano.
*   **Interprete in Python**: Costruito su Python 3, garantisce stabilità, multipiattaforma e prestazioni solide.
*   **Paradigma Multiplo**: Supporta programmazione imperativa, procedurale e orientata agli oggetti (OOP).
*   **Libreria Standard Ricca**: Include moduli pronti all'uso per matematica, gestione testi, liste, file system, richieste di rete (HTTP), database (SQLite) e interfacce grafiche (GUI).
*   **Messaggi di Errore Chiari**: Gli errori indicano esattamente la riga e il problema in lingua italiana, facilitando il debug per i principianti.

---

## Installazione

Dante+ richiede **Python 3.9** o superiore.

### Metodo 1: Script di Installazione Rapida (Linux/macOS)

Apri il terminale e naviga nella cartella di Dante+, poi esegui:

```bash
bash installa.sh
```

Questo script verificherà i requisiti, creerà un comando `dante` accessibile globalmente e aggiungerà il percorso al tuo `PATH`.

### Metodo 2: Installazione manuale

Puoi semplicemente usare Python per eseguire l'interprete:

```bash
python3 dante.py nomefile.dante
```

### Utilizzo

*   **Eseguire un programma**: `dante programma.dante`
*   **Avviare la console interattiva (REPL)**: `dante -i` (oppure solo `dante` senza argomenti)
*   **Modalità di debug (mostra Token e AST)**: `dante --debug programma.dante`

---

## Guida Rapida alla Sintassi

La sintassi di Dante+ è progettata per essere leggibile quasi come un testo in italiano.

### Variabili e Stampa

Le variabili si dichiarano con la parola chiave `variabile` seguita dal nome e dal valore. Per stampare a schermo si usa la funzione `stampa()`.

```dante
variabile nome = "Marco"
variabile eta = 25
stampa("Ciao, mi chiamo " + nome + " e ho " + testo(eta) + " anni.")
```

### Commenti

I commenti iniziano con il simbolo `#` e vengono ignorati dall'interprete.

```dante
# Questo è un commento su una riga
variabile x = 10  # Questo è un commento a fine riga
```

---

## Tipi di Dato

Dante+ supporta dinamicamente i tipi di dato fondamentali:

*   **Interi**: `variabile a = 42`
*   **Decimali**: `variabile pi = 3.14159`
*   **Testo (Stringhe)**: `variabile saluto = "Buongiorno"` (si possono usare apici singoli o doppi)
*   **Booleani**: `vero` e `falso`
*   **Nulla**: `nulla` (rappresenta l'assenza di valore, equivalente a `None` in Python)
*   **Liste**: `variabile numeri = [1, 2, 3, 4, 5]`
*   **Dizionari**: `variabile persona = {"nome": "Anna", "eta": 30}`

### Operatori

*   **Aritmetici**: `+`, `-`, `*`, `/`, `//` (divisione intera), `%` (modulo), `**` (potenza)
*   **Confronto**: `==`, `!=`, `<`, `>`, `<=`, `>=`
*   **Logici**: `e` (AND), `o` (OR), `non` (NOT)
*   **Appartenenza**: `in`, `non_in`

---

## Strutture di Controllo

I blocchi di codice in Dante+ si chiudono sempre con la parola chiave `fine`.

### Condizioni (Se / Altrimenti)

```dante
variabile punteggio = 85

se punteggio >= 90 allora
    stampa("Voto: Eccellente")
altrimenti se punteggio >= 70 allora
    stampa("Voto: Buono")
altrimenti
    stampa("Voto: Insufficiente")
fine
```

### Ciclo Per (For)

Il ciclo `per` può iterare su intervalli numerici o su elementi di una lista.

**Iterazione numerica:**
```dante
per i da 1 a 10 passo 2
    stampa("Numero: " + testo(i))
fine
```

**Iterazione su collezioni:**
```dante
variabile frutti = ["Mela", "Banana", "Pera"]
per frutto in frutti
    stampa("Ho mangiato una " + frutto)
fine
```

### Ciclo Mentre (While)

```dante
variabile contatore = 5
mentre contatore > 0
    stampa(contatore)
    contatore = contatore - 1
fine
stampa("Partenza!")
```

---

## Funzioni e Classi

Dante+ supporta pienamente la programmazione procedurale e orientata agli oggetti.

### Funzioni

Le funzioni si definiscono con `funzione`, possono accettare parametri (anche con valori predefiniti) e restituire valori con `ritorna`.

```dante
funzione saluta(nome, formale = falso)
    se formale allora
        ritorna "Buongiorno, " + nome + "."
    altrimenti
        ritorna "Ciao " + nome + "!"
    fine
fine

stampa(saluta("Professore", vero))
```

### Classi e Oggetti

Le classi si definiscono con `classe`. Il costruttore si chiama `inizio` e si usa `sestesso` per riferirsi all'istanza corrente (simile a `self` in Python). Per creare un oggetto si usa `nuovo`.

```dante
classe Animale
    funzione inizio(sestesso, nome)
        sestesso.nome = nome
    fine
    
    funzione parla(sestesso)
        stampa(sestesso.nome + " fa un verso.")
    fine
fine

classe Cane eredita Animale
    funzione parla(sestesso)
        stampa(sestesso.nome + " dice: Bau!")
    fine
fine

variabile fido = nuovo Cane("Fido")
fido.parla()
```

---

## Gestione degli Errori

Per gestire situazioni impreviste senza interrompere il programma, Dante+ utilizza il blocco `prova` / `cattura` / `infine`.

```dante
prova
    variabile risultato = 10 / 0
    stampa(risultato)
cattura errore come e
    stampa("Si è verificato un errore: " + testo(e))
infine
    stampa("Operazione conclusa.")
fine
```

Per generare intenzionalmente un errore si usa `lancia`:
```dante
lancia "Questo è un errore personalizzato!"
```

---

## Libreria Standard

Dante+ include una libreria standard ricca di funzionalità. I moduli si importano con `importa nome_modulo` o `da_modulo nome_modulo importa funzione`.

### Modulo `matematica`
Funzioni matematiche, trigonometria, logaritmi e generazione di numeri casuali.
```dante
importa matematica
variabile r = matematica.radice(16)
variabile casuale = matematica.intero_casuale(1, 100)
```

### Modulo `testo`
Funzioni avanzate per la manipolazione delle stringhe (maiuscolo, ricerca, espressioni regolari).
```dante
importa testo
variabile parole = testo.dividi("ciao mondo", " ")
```

### Modulo `lista`
Funzioni per operare su collezioni di dati (mappa, filtra, riduci, ordina).
```dante
importa lista
variabile numeri_pari = lista.filtra(funzione(x) ritorna x % 2 == 0 fine, [1, 2, 3, 4])
```

### Modulo `file`
Lettura, scrittura e gestione di file di testo, JSON e CSV.
```dante
importa file
file.scrivi("saluto.txt", "Ciao mondo!")
variabile contenuto = file.leggi("saluto.txt")
```

### Modulo `rete`
Richieste HTTP per scaricare dati da internet e interagire con API web.
```dante
importa rete
variabile risposta = rete.ottieni("https://api.github.com")
variabile dati_json = risposta.json()
```

### Modulo `database`
Interfaccia semplice per database SQLite.
```dante
importa database
variabile db = database.connetti("dati.db")
db.crea_tabella("utenti", {"id": "INTEGER", "nome": "TEXT"})
db.inserisci("utenti", {"nome": "Mario"})
variabile utenti = db.interroga("SELECT * FROM utenti")
```

### Modulo `grafica`
Creazione di interfacce grafiche a finestre (basato su Tkinter).
```dante
importa grafica
variabile fin = nuovo grafica.Finestra("La mia App", 400, 300)
variabile btn = nuovo grafica.Bottone(fin, "Cliccami!", funzione() stampa("Cliccato!") fine)
btn.posiziona()
fin.avvia()
```

### Modulo `tempo`
Gestione di date, ore e misurazione del tempo.
```dante
importa tempo
stampa("Oggi è il " + tempo.formato_data())
tempo.aspetta(2) # Pausa di 2 secondi
```

---

## Programmi di Esempio

Nella cartella `esempi/` troverai 6 programmi completi che dimostrano le potenzialità di Dante+:

1.  **`01_calcolatrice.dante`**: Una calcolatrice interattiva da terminale.
2.  **`02_rubrica.dante`**: Un'applicazione per gestire contatti utilizzando un database SQLite locale.
3.  **`03_meteo.dante`**: Un programma che si connette a un'API su internet per scaricare e mostrare le previsioni meteo di una città.
4.  **`04_indovina_numero.dante`**: Un gioco interattivo che utilizza classi, ereditarietà e salva le statistiche su un file JSON.
5.  **`05_analisi_dati.dante`**: Uno script che genera, salva e analizza dati statistici in formato CSV, disegnando istogrammi in ASCII.
6.  **`06_interfaccia_grafica.dante`**: Un'agenda personale completa con interfaccia grafica a finestre (GUI).

Per eseguire un esempio:
```bash
dante esempi/01_calcolatrice.dante
```

---
*Progettato e sviluppato con orgoglio da Manus AI.*
