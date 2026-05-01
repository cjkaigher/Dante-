# libreria_standard/dati/dataframe.py — Sottopacchetto 'dati.dataframe' per Dante+
#
# DataFrame leggero in Python puro per analisi tabellare didattica.
# Ispirato a pandas ma volutamente ridotto: niente indici complessi,
# niente serie, niente broadcasting. Solo righe e colonne.
#
# Storage: lista di dizionari (una riga = un dizionario colonna→valore).
# Le operazioni (filtra, seleziona, mappa, ...) restituiscono un nuovo
# DataFrame: i dati originali non vengono mai modificati.

import csv as _csv
import statistics as _stats
from dante_interprete import ModuloDante, ErroreDante


# Riferimento all'interprete corrente, usato per chiamare funzioni Dante+
# (FunzioneDante) come se fossero Python callable. Impostato da crea_modulo().
_INTERPRETE = None


def _chiama(fn, *args):
    """Chiama 'fn' con 'args'. Funziona sia per Python callable che FunzioneDante."""
    if callable(fn):
        return fn(*args)
    if _INTERPRETE is None:
        raise ErroreDante("interprete non disponibile per chiamare la funzione")
    return _INTERPRETE._chiama(fn, list(args), {}, 0)


def _e_funzione(fn):
    """Vero se 'fn' è chiamabile (Python o Dante+)."""
    if callable(fn):
        return True
    # FunzioneDante / MetodoDante non sono callable ma hanno questi attributi
    return hasattr(fn, "corpo") or hasattr(fn, "funzione")


# ------------------------------------------------------------------ #
#  Classe DataFrame                                                   #
# ------------------------------------------------------------------ #

