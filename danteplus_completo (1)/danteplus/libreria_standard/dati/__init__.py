# libreria_standard/dati/__init__.py — Pacchetto 'dati' per Dante+
# Punto di ingresso per l'analisi e l'elaborazione di dati strutturati.
# I sottopacchetti (csv, json, dataframe) verranno popolati nelle sessioni successive.

from dante_interprete import ModuloDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea il pacchetto 'dati'. Per ora espone solo informazioni di versione."""
    attributi = {
        "versione":  "0.1.0",
        "descrizione": "Pacchetto per l'elaborazione di dati strutturati (CSV, JSON, DataFrame).",
    }
    return ModuloDante(nome="dati", attributi=attributi)
