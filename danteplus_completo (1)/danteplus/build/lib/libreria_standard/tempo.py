# libreria_standard/tempo.py — Modulo 'tempo' per Dante+
# Fornisce funzioni per la gestione del tempo e delle date

import time
import datetime
from dante_interprete import ModuloDante, ErroreDante, IstanzaDante, ClasseDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'tempo'."""

    attributi = {
        # Tempo corrente
        "ora_corrente":     lambda: time.time(),
        "adesso":           _adesso,
        "oggi":             lambda: datetime.date.today().isoformat(),
        "data_ora":         lambda: datetime.datetime.now().isoformat(),

        # Pausa
        "aspetta":          time.sleep,
        "pausa":            time.sleep,

        # Formattazione
        "formato_data":     lambda fmt="%d/%m/%Y": datetime.datetime.now().strftime(fmt),
        "formato_ora":      lambda fmt="%H:%M:%S": datetime.datetime.now().strftime(fmt),
        "formatta":         lambda dt, fmt: dt.strftime(fmt),
        "analizza_data":    lambda s, fmt="%d/%m/%Y": datetime.datetime.strptime(s, fmt),

        # Componenti della data
        "anno":             lambda: datetime.datetime.now().year,
        "mese":             lambda: datetime.datetime.now().month,
        "giorno":           lambda: datetime.datetime.now().day,
        "ora":              lambda: datetime.datetime.now().hour,
        "minuto":           lambda: datetime.datetime.now().minute,
        "secondo":          lambda: datetime.datetime.now().second,
        "giorno_settimana": lambda: datetime.datetime.now().weekday(),
        "nome_giorno":      _nome_giorno,
        "nome_mese":        _nome_mese,

        # Calcoli
        "differenza_giorni": lambda d1, d2: abs((d2 - d1).days),
        "aggiungi_giorni":   lambda d, n: d + datetime.timedelta(days=n),
        "aggiungi_ore":      lambda d, n: d + datetime.timedelta(hours=n),
        "aggiungi_minuti":   lambda d, n: d + datetime.timedelta(minutes=n),
        "inizio_settimana":  lambda: (datetime.datetime.now() - datetime.timedelta(days=datetime.datetime.now().weekday())).date(),
        "fine_settimana":    lambda: (datetime.datetime.now() + datetime.timedelta(days=6 - datetime.datetime.now().weekday())).date(),

        # Misurazione prestazioni
        "cronometro_avvia":  lambda: time.perf_counter(),
        "cronometro_ferma":  lambda inizio: time.perf_counter() - inizio,

        # Costanti
        "SECONDI_PER_MINUTO": 60,
        "SECONDI_PER_ORA":    3600,
        "SECONDI_PER_GIORNO": 86400,
        "GIORNI_SETTIMANA":   ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"],
        "MESI":               ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
                               "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"],

        # Timestamp
        "da_timestamp":     datetime.datetime.fromtimestamp,
        "a_timestamp":      lambda dt: dt.timestamp(),
        "timestamp_utc":    lambda: datetime.datetime.utcnow().timestamp(),

        # Verifica
        "e_anno_bisestile": lambda anno: (anno % 4 == 0 and anno % 100 != 0) or (anno % 400 == 0),
        "giorni_nel_mese":  _giorni_nel_mese,
    }

    return ModuloDante(nome="tempo", attributi=attributi)


def _adesso() -> dict:
    """Restituisce la data e ora corrente come dizionario."""
    ora = datetime.datetime.now()
    return {
        "anno":    ora.year,
        "mese":    ora.month,
        "giorno":  ora.day,
        "ora":     ora.hour,
        "minuto":  ora.minute,
        "secondo": ora.second,
        "microsecondo": ora.microsecond,
        "giorno_settimana": ora.weekday(),
    }


def _nome_giorno(numero: int = None) -> str:
    """Restituisce il nome del giorno della settimana (0=Lunedì)."""
    nomi = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]
    if numero is None:
        numero = datetime.datetime.now().weekday()
    return nomi[numero % 7]


def _nome_mese(numero: int = None) -> str:
    """Restituisce il nome del mese (1=Gennaio)."""
    nomi = ["", "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
            "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"]
    if numero is None:
        numero = datetime.datetime.now().month
    return nomi[numero % 13]


def _giorni_nel_mese(mese: int, anno: int = None) -> int:
    """Restituisce il numero di giorni in un mese."""
    import calendar
    if anno is None:
        anno = datetime.datetime.now().year
    return calendar.monthrange(anno, mese)[1]
