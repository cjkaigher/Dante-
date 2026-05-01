# libreria_standard/file.py — Modulo 'file' per Dante+
# Fornisce funzioni per la lettura, scrittura e gestione dei file

import os
import shutil
import json
import csv
import glob as _glob
from dante_interprete import ModuloDante, ErroreDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'file'."""

    attributi = {
        # Lettura
        "leggi":            _leggi,
        "leggi_righe":      _leggi_righe,
        "leggi_binario":    lambda percorso: open(percorso, "rb").read(),

        # Scrittura
        "scrivi":           _scrivi,
        "aggiungi":         _aggiungi,
        "scrivi_righe":     _scrivi_righe,
        "scrivi_binario":   lambda percorso, dati: open(percorso, "wb").write(dati),

        # JSON
        "leggi_json":       _leggi_json,
        "scrivi_json":      _scrivi_json,

        # CSV
        "leggi_csv":        _leggi_csv,
        "scrivi_csv":       _scrivi_csv,

        # Informazioni
        "esiste":           os.path.exists,
        "e_file":           os.path.isfile,
        "e_cartella":       os.path.isdir,
        "dimensione":       lambda p: os.path.getsize(p) if os.path.exists(p) else 0,
        "nome":             os.path.basename,
        "cartella":         os.path.dirname,
        "estensione":       lambda p: os.path.splitext(p)[1],
        "nome_senza_estensione": lambda p: os.path.splitext(os.path.basename(p))[0],
        "percorso_assoluto":os.path.abspath,
        "unisci_percorso":  os.path.join,

        # Gestione file e cartelle
        "copia":            shutil.copy2,
        "sposta":           shutil.move,
        "elimina":          _elimina,
        "rinomina":         os.rename,
        "crea_cartella":    lambda p: os.makedirs(p, exist_ok=True),
        "elimina_cartella": lambda p: shutil.rmtree(p),
        "lista_file":       lambda p=".": os.listdir(p),
        "lista_file_glob":  lambda pattern: _glob.glob(pattern),
        "cartella_corrente":os.getcwd,
        "cambia_cartella":  os.chdir,
        "cartella_home":    os.path.expanduser,

        # Percorsi speciali
        "temp":             _file_temp,
        "separatore":       os.sep,
    }

    return ModuloDante(nome="file", attributi=attributi)


def _leggi(percorso: str, codifica: str = "utf-8") -> str:
    """Legge il contenuto di un file di testo."""
    try:
        with open(percorso, "r", encoding=codifica) as f:
            return f.read()
    except FileNotFoundError:
        raise ErroreDante(f"file '{percorso}' non trovato")
    except PermissionError:
        raise ErroreDante(f"permesso negato per il file '{percorso}'")


def _leggi_righe(percorso: str, codifica: str = "utf-8") -> list:
    """Legge le righe di un file di testo come lista."""
    try:
        with open(percorso, "r", encoding=codifica) as f:
            return [riga.rstrip("\n") for riga in f.readlines()]
    except FileNotFoundError:
        raise ErroreDante(f"file '{percorso}' non trovato")


def _scrivi(percorso: str, contenuto: str, codifica: str = "utf-8"):
    """Scrive (o sovrascrive) un file di testo."""
    with open(percorso, "w", encoding=codifica) as f:
        f.write(str(contenuto))


def _aggiungi(percorso: str, contenuto: str, codifica: str = "utf-8"):
    """Aggiunge contenuto in fondo a un file di testo."""
    with open(percorso, "a", encoding=codifica) as f:
        f.write(str(contenuto))


def _scrivi_righe(percorso: str, righe: list, codifica: str = "utf-8"):
    """Scrive una lista di righe in un file."""
    with open(percorso, "w", encoding=codifica) as f:
        f.write("\n".join(str(r) for r in righe))


def _leggi_json(percorso: str) -> dict:
    """Legge un file JSON e lo restituisce come dizionario."""
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise ErroreDante(f"file JSON '{percorso}' non trovato")
    except json.JSONDecodeError as e:
        raise ErroreDante(f"errore nel formato JSON: {e}")


def _scrivi_json(percorso: str, dati, indentazione: int = 2):
    """Scrive dati in formato JSON su file."""
    with open(percorso, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=indentazione)


def _leggi_csv(percorso: str, separatore: str = ",", intestazione: bool = True) -> list:
    """Legge un file CSV e lo restituisce come lista di dizionari o liste."""
    try:
        with open(percorso, "r", encoding="utf-8", newline="") as f:
            if intestazione:
                lettore = csv.DictReader(f, delimiter=separatore)
                return [dict(riga) for riga in lettore]
            else:
                lettore = csv.reader(f, delimiter=separatore)
                return [list(riga) for riga in lettore]
    except FileNotFoundError:
        raise ErroreDante(f"file CSV '{percorso}' non trovato")


def _scrivi_csv(percorso: str, dati: list, separatore: str = ","):
    """Scrive dati in formato CSV su file."""
    if not dati:
        return
    with open(percorso, "w", encoding="utf-8", newline="") as f:
        if isinstance(dati[0], dict):
            campi = list(dati[0].keys())
            scrittore = csv.DictWriter(f, fieldnames=campi, delimiter=separatore)
            scrittore.writeheader()
            scrittore.writerows(dati)
        else:
            scrittore = csv.writer(f, delimiter=separatore)
            scrittore.writerows(dati)


def _elimina(percorso: str):
    """Elimina un file o una cartella."""
    if os.path.isfile(percorso):
        os.remove(percorso)
    elif os.path.isdir(percorso):
        shutil.rmtree(percorso)
    else:
        raise ErroreDante(f"'{percorso}' non trovato")


def _file_temp(suffisso: str = ".tmp") -> str:
    """Crea un file temporaneo e restituisce il percorso."""
    import tempfile
    fd, percorso = tempfile.mkstemp(suffix=suffisso)
    os.close(fd)
    return percorso
