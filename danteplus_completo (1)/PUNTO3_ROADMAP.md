# Punto 3: Roadmap Libreria Standard e Sistema Import

**Data:** 2026-05-01  
**Stato:** Pianificato (non implementato)

## Visione Globale

Dante+ deve diventare una lingua per **analisi dati, algebra, statistica, NLP** con una **libreria standard moderna** divisa in sessioni focali.

### Libreria Standard Attuale (1487 LOC)
- ✓ `matematica.py` (120) — trigonometria, costanti, combinatoria
- ✓ `lista.py` (108) — map, filter, reduce, zip, ordinamento
- ✓ `testo.py` (123) — regex, split, join, case, formattazione
- ✓ `file.py` (167) — I/O, filesystem
- ✓ `tempo.py` (110) — sleep, datetime, timestamp
- ✓ `rete.py` (159) — HTTP, socket (stubs)
- ✓ `database.py` (160) — SQLite wrapper
- ✓ `grafica.py` (305) — turtle graphics
- ✓ `sistema.py` (233) — os, subprocess, processi

### Libreria Mancante (Prioritaria)
- ❌ Dataframe / Elaborazione dati (pandas-like)
- ❌ Array / Algebra Lineare (numpy-like)
- ❌ Statistica avanzata (scipy-like)
- ❌ NLP / Testo avanzato (NLTK/spacy-like)
- ❌ LLM / Integrazione API
- ❌ Spazio, quantistica, sicurezza

---

## Sessioni Pianificate (Future)

### Sessione 3.1: Sottopacchetti & Alias (SHORT-TERM)
**Obiettivo:** Infrastruttura import moderna  
**Componenti:**
- Parser: supportare `da dati.dataframe importa DataFrame`
- Interprete: carico da `libreria_standard/dati/dataframe.py`
- File system: directory-based packages
**Sforzo:** 1 ora  
**Risk:** Basso — solo parser/interprete

```dante
importa dati                           # carica dati/__init__.py
importa dati come D                    # alias
importa dati.dataframe                 # sottopacchetto
da dati.dataframe importa DataFrame    # parziale + alias
```

### Sessione 3.2: Dataframe & Elaborazione Dati (MEDIUM-TERM)
**Obiettivo:** Supporto analisi dati  
**Cosa:** Modulo `dati/` con:
- `carica_csv(file, sep=",")` 
- `carica_json(file)`
- `DataFrame` class (wrapper pandas/Python puro)
- Aggregazione, groupby, join, pivot

**Sforzo:** 250-400 LOC  
**Dipendenze:** pandas (opzionale) o implementazione Python pura

```dante
importa dati
df = dati.carica_csv("vendite.csv")
risultato = df.groupby("categoria").somma("prezzo")
```





### Sessione 3.3: Array & Algebra Lineare (MEDIUM-TERM)
**Obiettivo:** Calcolo scientifico  
**Cosa:** Modulo `algebra/` con:
- `matrice(lista)` — creazione
- `.trasponi()`, `.determinante()`, `.inversa()`
- `.prodotto(altra)` — prodotto scalare/matriciale
- Decomposizioni, autovalori

**Sforzo:** 200-350 LOC  
**Dipendenze:** numpy (opzionale) o Decimal/array puro

```dante
importa algebra
m = algebra.matrice([[1,2],[3,4]])
det = m.determinante()
```

### Sessione 3.4: Statistica & Probabilità (SHORT-TERM)
**Obiettivo:** Analisi statistica e simulazioni  
**Cosa:** Modulo `statistica/` con:
- `media, mediana, dev_std, varianza`
- Distribuzioni: normale, uniforme, binomiale
- Test statistici, intervalli di confidenza
- Random sampling

**Sforzo:** 150-250 LOC  
**Dipendenze:** scipy (opzionale)

```dante
importa statistica
dati = [1, 2, 3, 4, 5]
m = statistica.media(dati)
norm = statistica.distribuzione_normale(n=10000, media=0, sigma=1)
```

### Sessione 3.5: NLP & Text Avanzato (MEDIUM-TERM)
**Obiettivo:** Elaborazione linguistica  
**Cosa:** Modulo `testo_avanzato/` con:
- `tokenizza(testo)` — parole, frasi
- `lemmatizza(token)` — lemmatizzazione
- `analizza_sentimento(testo)` — positivo/negativo/neutro
- `estrai_entita(testo)` — named entity recognition

**Sforzo:** 200-300 LOC  
**Dipendenze:** NLTK, spacy (opzionali)

```dante
importa testo_avanzato
token = testo_avanzato.tokenizza("Adoro questo progetto!")
sentimento = testo_avanzato.analizza_sentimento(...)
```

### Sessione 3.6: LLM & API Esterne (LONG-TERM)
**Obiettivo:** Integrazione con servizi cloud  
**Cosa:** Modulo `ia/` con:
- `chiama_claude(prompt)` — Anthropic API
- `chiama_openai(prompt)` — OpenAI API
- `embedda(testo)` — embedding text
- Prompt caching, streaming

**Sforzo:** 150-250 LOC  
**Dipendenze:** anthropic, openai SDK

