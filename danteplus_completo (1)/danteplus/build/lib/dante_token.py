# dante_token.py — Definizione dei Token per Dante+
# Ogni token rappresenta un'unità lessicale del linguaggio

from enum import Enum, auto

class TipoToken(Enum):
    # Letterali
    NUMERO_INTERO   = auto()
    NUMERO_DECIMALE = auto()
    TESTO           = auto()
    VERO            = auto()
    FALSO           = auto()
    NULLA           = auto()

    # Identificatori e parole chiave
    IDENTIFICATORE  = auto()

    # Parole chiave del linguaggio
    VARIABILE       = auto()
    STAMPA          = auto()
    SE              = auto()
    ALLORA          = auto()
    ALTRIMENTI      = auto()
    ALTRIMENTI_SE   = auto()
    FINE            = auto()
    PER             = auto()
    DA              = auto()
    A               = auto()
    PASSO           = auto()
    MENTRE          = auto()
    FUNZIONE        = auto()
    RITORNA         = auto()
    CLASSE          = auto()
    NUOVO           = auto()
    SE_STESSO       = auto()
    EREDITA         = auto()
    PROVA           = auto()
    CATTURA         = auto()
    INFINE          = auto()
    LANCIA          = auto()
    IMPORTA         = auto()
    DA_MODULO       = auto()
    COME            = auto()
    INTERROMPI      = auto()
    CONTINUA        = auto()
    ELIMINA         = auto()
    IN              = auto()
    NON_IN          = auto()
    E_ISTANZA       = auto()

    # Operatori aritmetici
    PIU             = auto()
    MENO            = auto()
    MOLTIPLICA      = auto()
    DIVIDI          = auto()
    MODULO          = auto()
    POTENZA         = auto()
    DIVIDI_INTERO   = auto()

    # Operatori di confronto
    UGUALE          = auto()
    DIVERSO         = auto()
    MINORE          = auto()
    MAGGIORE        = auto()
    MINORE_UGUALE   = auto()
    MAGGIORE_UGUALE = auto()

    # Operatori logici
    E               = auto()
    O               = auto()
    NON             = auto()

    # Operatori di assegnazione
    ASSEGNA         = auto()
    PIU_UGUALE      = auto()
    MENO_UGUALE     = auto()
    MOLTIPLICA_UGUALE = auto()
    DIVIDI_UGUALE   = auto()

    # Punteggiatura
    PARENTESI_APERTA  = auto()
    PARENTESI_CHIUSA  = auto()
    QUADRA_APERTA     = auto()
    QUADRA_CHIUSA     = auto()
    GRAFFA_APERTA     = auto()
    GRAFFA_CHIUSA     = auto()
    VIRGOLA           = auto()
    PUNTO             = auto()
    DUE_PUNTI         = auto()
    PUNTO_VIRGOLA     = auto()
    FRECCIA           = auto()

    # Nuovi token v1.1
    FSTRING           = auto()   # f"testo {espressione}"
    ASSERISCI         = auto()   # asserisci condizione

    # Speciali
    NUOVA_RIGA        = auto()
    FINE_FILE         = auto()
    COMMENTO          = auto()


class Token:
    """Rappresenta un singolo token con tipo, valore e posizione."""

    def __init__(self, tipo: TipoToken, valore, riga: int, colonna: int):
        self.tipo    = tipo
        self.valore  = valore
        self.riga    = riga
        self.colonna = colonna

    def __repr__(self):
        return f"Token({self.tipo.name}, {self.valore!r}, riga={self.riga})"


# Mappa delle parole chiave italiane → TipoToken
PAROLE_CHIAVE: dict[str, TipoToken] = {
    "variabile":    TipoToken.VARIABILE,
    "stampa":       TipoToken.STAMPA,
    "se":           TipoToken.SE,
    "allora":       TipoToken.ALLORA,
    "altrimenti":   TipoToken.ALTRIMENTI,
    "altrimentise": TipoToken.ALTRIMENTI_SE,
    "fine":         TipoToken.FINE,
    "per":          TipoToken.PER,
    "da":           TipoToken.DA,
    "a":            TipoToken.A,
    "passo":        TipoToken.PASSO,
    "mentre":       TipoToken.MENTRE,
    "funzione":     TipoToken.FUNZIONE,
    "ritorna":      TipoToken.RITORNA,
    "classe":       TipoToken.CLASSE,
    "nuovo":        TipoToken.NUOVO,
    "sestesso":     TipoToken.SE_STESSO,
    "eredita":      TipoToken.EREDITA,
    "prova":        TipoToken.PROVA,
    "cattura":      TipoToken.CATTURA,
    "infine":       TipoToken.INFINE,
    "lancia":       TipoToken.LANCIA,
    "importa":      TipoToken.IMPORTA,
    "da_modulo":    TipoToken.DA_MODULO,
    "come":         TipoToken.COME,
    "interrompi":   TipoToken.INTERROMPI,
    "continua":     TipoToken.CONTINUA,
    "elimina":      TipoToken.ELIMINA,
    "in":           TipoToken.IN,
    "non_in":       TipoToken.NON_IN,
    "e_istanza":    TipoToken.E_ISTANZA,
    "asserisci":    TipoToken.ASSERISCI,
    "vero":         TipoToken.VERO,
    "falso":        TipoToken.FALSO,
    "nulla":        TipoToken.NULLA,
    "e":            TipoToken.E,
    "o":            TipoToken.O,
    "non":          TipoToken.NON,
}
