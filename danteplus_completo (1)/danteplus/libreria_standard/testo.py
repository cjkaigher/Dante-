# libreria_standard/testo.py — Modulo 'testo' per Dante+
# Fornisce funzioni avanzate per la manipolazione delle stringhe

import re
import unicodedata
import textwrap
from dante_interprete import ModuloDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'testo'."""

    attributi = {
        # Trasformazioni di base
        "maiuscolo":         str.upper,
        "minuscolo":         str.lower,
        "capitalizza":       str.capitalize,
        "titolo":            str.title,
        "inverti":           lambda s: s[::-1],
        "taglia":            lambda s, c=None: s.strip(c),
        "taglia_sx":         lambda s, c=None: s.lstrip(c),
        "taglia_dx":         lambda s, c=None: s.rstrip(c),

        # Ricerca e sostituzione
        "sostituisci":       lambda s, v, n, cnt=-1: s.replace(v, n, cnt),
        "trova":             lambda s, sub, inizio=0: s.find(sub, inizio),
        "trova_tutto":       lambda s, pattern: re.findall(pattern, s),
        "corrisponde":       lambda s, pattern: bool(re.match(pattern, s)),
        "cerca":             lambda s, pattern: bool(re.search(pattern, s)),
        "sostituisci_regex": lambda s, pattern, repl: re.sub(pattern, repl, s),
        "dividi_regex":      lambda s, pattern: re.split(pattern, s),

        # Divisione e unione
        "dividi":            lambda s, sep=None, n=-1: s.split(sep, n),
        "dividi_righe":      lambda s: s.splitlines(),
        "unisci":            lambda sep, lst: sep.join(str(x) for x in lst),

        # Formattazione
        "formato":           lambda tmpl, *a, **kw: tmpl.format(*a, **kw),
        "allinea_sx":        lambda s, w, c=" ": s.ljust(w, c),
        "allinea_dx":        lambda s, w, c=" ": s.rjust(w, c),
        "centra":            lambda s, w, c=" ": s.center(w, c),
        "riempi_zeri":       lambda s, w: s.zfill(w),
        "a_capo":            lambda s, w=70: textwrap.wrap(s, w),
        "indenta":           lambda s, p="    ": textwrap.indent(s, p),

        # Verifica
        "e_vuoto":           lambda s: len(s.strip()) == 0,
        "e_numero":          str.isdigit,
        "e_lettere":         str.isalpha,
        "e_alfanumerico":    str.isalnum,
        "e_maiuscolo":       str.isupper,
        "e_minuscolo":       str.islower,
        "inizia_con":        lambda s, p: s.startswith(p),
        "finisce_con":       lambda s, sf: s.endswith(sf),
        "contiene":          lambda s, sub: sub in s,

        # Conteggio
        "lunghezza":         len,
        "conta":             lambda s, sub: s.count(sub),
        "conta_parole":      lambda s: len(s.split()),
        "conta_righe":       lambda s: len(s.splitlines()),

        # Codifica
        "a_bytes":           lambda s, enc="utf-8": s.encode(enc),
        "da_bytes":          lambda b, enc="utf-8": b.decode(enc),
        "normalizza":        lambda s, forma="NFC": unicodedata.normalize(forma, s),
        "rimuovi_accenti":   _rimuovi_accenti,

        # Utilità
        "ripeti":            lambda s, n: s * n,
        "inverti_parole":    lambda s: " ".join(s.split()[::-1]),
        "palindromo":        lambda s: s == s[::-1],
        "anagramma":         lambda s1, s2: sorted(s1.lower()) == sorted(s2.lower()),
        "a_lista_caratteri": list,
        "da_lista":          lambda lst: "".join(str(c) for c in lst),
        "numero_a_romano":   _numero_a_romano,
        "romano_a_numero":   _romano_a_numero,
        "a_binario":         lambda n: bin(int(n))[2:],
        "a_esadecimale":     lambda n: hex(int(n))[2:],
        "da_binario":        lambda s: int(s, 2),
        "da_esadecimale":    lambda s: int(s, 16),
    }

    return ModuloDante(nome="testo", attributi=attributi)


def _rimuovi_accenti(s: str) -> str:
    """Rimuove gli accenti da una stringa."""
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )


def _numero_a_romano(n: int) -> str:
    """Converte un numero intero in numeri romani."""
    if not 1 <= n <= 3999:
        return str(n)
    valori = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"),  (90, "XC"),  (50, "L"),  (40, "XL"),
        (10, "X"),   (9, "IX"),   (5, "V"),   (4, "IV"), (1, "I")
    ]
    risultato = ""
    for valore, simbolo in valori:
        while n >= valore:
            risultato += simbolo
            n -= valore
    return risultato


def _romano_a_numero(s: str) -> int:
    """Converte numeri romani in intero."""
    mappa = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    s = s.upper()
    risultato = 0
    for i in range(len(s)):
        if i + 1 < len(s) and mappa.get(s[i], 0) < mappa.get(s[i + 1], 0):
            risultato -= mappa.get(s[i], 0)
        else:
            risultato += mappa.get(s[i], 0)
    return risultato