class DataFrame:
    """Tabella di dati con righe e colonne.

    Costruzione:
        DataFrame([{"a": 1, "b": 2}, {"a": 3, "b": 4}])    # lista di dict
        DataFrame({"a": [1, 3], "b": [2, 4]})              # dict di liste
        DataFrame([[1, 2], [3, 4]], colonne=["a", "b"])    # matrice + intestazione
    """

    def __init__(self, dati=None, colonne=None):
        if dati is None:
            self._righe = []
            self._colonne = list(colonne) if colonne else []
            return

        # Caso 1: dict di liste → {"a": [...], "b": [...]}
        if isinstance(dati, dict):
            cols = list(dati.keys())
            lunghezze = [len(v) for v in dati.values()]
            if lunghezze and len(set(lunghezze)) > 1:
                raise ErroreDante("le colonne devono avere la stessa lunghezza")
            n = lunghezze[0] if lunghezze else 0
            self._righe = [{c: dati[c][i] for c in cols} for i in range(n)]
            self._colonne = cols
            return

        if not isinstance(dati, list):
            raise ErroreDante("dati deve essere lista di dizionari, dict di liste, o matrice")

        if not dati:
            self._righe = []
            self._colonne = list(colonne) if colonne else []
            return

        primo = dati[0]
        # Caso 2: lista di dizionari
        if isinstance(primo, dict):
            cols = colonne if colonne else list(primo.keys())
            self._righe = [{c: r.get(c) for c in cols} for r in dati]
            self._colonne = list(cols)
            return

        # Caso 3: lista di liste/tuple (matrice) — serve 'colonne'
        if isinstance(primo, (list, tuple)):
            if not colonne:
                raise ErroreDante("matrice senza intestazione: passa il parametro 'colonne'")
            cols = list(colonne)
            self._righe = [{cols[i]: r[i] for i in range(len(cols))} for r in dati]
            self._colonne = cols
            return

        raise ErroreDante("formato dati non riconosciuto")

    # ----- proprietà di base ----- #

    @property
    def n_righe(self):
        return len(self._righe)

    @property
    def n_colonne(self):
        return len(self._colonne)

    @property
    def colonne(self):
        return list(self._colonne)

    @property
    def forma(self):
        return (self.n_righe, self.n_colonne)

    def __len__(self):
        return self.n_righe

    def __iter__(self):
        return iter(self._righe)

    # ----- accesso ----- #

    def riga(self, i):
        if not (-self.n_righe <= i < self.n_righe):
            raise ErroreDante(f"riga {i} fuori dai limiti (0..{self.n_righe - 1})")
        return dict(self._righe[i])

    def colonna(self, nome):
        if nome not in self._colonne:
            raise ErroreDante(f"colonna '{nome}' non esiste. Disponibili: {self._colonne}")
        return [r[nome] for r in self._righe]

    def righe(self):
        """Restituisce tutte le righe come lista di dizionari."""
        return [dict(r) for r in self._righe]

    def prime(self, n=5):
        """Prime n righe come nuovo DataFrame."""
        return DataFrame(self._righe[:n], colonne=self._colonne)

    def ultime(self, n=5):
        """Ultime n righe come nuovo DataFrame."""
        return DataFrame(self._righe[-n:], colonne=self._colonne)

    # ----- trasformazioni (restituiscono nuovo DataFrame) ----- #

    def seleziona(self, *colonne):
        cols = list(colonne)
        for c in cols:
            if c not in self._colonne:
                raise ErroreDante(f"colonna '{c}' non esiste")
        nuove = [{c: r[c] for c in cols} for r in self._righe]
        return DataFrame(nuove, colonne=cols)

    def filtra(self, predicato):
        """Mantiene solo le righe per cui predicato(riga) è vero."""
        if not _e_funzione(predicato):
            raise ErroreDante("filtra() richiede una funzione")
        nuove = [dict(r) for r in self._righe if _chiama(predicato, r)]
        return DataFrame(nuove, colonne=self._colonne)

    def mappa_colonna(self, nome, funzione):
        """Applica funzione a ciascun valore della colonna 'nome'."""
        if nome not in self._colonne:
            raise ErroreDante(f"colonna '{nome}' non esiste")
        if not _e_funzione(funzione):
            raise ErroreDante("mappa_colonna() richiede una funzione")
        nuove = []
        for r in self._righe:
            nuova = dict(r)
            nuova[nome] = _chiama(funzione, r[nome])
            nuove.append(nuova)
        return DataFrame(nuove, colonne=self._colonne)

    def aggiungi_colonna(self, nome, valori_o_funzione):
        """Aggiunge una colonna. Se è funzione, viene applicata a ogni riga."""
        if nome in self._colonne:
            raise ErroreDante(f"colonna '{nome}' esiste già")
        nuove_cols = self._colonne + [nome]
        if _e_funzione(valori_o_funzione):
            nuove = [{**r, nome: _chiama(valori_o_funzione, r)} for r in self._righe]
        else:
            valori = list(valori_o_funzione)
            if len(valori) != self.n_righe:
                raise ErroreDante(
                    f"servono {self.n_righe} valori, ricevuti {len(valori)}"
                )
            nuove = [{**r, nome: v} for r, v in zip(self._righe, valori)]
        return DataFrame(nuove, colonne=nuove_cols)

    def rinomina(self, vecchio, nuovo):
        if vecchio not in self._colonne:
            raise ErroreDante(f"colonna '{vecchio}' non esiste")
        if nuovo in self._colonne and nuovo != vecchio:
            raise ErroreDante(f"colonna '{nuovo}' esiste già")
        cols = [nuovo if c == vecchio else c for c in self._colonne]
        nuove = []
        for r in self._righe:
            nuova = {(nuovo if k == vecchio else k): v for k, v in r.items()}
            nuove.append(nuova)
        return DataFrame(nuove, colonne=cols)

    def elimina_colonna(self, nome):
        if nome not in self._colonne:
            raise ErroreDante(f"colonna '{nome}' non esiste")
        cols = [c for c in self._colonne if c != nome]
        nuove = [{c: r[c] for c in cols} for r in self._righe]
        return DataFrame(nuove, colonne=cols)

    def ordina_per(self, colonna, decrescente=False):
        if colonna not in self._colonne:
            raise ErroreDante(f"colonna '{colonna}' non esiste")
        # None va in coda per evitare errori di confronto
        def _chiave(r):
            v = r[colonna]
            return (v is None, v)
        nuove = sorted(self._righe, key=_chiave, reverse=bool(decrescente))
        return DataFrame(nuove, colonne=self._colonne)

    # ----- aggregazione ----- #

    _OP_AGGREGA = {
        "somma":   lambda v: sum(_solo_numerici(v)),
        "media":   lambda v: _stats.fmean(_solo_numerici(v)),
        "mediana": lambda v: _stats.median(_solo_numerici(v)),
        "min":     lambda v: min(_solo_non_nulli(v)),
        "max":     lambda v: max(_solo_non_nulli(v)),
        "conta":   lambda v: sum(1 for x in v if x is not None),
        "unici":   lambda v: len(set(_solo_non_nulli(v))),
    }

    def aggrega(self, colonna, operazione):
        """Calcola un valore aggregato su una colonna.

        Operazioni: "somma", "media", "mediana", "min", "max", "conta", "unici".
        """
        if colonna not in self._colonne:
            raise ErroreDante(f"colonna '{colonna}' non esiste")
        if operazione not in self._OP_AGGREGA:
            raise ErroreDante(
                f"operazione '{operazione}' non valida. "
                f"Disponibili: {sorted(self._OP_AGGREGA.keys())}"
            )
        valori = self.colonna(colonna)
        try:
            return self._OP_AGGREGA[operazione](valori)
        except (ValueError, _stats.StatisticsError) as e:
            raise ErroreDante(f"aggrega('{colonna}', '{operazione}'): {e}")

    def raggruppa_per(self, colonna):
        """Raggruppa le righe per il valore di 'colonna'. Restituisce un GruppoDataFrame."""
        if colonna not in self._colonne:
            raise ErroreDante(f"colonna '{colonna}' non esiste")
        gruppi = {}
        for r in self._righe:
            chiave = r[colonna]
            gruppi.setdefault(chiave, []).append(dict(r))
        return GruppoDataFrame(colonna, gruppi, self._colonne)

    # ----- statistiche descrittive ----- #

    def descrivi(self):
        """Statistiche descrittive (conta/media/min/max/dev_std) per colonne numeriche."""
        risultato = []
        for c in self._colonne:
            valori = _solo_numerici(self.colonna(c))
            if not valori:
                continue
            riga = {
                "colonna":  c,
                "conta":    len(valori),
                "media":    _stats.fmean(valori),
                "min":      min(valori),
                "max":      max(valori),
                "dev_std":  _stats.pstdev(valori) if len(valori) > 1 else 0.0,
            }
            risultato.append(riga)
        return DataFrame(risultato, colonne=["colonna", "conta", "media", "min", "max", "dev_std"])

    # ----- conversioni ----- #

    def a_lista_dizionari(self):
        return [dict(r) for r in self._righe]

    def a_dizionario_liste(self):
        return {c: self.colonna(c) for c in self._colonne}

    # ----- output ----- #

    def __repr__(self):
        if not self._righe:
            return f"DataFrame vuoto (colonne: {self._colonne})"
        # Calcola larghezza per ogni colonna
        larghezze = {c: len(str(c)) for c in self._colonne}
        for r in self._righe[:50]:  # max 50 righe nel repr
            for c in self._colonne:
                larghezze[c] = max(larghezze[c], len(str(r[c])))
        # Costruisci riga per riga
        sep = "-+-".join("-" * larghezze[c] for c in self._colonne)
        intestazione = " | ".join(str(c).ljust(larghezze[c]) for c in self._colonne)
        linee = [intestazione, sep]
        for r in self._righe[:50]:
            linee.append(" | ".join(str(r[c]).ljust(larghezze[c]) for c in self._colonne))
        if self.n_righe > 50:
            linee.append(f"... ({self.n_righe - 50} righe omesse)")
        linee.append(f"[{self.n_righe} righe x {self.n_colonne} colonne]")
        return "\n".join(linee)


