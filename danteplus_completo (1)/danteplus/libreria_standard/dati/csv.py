# libreria_standard/dati/csv.py — Sottopacchetto 'dati.csv' per Dante+
# Lettura e scrittura di file CSV usando solo la libreria standard di Python.

import csv as _csv
from dante_interprete import ModuloDante, ErroreDante


def _leggi(percorso, separatore=",", con_intestazione=True, codifica="utf-8"):
    """Legge un file CSV. Se con_intestazione=True restituisce una lista di
    dizionari (chiave = nome colonna). Altrimenti restituisce una lista di liste."""
    try:
        with open(percorso, "r", encoding=codifica, newline="") as f:
            if con_intestazione:
                lettore = _csv.DictReader(f, delimiter=separatore)
                return [dict(riga) for riga in lettore]
            lettore = _csv.reader(f, delimiter=separatore)
            return [list(riga) for riga in lettore]
    except FileNotFoundError:
        raise ErroreDante(f"file non trovato: '{percorso}'")
    except OSError as e:
        raise ErroreDante(f"errore lettura CSV '{percorso}': {e}")


def _scrivi(percorso, righe, separatore=",", intestazione=None, codifica="utf-8"):
    """Scrive righe (liste o dizionari) in un file CSV.
    Se 'intestazione' è data e righe sono dizionari, usa quell'ordine di colonne."""
    if not righe:
        # File vuoto valido — scrivi solo intestazione se presente
        with open(percorso, "w", encoding=codifica, newline="") as f:
            if intestazione:
                _csv.writer(f, delimiter=separatore).writerow(intestazione)
        return

    try:
        with open(percorso, "w", encoding=codifica, newline="") as f:
            if isinstance(righe[0], dict):
                campi = intestazione or list(righe[0].keys())
                scrittore = _csv.DictWriter(f, fieldnames=campi, delimiter=separatore)
                scrittore.writeheader()
                scrittore.writerows(righe)
            else:
                scrittore = _csv.writer(f, delimiter=separatore)
                if intestazione:
                    scrittore.writerow(intestazione)
                scrittore.writerows(righe)
    except OSError as e:
        raise ErroreDante(f"errore scrittura CSV '{percorso}': {e}")


def crea_modulo(interprete) -> ModuloDante:
    """Crea il sottopacchetto 'dati.csv'."""
    attributi = {
        "leggi":   _leggi,
        "scrivi":  _scrivi,
    }
    return ModuloDante(nome="dati.csv", attributi=attributi)
