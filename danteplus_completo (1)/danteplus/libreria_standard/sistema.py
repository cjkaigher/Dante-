# sistema.py — Modulo sistema per Dante+
# Accesso al sistema operativo, variabili d'ambiente, processi e filesystem

import os
import sys
import platform
import subprocess
import shutil

from dante_interprete import ModuloDante, ErroreDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'sistema' per Dante+."""

    attributi = {}

    # ------------------------------------------------------------------ #
    #  Informazioni sul sistema                                            #
    # ------------------------------------------------------------------ #

    def _sistema_operativo():
        """Restituisce il nome del sistema operativo."""
        s = platform.system()
        nomi = {"Windows": "Windows", "Darwin": "macOS", "Linux": "Linux"}
        return nomi.get(s, s)

    def _versione_python():
        """Restituisce la versione di Python."""
        return platform.python_version()

    def _architettura():
        """Restituisce l'architettura del processore."""
        return platform.machine()

    def _nome_computer():
        """Restituisce il nome del computer."""
        return platform.node()

    def _utente():
        """Restituisce il nome dell'utente corrente."""
        return os.environ.get("USER") or os.environ.get("USERNAME") or "sconosciuto"

    # ------------------------------------------------------------------ #
    #  Variabili d'ambiente                                                #
    # ------------------------------------------------------------------ #

    def _variabile_ambiente(nome, default=None):
        """Legge una variabile d'ambiente."""
        return os.environ.get(nome, default)

    def _imposta_variabile_ambiente(nome, valore):
        """Imposta una variabile d'ambiente per il processo corrente."""
        os.environ[nome] = str(valore)

    def _tutte_variabili_ambiente():
        """Restituisce tutte le variabili d'ambiente come dizionario."""
        return dict(os.environ)

    # ------------------------------------------------------------------ #
    #  Filesystem                                                          #
    # ------------------------------------------------------------------ #

    def _cartella_corrente():
        """Restituisce la cartella di lavoro corrente."""
        return os.getcwd()

    def _cambia_cartella(percorso):
        """Cambia la cartella di lavoro corrente."""
        try:
            os.chdir(percorso)
        except FileNotFoundError:
            raise ErroreDante(f"cartella non trovata: '{percorso}'")
        except PermissionError:
            raise ErroreDante(f"permesso negato: '{percorso}'")

    def _cartella_home():
        """Restituisce la cartella home dell'utente."""
        return os.path.expanduser("~")

    def _lista_file(percorso="."):
        """Elenca i file e le cartelle in un percorso."""
        try:
            return os.listdir(percorso)
        except FileNotFoundError:
            raise ErroreDante(f"cartella non trovata: '{percorso}'")

    def _esiste(percorso):
        """Controlla se un file o cartella esiste."""
        return os.path.exists(percorso)

    def _crea_cartella(percorso):
        """Crea una cartella (e tutte le cartelle intermedie)."""
        try:
            os.makedirs(percorso, exist_ok=True)
        except PermissionError:
            raise ErroreDante(f"permesso negato per creare: '{percorso}'")

    def _elimina_file(percorso):
        """Elimina un file."""
        try:
            os.remove(percorso)
        except FileNotFoundError:
            raise ErroreDante(f"file non trovato: '{percorso}'")
        except PermissionError:
            raise ErroreDante(f"permesso negato: '{percorso}'")

    def _elimina_cartella(percorso):
        """Elimina una cartella e tutto il suo contenuto."""
        try:
            shutil.rmtree(percorso)
        except FileNotFoundError:
            raise ErroreDante(f"cartella non trovata: '{percorso}'")

    def _rinomina(vecchio, nuovo):
        """Rinomina un file o cartella."""
        try:
            os.rename(vecchio, nuovo)
        except FileNotFoundError:
            raise ErroreDante(f"file non trovato: '{vecchio}'")

    def _percorso_assoluto(percorso):
        """Restituisce il percorso assoluto."""
        return os.path.abspath(percorso)

    def _unisci_percorso(*parti):
        """Unisce parti di un percorso."""
        return os.path.join(*parti)

    def _dimensione_file(percorso):
        """Restituisce la dimensione di un file in byte."""
        try:
            return os.path.getsize(percorso)
        except FileNotFoundError:
            raise ErroreDante(f"file non trovato: '{percorso}'")

    # ------------------------------------------------------------------ #
    #  Esecuzione di comandi                                               #
    # ------------------------------------------------------------------ #

    def _esegui_comando(comando, cattura_output=False):
        """
        Esegue un comando di sistema.
        Se cattura_output=vero, restituisce l'output come testo.
        Altrimenti stampa direttamente e restituisce il codice di uscita.
        """
        try:
            if cattura_output:
                risultato = subprocess.run(
                    comando, shell=True, capture_output=True, text=True
                )
                return risultato.stdout + risultato.stderr
            else:
                risultato = subprocess.run(comando, shell=True)
                return risultato.returncode
        except Exception as e:
            raise ErroreDante(f"errore nell'esecuzione del comando: {e}")

    def _apri(percorso):
        """Apre un file con l'applicazione predefinita del sistema."""
        try:
            if platform.system() == "Windows":
                os.startfile(percorso)
            elif platform.system() == "Darwin":
                subprocess.run(["open", percorso])
            else:
                subprocess.run(["xdg-open", percorso])
        except Exception as e:
            raise ErroreDante(f"impossibile aprire '{percorso}': {e}")

    # ------------------------------------------------------------------ #
    #  Processo corrente                                                   #
    # ------------------------------------------------------------------ #

    def _pid():
        """Restituisce l'ID del processo corrente."""
        return os.getpid()

    def _esci(codice=0):
        """Termina il programma con il codice di uscita specificato."""
        sys.exit(int(codice))

    def _argomenti():
        """Restituisce gli argomenti passati al programma."""
        return sys.argv[1:] if len(sys.argv) > 1 else []

    # ------------------------------------------------------------------ #
    #  Registrazione nel modulo                                            #
    # ------------------------------------------------------------------ #

    attributi.update({
        # Informazioni sistema
        "sistema_operativo":       _sistema_operativo,
        "versione_python":         _versione_python,
        "architettura":            _architettura,
        "nome_computer":           _nome_computer,
        "utente":                  _utente,

        # Variabili d'ambiente
        "variabile_ambiente":      _variabile_ambiente,
        "imposta_variabile":       _imposta_variabile_ambiente,
        "tutte_variabili":         _tutte_variabili_ambiente,

        # Filesystem
        "cartella_corrente":       _cartella_corrente,
        "cambia_cartella":         _cambia_cartella,
        "cartella_home":           _cartella_home,
        "lista_file":              _lista_file,
        "esiste":                  _esiste,
        "crea_cartella":           _crea_cartella,
        "elimina_file":            _elimina_file,
        "elimina_cartella":        _elimina_cartella,
        "rinomina":                _rinomina,
        "percorso_assoluto":       _percorso_assoluto,
        "unisci_percorso":         _unisci_percorso,
        "dimensione_file":         _dimensione_file,

        # Comandi
        "esegui":                  _esegui_comando,
        "apri":                    _apri,

        # Processo
        "pid":                     _pid,
        "esci":                    _esci,
        "argomenti":               _argomenti,

        # Costanti
        "separatore":              os.sep,
        "separatore_percorso":     os.pathsep,
        "nuova_riga":              os.linesep,
    })

    return ModuloDante(nome="sistema", attributi=attributi)