# ------------------------------------------------------------------ #
#  GruppoDataFrame (risultato di raggruppa_per)                       #
# ------------------------------------------------------------------ #

class GruppoDataFrame:
    """Risultato di df.raggruppa_per(colonna). Permette aggregazione per gruppo."""

    def __init__(self, chiave, gruppi, colonne_originali):
        self._chiave = chiave
        self._gruppi = gruppi  # dict: valore_chiave → list[dict riga]
        self._colonne = colonne_originali

    @property
    def chiave(self):
        return self._chiave

    @property
    def gruppi(self):
        """Lista dei valori distinti della colonna di raggruppamento."""
        return list(self._gruppi.keys())

    def conta(self):
        """Restituisce un DataFrame con il conteggio per ogni gruppo."""
        righe = [{self._chiave: k, "conta": len(v)} for k, v in self._gruppi.items()]
        return DataFrame(righe, colonne=[self._chiave, "conta"])

    def aggrega(self, colonna, operazione):
        """Aggrega 'colonna' per ogni gruppo. Restituisce un DataFrame.

        Operazioni: vedi DataFrame.aggrega.
        """
        if colonna not in self._colonne:
            raise ErroreDante(f"colonna '{colonna}' non esiste")
        if operazione not in DataFrame._OP_AGGREGA:
            raise ErroreDante(
                f"operazione '{operazione}' non valida. "
                f"Disponibili: {sorted(DataFrame._OP_AGGREGA.keys())}"
            )
        op = DataFrame._OP_AGGREGA[operazione]
        nome_colonna_risultato = f"{colonna}_{operazione}"
        righe = []
        for k, gruppo in self._gruppi.items():
            valori = [r[colonna] for r in gruppo]
            try:
                risultato = op(valori)
            except (ValueError, _stats.StatisticsError):
                risultato = None
            righe.append({self._chiave: k, nome_colonna_risultato: risultato})
        return DataFrame(righe, colonne=[self._chiave, nome_colonna_risultato])


