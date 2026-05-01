# dante_ast.py — Nodi dell'Albero Sintattico Astratto (AST) per Dante+
# Ogni classe rappresenta un costrutto sintattico del linguaggio
# Nota: le classi NON usano ereditarietà da dataclass per evitare
# problemi con l'ordine dei campi con valori di default.

from typing import Any, Optional


# ------------------------------------------------------------------ #
#  Classe base                                                         #
# ------------------------------------------------------------------ #

class NodoAST:
    """Classe base per tutti i nodi dell'AST."""
    def __init__(self, riga: int = 0):
        self.riga = riga


# ------------------------------------------------------------------ #
#  Programma                                                           #
# ------------------------------------------------------------------ #

class Programma(NodoAST):
    def __init__(self, istruzioni: list, riga: int = 0):
        super().__init__(riga)
        self.istruzioni = istruzioni


# ------------------------------------------------------------------ #
#  Istruzioni                                                          #
# ------------------------------------------------------------------ #

class DichiarazioneVariabile(NodoAST):
    def __init__(self, nome: str, valore: Any, riga: int = 0):
        super().__init__(riga)
        self.nome   = nome
        self.valore = valore


class Assegnazione(NodoAST):
    def __init__(self, destinazione: Any, valore: Any, operatore: str = "=", riga: int = 0):
        super().__init__(riga)
        self.destinazione = destinazione
        self.valore       = valore
        self.operatore    = operatore


class IstruzioneStampa(NodoAST):
    def __init__(self, argomenti: list, separatore: Any = None, fine: Any = None, riga: int = 0):
        super().__init__(riga)
        self.argomenti  = argomenti
        self.separatore = separatore
        self.fine       = fine


class IstruzioneSe(NodoAST):
    def __init__(self, condizione: Any, corpo: list, rami_altrim: list, corpo_altrim: list, riga: int = 0):
        super().__init__(riga)
        self.condizione   = condizione
        self.corpo        = corpo
        self.rami_altrim  = rami_altrim
        self.corpo_altrim = corpo_altrim


class CicloPer(NodoAST):
    def __init__(self, variabile: str, inizio: Any, fine_val: Any, passo: Any, corpo: list, riga: int = 0):
        super().__init__(riga)
        self.variabile = variabile
        self.inizio    = inizio
        self.fine_val  = fine_val
        self.passo     = passo
        self.corpo     = corpo


class CicloPerIn(NodoAST):
    def __init__(self, variabile: str, iterabile: Any, corpo: list, riga: int = 0):
        super().__init__(riga)
        self.variabile = variabile
        self.iterabile = iterabile
        self.corpo     = corpo


class CicloMentre(NodoAST):
    def __init__(self, condizione: Any, corpo: list, riga: int = 0):
        super().__init__(riga)
        self.condizione = condizione
        self.corpo      = corpo


class DichiarazioneFunzione(NodoAST):
    def __init__(self, nome: str, parametri: list, corpo: list, decoratori: list = None, riga: int = 0):
        super().__init__(riga)
        self.nome       = nome
        self.parametri  = parametri
        self.corpo      = corpo
        self.decoratori = decoratori or []


class IstruzioneRitorna(NodoAST):
    def __init__(self, valore: Any = None, riga: int = 0):
        super().__init__(riga)
        self.valore = valore


class IstruzioneInterrompi(NodoAST):
    def __init__(self, riga: int = 0):
        super().__init__(riga)


class IstruzioneContinua(NodoAST):
    def __init__(self, riga: int = 0):
        super().__init__(riga)


class DichiarazioneClasse(NodoAST):
    def __init__(self, nome: str, genitore: Optional[str], corpo: list, riga: int = 0):
        super().__init__(riga)
        self.nome     = nome
        self.genitore = genitore
        self.corpo    = corpo


class IstruzioneProva(NodoAST):
    def __init__(self, corpo: list, rami_cattura: list, corpo_infine: list, riga: int = 0):
        super().__init__(riga)
        self.corpo         = corpo
        self.rami_cattura  = rami_cattura
        self.corpo_infine  = corpo_infine


class IstruzioneLancia(NodoAST):
    def __init__(self, errore: Any, riga: int = 0):
        super().__init__(riga)
        self.errore = errore


class IstruzioneImporta(NodoAST):
    def __init__(self, modulo: str, alias: Optional[str] = None, riga: int = 0):
        super().__init__(riga)
        self.modulo = modulo
        self.alias  = alias


class IstruzioneImportaDa(NodoAST):
    def __init__(self, modulo: str, nomi: list, riga: int = 0):
        super().__init__(riga)
        self.modulo = modulo
        self.nomi   = nomi


class IstruzioneElimina(NodoAST):
    def __init__(self, target: Any, riga: int = 0):
        super().__init__(riga)
        self.target = target


class IstruzioneEspressione(NodoAST):
    def __init__(self, espressione: Any, riga: int = 0):
        super().__init__(riga)
        self.espressione = espressione


# ------------------------------------------------------------------ #
#  Espressioni                                                         #
# ------------------------------------------------------------------ #

class OperazioneBinaria(NodoAST):
    def __init__(self, sinistra: Any, operatore: str, destra: Any, riga: int = 0):
        super().__init__(riga)
        self.sinistra  = sinistra
        self.operatore = operatore
        self.destra    = destra


