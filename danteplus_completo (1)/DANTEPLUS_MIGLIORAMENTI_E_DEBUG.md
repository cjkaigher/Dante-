# Dante+ — Miglioramenti, Correzioni e Debug

Questo documento descrive tutto ciò che deve essere cambiato, migliorato e debuggato in Dante+ per renderlo una base solida per l'insegnamento del pensiero computazionale e per la tecnologia italiana.

---

## 1. Correzioni critiche del linguaggio

### 1.1 Scoping dei blocchi
- Creare un nuovo `Ambiente` per ogni blocco `se`, `per`, `mentre`, `prova/cattura`, `funzione`, `classe`.
- Garantire che le variabili dichiarate nel blocco non sovrascrivano quelle esterne a meno che non siano esplicitamente aggiornate.
- Verificare che i blocchi `if`, `else`, `elif`, `while`, `for` abbiano scope locali corretti.

### 1.2 Separatori di istruzione
- Scegliere e applicare una strategia di terminazione delle istruzioni:
  - newline obbligatorio tra istruzioni, oppure
  - punto e virgola `;`, oppure
  - entrambi con regole chiare.
- Modificare il parser in modo che più istruzioni su una stessa riga siano considerate errore o richiedano un separatore.
- Aggiornare la documentazione e i messaggi di errore per chiarire la regola scelta.

### 1.3 Coerenza della sintassi di dichiarazione
- Eliminare nomi di token inutilizzati o incoerenti (`ALTRIMENTISE`, `NON_IN`, `FRECCIA` se non supportati).
- Se si mantiene `altrimenti se`, assicurarsi che venga tokenizzato e gestito coerentemente come costrutto unico o come due token consecutivi con parsing corretto.
- Stabilire una sintassi unica per la negazione e per gli operatori booleani.

---

## 2. Miglioramenti di design del linguaggio

### 2.1 Sintassi più chiara e didattica
- Standardizzare i costrutti su un modello simile a Python ma in italiano.
- Preferire `sestesso` o `io` coerentemente in OOP, ma documentare chiaramente il comportamento.
- Evitare mix di stili (es. `funzione nome()...fine` vs keyword miste non necessarie).

### 2.2 Operatori e precedenza
- Documentare la precedenza degli operatori e i pattern supportati.
- Valutare l'aggiunta di `^` come alias per potenza, oppure documentare che solo `**` è valido.
- Decidere se supportare assegnazioni multiple (`a = b = c = 5`) e comparazioni concatenate (`a < b < c`).

### 2.3 Funzionalità mancanti o incoerenti
- Aggiungere o rimuovere coerentemente feature come lambda (`→`) e `asserisci`.
- Testare e documentare l'utilizzo di comprensioni di lista, f-string e funzioni built-in.

---

## 3. Libreria standard e funzione del linguaggio

### 3.1 Libreria standard moderna
- Implementare moduli per:
  - gestione dati e dataframe
  - operazioni su array e matrici
  - analisi statistica
  - networking e servizi web
  - supporto LLM/NLP
  - spazio, quantistica, sicurezza
- Assicurare che la libreria supporti lo sviluppo di applicazioni reali italiane.

### 3.2 Sistema di import e package
- Creare un sistema di import robusto con pacchetti e sottopacchetti.
- Supportare moduli locali, libreria standard e pacchetti installati.
- Gestire i nomi dei moduli in modo coerente e in italiano.

### 3.3 Tooling per l'ecosistema italiano
- Documentazione in italiano e tutorial per scuola/università.
- Esempi concreti di algoritmi, IA ed LLM in italiano.
- Un ambiente di sviluppo interno compatibile con VS Code o un language server.

---

## 4. Debug e qualità del codice

### 4.1 Messaggi di errore migliori
- Errori lessicali e sintattici devono indicare riga, colonna e causa precisa.
- Errori runtime devono essere in italiano e spiegare perché il codice fallisce.
- Aggiungere suggerimenti utili per gli studenti quando possibile.

### 4.2 Test automatici
- Creare una suite di test per:
  - lexer
  - parser
  - interprete
  - funzioni built-in
  - OOP
  - gestione errori
- Scrivere test per i bug noti: scoping, separatori, token inutilizzati.

### 4.3 Pulizia del codice
- Rimuovere token e codice morti non utilizzati.
- Migliorare i nomi delle funzioni e l’organizzazione del parser.
- Aggiungere type hints ove utile e rendere il progetto più manutenibile.

---

## 5. Requisiti per un linguaggio italiano strategico

### 5.1 Formazione e didattica
- Linguaggio semplice ma rigoroso: minimizzare le eccezioni nel parsing.
- Toolkit educativo: REPL, debugger, esempi, esercizi.
- Strumenti per visualizzare algoritmi, ricorsione e strutture dati.

### 5.2 Indipendenza tecnologica
- Progettare Dante+ come base senza dipendenze esterne obbligatorie.
- Consentire interfacce con Python e librerie esterne solo come opzione.
- Costruire un ecosistema nazionale di moduli e pacchetti.

### 5.3 Innovazione e avanguardia
- Prevedere supporto per IA, LLM, data science e tecnologie emergenti.
- Integrare concetti per il lavoro futuro (big data, automazione, cloud, sicurezza).
- Rendere Dante+ utilmente collegabile a strumenti professionali italiani.

---

## 6. Roadmap delle priorità

### Priorità immediata
1. Correggere lo scoping.
2. Definire e imporre i separatori di istruzione.
3. Ripulire i token e le keyword inutilizzate.

### Priorità medio termine
1. Documentare la sintassi e la precedenza.
2. Aggiungere test approfonditi.
3. Migliorare i messaggi di errore.

### Priorità strategica
1. Costruire una libreria standard per IA e dati.
2. Perfezionare il sistema di import.
3. Creare community, documentazione e materiali didattici.

---

## 7. Conclusione

Per diventare una vera base italiana per la rivoluzione tecnologica, Dante+ deve evolvere da prototipo educativo a linguaggio con:
- semantica solida,
- sintassi chiara,
- tooling professionale,
- libreria standard avanzata,
- ecosistema di supporto italiano.

Queste modifiche non sono opzionali: sono necessarie per far sì che Dante+ non sia solo un esperimento, ma un progetto capace di contribuire alla forza lavoro e all'innovazione italiana.