# libreria_standard/lista.py — Modulo 'lista' per Dante+
# Fornisce funzioni avanzate per la manipolazione delle liste

import functools
import itertools
from dante_interprete import ModuloDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'lista'."""

    attributi = {
        # Creazione
        "crea":          lambda n, v=None: [v] * n,
        "intervallo":    lambda *a: list(range(*[int(x) for x in a])),
        "ripeti":        lambda elem, n: [elem] * n,
        "da_dizionario": lambda d: list(d.items()),

        # Trasformazione
        "mappa":         lambda f, lst: list(map(f, lst)),
        "filtra":        lambda f, lst: list(filter(f, lst)),
        "riduci":        lambda f, lst, init=None: functools.reduce(f, lst, init) if init is not None else functools.reduce(f, lst),
        "appiattisci":   _appiattisci,
        "zip":           lambda *lsts: list(zip(*lsts)),
        "enumera":       lambda lst, inizio=0: list(enumerate(lst, inizio)),
        "trasponi":      lambda matrice: [list(riga) for riga in zip(*matrice)],
        "raggruppa":     _raggruppa,
        "dividi_in":     lambda lst, n: [lst[i:i+n] for i in range(0, len(lst), n)],
        "scorrevole":    lambda lst, n: [lst[i:i+n] for i in range(len(lst) - n + 1)],

        # Ordinamento e ricerca
        "ordina":        lambda lst, inv=False: sorted(lst, reverse=inv),
        "ordina_per":    lambda lst, chiave, inv=False: sorted(lst, key=chiave, reverse=inv),
        "inverti":       lambda lst: list(reversed(lst)),
        "trova":         lambda lst, v: lst.index(v) if v in lst else -1,
        "trova_tutti":   lambda lst, v: [i for i, x in enumerate(lst) if x == v],
        "contiene":      lambda lst, v: v in lst,
        "conta":         lambda lst, v: lst.count(v),
        "unico":         lambda lst: list(dict.fromkeys(lst)),
        "duplicati":     lambda lst: [x for x in set(lst) if lst.count(x) > 1],

        # Aggregazione
        "somma":         sum,
        "prodotto":      lambda lst: functools.reduce(lambda a, b: a * b, lst, 1),
        "massimo":       max,
        "minimo":        min,
        "media":         lambda lst: sum(lst) / len(lst) if lst else 0,
        "lunghezza":     len,
        "tutti":         all,
        "almeno_uno":    any,
        "nessuno":       lambda lst: not any(lst),

        # Insiemi
        "unione":        lambda a, b: list(set(a) | set(b)),
        "intersezione":  lambda a, b: list(set(a) & set(b)),
        "differenza":    lambda a, b: list(set(a) - set(b)),
        "differenza_simmetrica": lambda a, b: list(set(a) ^ set(b)),
        "sottoinsieme":  lambda a, b: set(a).issubset(set(b)),
        "superinsieme":  lambda a, b: set(a).issuperset(set(b)),

        # Combinatoria
        "permutazioni":  lambda lst, r=None: list(itertools.permutations(lst, r)),
        "combinazioni":  lambda lst, r: list(itertools.combinations(lst, r)),
        "prodotto_cartesiano": lambda *lsts: list(itertools.product(*lsts)),

        # Utilità
        "copia":         lambda lst: lst.copy(),
        "copia_profonda":_copia_profonda,
        "unisci":        lambda *lsts: [elem for lst in lsts for elem in lst],
        "ruota":         lambda lst, n: lst[n:] + lst[:n],
        "primo":         lambda lst: lst[0] if lst else None,
        "ultimo":        lambda lst: lst[-1] if lst else None,
        "resto":         lambda lst: lst[1:] if lst else [],
        "iniziale":      lambda lst: lst[:-1] if lst else [],
        "prendi":        lambda lst, n: lst[:n],
        "salta":         lambda lst, n: lst[n:],
        "a_testo":       lambda lst, sep=", ": sep.join(str(x) for x in lst),
    }

    return ModuloDante(nome="lista", attributi=attributi)


def _appiattisci(lst: list, profondita: int = -1) -> list:
    """Appiattisce una lista annidata."""
    risultato = []
    for elem in lst:
        if isinstance(elem, list) and profondita != 0:
            risultato.extend(_appiattisci(elem, profondita - 1))
        else:
            risultato.append(elem)
    return risultato


def _raggruppa(lst: list, chiave) -> dict:
    """Raggruppa gli elementi di una lista per chiave."""
    gruppi = {}
    for elem in lst:
        k = chiave(elem)
        if k not in gruppi:
            gruppi[k] = []
        gruppi[k].append(elem)
    return gruppi


def _copia_profonda(obj):
    """Crea una copia profonda di un oggetto."""
    import copy
    return copy.deepcopy(obj)
