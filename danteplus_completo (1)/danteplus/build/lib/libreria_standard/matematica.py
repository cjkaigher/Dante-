# libreria_standard/matematica.py — Modulo 'matematica' per Dante+
# Fornisce funzioni e costanti matematiche in italiano

import math
import random
import statistics
from dante_interprete import ModuloDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'matematica'."""

    attributi = {
        # Costanti
        "pi":           math.pi,
        "e":            math.e,
        "infinito":     math.inf,
        "nan":          math.nan,
        "tau":          math.tau,

        # Funzioni di base
        "radice":       math.sqrt,
        "potenza":      lambda b, e: b ** e,
        "valore_assoluto": abs,
        "arrotonda":    round,
        "pavimento":    math.floor,
        "soffitto":     math.ceil,
        "tronca":       math.trunc,
        "segno":        lambda x: 1 if x > 0 else (-1 if x < 0 else 0),
        "massimo":      lambda *a: max(*a) if len(a) > 1 else max(a[0]),
        "minimo":       lambda *a: min(*a) if len(a) > 1 else min(a[0]),
        "somma":        sum,
        "prodotto":     math.prod,
        "mcd":          math.gcd,
        "mcm":          lambda a, b: abs(a * b) // math.gcd(a, b) if a and b else 0,
        "fattoriale":   math.factorial,
        "combinazioni": math.comb,
        "permutazioni": math.perm,

        # Trigonometria
        "seno":         math.sin,
        "coseno":       math.cos,
        "tangente":     math.tan,
        "arcoseno":     math.asin,
        "arcocoseno":   math.acos,
        "arcotangente": math.atan,
        "arcotangente2":math.atan2,
        "gradi":        math.degrees,
        "radianti":     math.radians,

        # Funzioni iperboliche
        "seno_iperbolico":    math.sinh,
        "coseno_iperbolico":  math.cosh,
        "tangente_iperbolica":math.tanh,

        # Logaritmi ed esponenziali
        "logaritmo":    lambda x, base=math.e: math.log(x, base),
        "logaritmo10":  math.log10,
        "logaritmo2":   math.log2,
        "esponenziale": math.exp,

        # Numeri casuali
        "casuale":          random.random,
        "intero_casuale":   random.randint,
        "decimale_casuale": lambda a, b: random.uniform(a, b),
        "scelta_casuale":   random.choice,
        "mescola":          lambda lst: (random.shuffle(lst), lst)[1],
        "campiona":         random.sample,
        "seme_casuale":     random.seed,

        # Statistiche
        "media":            statistics.mean,
        "mediana":          statistics.median,
        "moda":             statistics.mode,
        "varianza":         statistics.variance,
        "deviazione_standard": statistics.stdev,

        # Verifica
        "e_finito":     math.isfinite,
        "e_infinito":   math.isinf,
        "e_nan":        math.isnan,
        "e_intero":     lambda x: isinstance(x, int) or (isinstance(x, float) and x.is_integer()),
        "e_primo":      _e_primo,
        "divisori":     _divisori,
        "numeri_primi": _numeri_primi,
    }

    return ModuloDante(nome="matematica", attributi=attributi)


def _e_primo(n: int) -> bool:
    """Verifica se un numero è primo."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(math.sqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True


def _divisori(n: int) -> list:
    """Restituisce la lista dei divisori di n."""
    return [i for i in range(1, abs(n) + 1) if n % i == 0]


def _numeri_primi(limite: int) -> list:
    """Restituisce la lista dei numeri primi fino al limite (Crivello di Eratostene)."""
    if limite < 2:
        return []
    crivello = [True] * (limite + 1)
    crivello[0] = crivello[1] = False
    for i in range(2, int(math.sqrt(limite)) + 1):
        if crivello[i]:
            for j in range(i * i, limite + 1, i):
                crivello[j] = False
    return [i for i in range(2, limite + 1) if crivello[i]]