# ------------------------------------------------------------------ #
#  Utilità interne                                                    #
# ------------------------------------------------------------------ #

def _solo_numerici(valori):
    return [v for v in valori if isinstance(v, (int, float)) and not isinstance(v, bool)]


def _solo_non_nulli(valori):
    return [v for v in valori if v is not None]


# ------------------------------------------------------------------ #
#  Costruttori di alto livello                                        #
# ------------------------------------------------------------------ #

def _da_csv(percorso, separatore=",", codifica="utf-8"):
    """Legge un CSV e restituisce un DataFrame. Le colonne sono inferite
    dall'intestazione. I valori numerici vengono convertiti automaticamente."""
    try:
        with open(percorso, "r", encoding=codifica, newline="") as f:
            lettore = _csv.DictReader(f, delimiter=separatore)
            righe = []
            for r in lettore:
                riga_convertita = {}
                for k, v in r.items():
                    riga_convertita[k] = _converti_valore(v)
                righe.append(riga_convertita)
            return DataFrame(righe)
    except FileNotFoundError:
        raise ErroreDante(f"file non trovato: '{percorso}'")
    except OSError as e:
        raise ErroreDante(f"errore lettura CSV '{percorso}': {e}")


def _converti_valore(s):
    """Tenta di convertire una stringa in int o float, altrimenti la lascia stringa."""
    if s == "" or s is None:
        return None
    # Provo intero
    try:
        return int(s)
    except (ValueError, TypeError):
        pass
    # Provo decimale
    try:
        return float(s)
    except (ValueError, TypeError):
        pass
    return s


# ------------------------------------------------------------------ #
#  Modulo                                                             #
# ------------------------------------------------------------------ #

def crea_modulo(interprete) -> ModuloDante:
    """Crea il sottopacchetto 'dati.dataframe'."""
    global _INTERPRETE
    _INTERPRETE = interprete
    attributi = {
        "DataFrame":        DataFrame,
        "GruppoDataFrame":  GruppoDataFrame,
        "da_csv":           _da_csv,
    }
    return ModuloDante(nome="dati.dataframe", attributi=attributi)