class OperazioneUnaria(NodoAST):
    def __init__(self, operatore: str, operando: Any, riga: int = 0):
        super().__init__(riga)
        self.operatore = operatore
        self.operando  = operando


class Identificatore(NodoAST):
    def __init__(self, nome: str, riga: int = 0):
        super().__init__(riga)
        self.nome = nome


class LiteraleIntero(NodoAST):
    def __init__(self, valore: int, riga: int = 0):
        super().__init__(riga)
        self.valore = valore


class LiteraleDecimale(NodoAST):
    def __init__(self, valore: float, riga: int = 0):
        super().__init__(riga)
        self.valore = valore


class LiteraleTesto(NodoAST):
    def __init__(self, valore: str, riga: int = 0):
        super().__init__(riga)
        self.valore = valore


class LiteraleBooleano(NodoAST):
    def __init__(self, valore: bool, riga: int = 0):
        super().__init__(riga)
        self.valore = valore


class LiteraleNulla(NodoAST):
    def __init__(self, riga: int = 0):
        super().__init__(riga)


class LiteraleLista(NodoAST):
    def __init__(self, elementi: list, riga: int = 0):
        super().__init__(riga)
        self.elementi = elementi


class LiteraleDizionario(NodoAST):
    def __init__(self, coppie: list, riga: int = 0):
        super().__init__(riga)
        self.coppie = coppie


class ChiamateFunzione(NodoAST):
    def __init__(self, funzione: Any, argomenti: list, kwargs: list = None, riga: int = 0):
        super().__init__(riga)
        self.funzione  = funzione
        self.argomenti = argomenti
        self.kwargs    = kwargs or []


class AccessoAttributo(NodoAST):
    def __init__(self, oggetto: Any, attributo: str, riga: int = 0):
        super().__init__(riga)
        self.oggetto   = oggetto
        self.attributo = attributo


class AccessoIndice(NodoAST):
    def __init__(self, oggetto: Any, indice: Any, riga: int = 0):
        super().__init__(riga)
        self.oggetto = oggetto
        self.indice  = indice


class CreazioneOggetto(NodoAST):
    def __init__(self, classe: Any, argomenti: list, riga: int = 0):
        super().__init__(riga)
        self.classe    = classe
        self.argomenti = argomenti


class EspressioneCondizionale(NodoAST):
    """Espressione ternaria: valore_se se condizione altrimenti valore_no"""
    def __init__(self, condizione: Any, valore_se: Any, valore_no: Any, riga: int = 0):
        super().__init__(riga)
        self.condizione = condizione
        self.valore_se  = valore_se
        self.valore_no  = valore_no


class EspressioneLambda(NodoAST):
    def __init__(self, parametri: list, corpo: Any, riga: int = 0):
        super().__init__(riga)
        self.parametri = parametri
        self.corpo     = corpo


class EspressioneIn(NodoAST):
    def __init__(self, elemento: Any, contenitore: Any, negato: bool = False, riga: int = 0):
        super().__init__(riga)
        self.elemento    = elemento
        self.contenitore = contenitore
        self.negato      = negato


class EspressioneEIstanza(NodoAST):
    def __init__(self, oggetto: Any, tipo: Any, riga: int = 0):
        super().__init__(riga)
        self.oggetto = oggetto
        self.tipo    = tipo


class EspressioneTernaria(NodoAST):
    """Espressione ternaria: valore_vero se condizione altrimenti valore_falso"""
    def __init__(self, condizione: Any, valore_vero: Any, valore_falso: Any, riga: int = 0):
        super().__init__(riga)
        self.condizione  = condizione
        self.valore_vero = valore_vero
        self.valore_falso = valore_falso


# ------------------------------------------------------------------ #
#  Nuovi nodi — Versione 1.1                                          #
# ------------------------------------------------------------------ #

class ComprensioneLista(NodoAST):
    """
    Comprensione di lista italiana:
    [espressione per variabile in iterabile se condizione]
    """
    def __init__(self, espressione: Any, variabile: str, iterabile: Any,
                 condizione: Any = None, riga: int = 0):
        super().__init__(riga)
        self.espressione = espressione
        self.variabile   = variabile
        self.iterabile   = iterabile
        self.condizione  = condizione   # opzionale


class FStringNodo(NodoAST):
    """
    F-string italiana: f"Ciao {nome}, hai {eta} anni"
    parti è una lista di (tipo, valore):
      - ('testo', 'Ciao ')
      - ('espressione', <nodo_ast>)
    """
    def __init__(self, parti: list, riga: int = 0):
        super().__init__(riga)
        self.parti = parti


class AssegnazioneMolteplice(NodoAST):
    """
    Assegnazione multipla: variabile a, b = 1, 2
    oppure scambio: a, b = b, a
    """
    def __init__(self, destinazioni: list, valori: Any, riga: int = 0):
        super().__init__(riga)
        self.destinazioni = destinazioni
        self.valori       = valori


class IstruzioneAsserzione(NodoAST):
    """
    Asserzione: asserisci condizione, "messaggio opzionale"
    """
    def __init__(self, condizione: Any, messaggio: Any = None, riga: int = 0):
        super().__init__(riga)
        self.condizione = condizione
        self.messaggio  = messaggio