```dante
importa ia
risposta = ia.chiama_claude("Riassumi questo testo")
```

### Sessione 3.7: Documentazione & Tutorial (ONGOING)
**Obiettivo:** Learning path per scuola/università  
**Cosa:**
- README.md per ogni modulo
- Docstring in italiano
- 5-10 esercizi per argomento
- Jupyter notebooks (esempi)

**Sforzo:** Non-code, ma critico

---

## Decisioni Architetturali

### Import System Design
```
importa X                    # Modulo flat o __init__.py
importa X.Y                  # Sottopacchetto
importa X come Y             # Alias
da X importa Y               # Importazione selettiva
da X.Y importa Z             # Parziale + sottopacchetto
```

### Struttura FileSystem
```
libreria_standard/
  matematica.py              # Moduli flat (backward compat)
  lista.py
  testo.py
  file.py
  tempo.py
  rete.py
  database.py
  grafica.py
  sistema.py
  
  dati/                       # Sottopacchetti (future)
    __init__.py             # Esporta: carica_csv, carica_json, DataFrame
    dataframe.py
    csv.py
    json_parser.py
  
  algebra/
    __init__.py
    matrici.py
    vettori.py
  
  statistica/
    __init__.py
    distribuzioni.py
    test.py
```

### Convenzioni Moduli
```python
# Ogni modulo deve avere:
def crea_modulo(interprete) -> ModuloDante:
    """Crea il modulo e lo registra."""
    attributi = {
        "funzione1": lambda ...: ...,
        "funzione2": lambda ...: ...,
        "Classe": ClassePython,
    }
    return ModuloDante(nome=..., attributi=attributi)
```

---

## Dipendenze Esterne Considerate

### Obbligatorie
- Nessuna (libreria standard Python copre tutto)

### Opzionali (graceful degradation)
- `pandas` — Sessione 3.2 (dataframe)
- `numpy` — Sessione 3.3 (algebra)
- `scipy` — Sessione 3.4 (statistica avanzata)
- `nltk` / `spacy` — Sessione 3.5 (NLP)
- `anthropic` / `openai` — Sessione 3.6 (LLM)

**Approccio:** Fallback a implementazioni Python pure se libreria manca.

---

## Priorità per Implementazione

### CRITICA (sblocca altro)
1. **Sessione 3.1** — Sottopacchetti & alias
   - Abilita la struttura hierarchical
   - Piccolo, basso rischio

### ALTA (valore didattico)
2. **Sessione 3.2** — Dataframe (analisi dati)
3. **Sessione 3.4** — Statistica (scuola)
4. **Sessione 3.3** — Algebra (scuola)

### MEDIA (specializzato)
5. **Sessione 3.5** — NLP (università)
6. **Sessione 3.6** — LLM (innovazione)

### BASSA (infra)
7. **Sessione 3.7** — Documentazione

---

## Checklist Implementazione (per Sessione 3.1)

### Parser
- [ ] `_istruzione_importa_da()` supporta `modulo.sottopacchetto`
- [ ] Test: `da dati.dataframe importa X`

### Interprete
- [ ] `_carica_modulo_standard()` supporta path `dati/dataframe.py`
- [ ] Backward compat con `dati_dataframe.py` flat
- [ ] Cache moduli funziona ancora
- [ ] Test: `importa dati`, `importa dati.dataframe`

### FileSystem
- [ ] Crea `libreria_standard/dati/__init__.py` (stub)
- [ ] Crea `libreria_standard/algebra/__init__.py` (stub)
- [ ] I moduli flat rimangono invariati

### Test
- [ ] `importa dati` carica `dati/__init__.py` ✓
- [ ] `importa dati come D` funziona ✓
- [ ] `importa dati.dataframe` fallisce gracefully se non esiste
- [ ] `da dati importa X` funziona ✓
- [ ] Nessuna regressione su moduli flat ✓

---

## Timeline Stimato

- **Oggi:** Analisi + Pianificazione (DONE ✓)
- **Prossima sessione:** Sessione 3.1 (1h)
- **+1w:** Sessione 3.2 + 3.4 (dataframe, statistica) — 2 sessioni parallele
- **+2w:** Sessione 3.3 (algebra)
- **+3w:** Sessione 3.5 (NLP) — opzionale per MVP
- **+1m:** Sessione 3.7 (Docs) — ongoing

---

## Note di Progettazione

1. **Semplicità prima di potenza:** Fallback a implementazioni Python pure fino a che librerie esterne non sono critiche.

2. **Italiano primo:** Nomi funzioni, docstring, messaggi errori sempre in italiano.

3. **Didattica:** Ogni modulo include esempi ed esercizi per studenti.

4. **Backward compat:** Moduli flat rimangono supportati; `importa matematica` continua a funzionare.

5. **Graceful degradation:** Se `pandas` manca, usa Python lists/dicts e segnala. Non crash.

6. **Testabilità:** Unit test per ogni modulo (sesione separata).

---

**Documento redatto:** 2026-05-01  
**Prossimo passo:** Implementare Sessione 3.1 (sottopacchetti & alias)
