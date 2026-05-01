# dante_interprete.py — Interprete per Dante+
# Visita l'AST e ne esegue ogni nodo

import os
import sys
import math
import time as _time_mod

from dante_ast import *


# ------------------------------------------------------------------ #
#  Eccezioni di controllo del flusso                                  #
# ------------------------------------------------------------------ #

class EccezioneRitorna(Exception):
    def __init__(self, valore):
        self.valore = valore

class EccezioneInterrompi(Exception):
    pass

class EccezioneContinua(Exception):
    pass

class ErroreDante(Exception):
    """Errore a runtime di Dante+."""
    def __init__(self, messaggio: str, riga: int = 0):
        super().__init__(messaggio)
        self.messaggio = messaggio
        self.riga      = riga

    def __str__(self):
        if self.riga:
            return f"Errore alla riga {self.riga}: {self.messaggio}"
        return f"Errore: {self.messaggio}"


# ------------------------------------------------------------------ #
#  Ambiente (scope delle variabili)                                   #
# ------------------------------------------------------------------ #

class Ambiente:
    """Rappresenta uno scope lessicale con riferimento al genitore."""

    def __init__(self, genitore=None):
        self.variabili: dict = {}
        self.genitore        = genitore

    def ottieni(self, nome: str, riga: int = 0):
        if nome in self.variabili:
            return self.variabili[nome]
        if self.genitore:
            return self.genitore.ottieni(nome, riga)
        raise ErroreDante(f"variabile '{nome}' non definita", riga)

    def imposta(self, nome: str, valore):
        self.variabili[nome] = valore

    def aggiorna(self, nome: str, valore, riga: int = 0):
        """Aggiorna una variabile già esistente nello scope corretto."""
        if nome in self.variabili:
            self.variabili[nome] = valore
            return
        if self.genitore:
            self.genitore.aggiorna(nome, valore, riga)
            return
        raise ErroreDante(f"variabile '{nome}' non definita", riga)

    def esiste(self, nome: str) -> bool:
        if nome in self.variabili:
            return True
        if self.genitore:
            return self.genitore.esiste(nome)
        return False


# ------------------------------------------------------------------ #
#  Oggetti Dante+                                                     #
# ------------------------------------------------------------------ #

class FunzioneDante:
    """Rappresenta una funzione definita in Dante+."""

    def __init__(self, nome: str, parametri: list, corpo: list, ambiente: Ambiente):
        self.nome      = nome
        self.parametri = parametri
        self.corpo     = corpo
        self.ambiente  = ambiente

    def __repr__(self):
        return f"<funzione {self.nome}>"


class ClasseDante:
    """Rappresenta una classe definita in Dante+."""

    def __init__(self, nome: str, genitore, metodi: dict, interprete):
        self.nome       = nome
        self.genitore   = genitore
        self.metodi     = metodi
        self.interprete = interprete

    def __repr__(self):
        return f"<classe {self.nome}>"

    def __call__(self, *args):
        istanza = IstanzaDante(self)
        # Chiama il costruttore se esiste
        costruttore = self._trova_metodo("inizio")
        if costruttore:
            self.interprete._chiama_funzione_dante(costruttore, [istanza] + list(args), {}, 0)
        return istanza

    def _trova_metodo(self, nome: str):
        if nome in self.metodi:
            return self.metodi[nome]
        if self.genitore and isinstance(self.genitore, ClasseDante):
            return self.genitore._trova_metodo(nome)
        return None


class IstanzaDante:
    """Rappresenta un'istanza di una classe Dante+."""

    def __init__(self, classe: ClasseDante):
        self.classe     = classe
        self.attributi  = {}

    def ottieni_attributo(self, nome: str, riga: int = 0):
        if nome in self.attributi:
            return self.attributi[nome]
        metodo = self.classe._trova_metodo(nome)
        if metodo:
            # Restituisce un metodo legato
            return MetodoDante(metodo, self)
        raise ErroreDante(f"attributo '{nome}' non trovato nell'oggetto di tipo '{self.classe.nome}'", riga)

    def imposta_attributo(self, nome: str, valore):
        self.attributi[nome] = valore

    def __repr__(self):
        return f"<oggetto {self.classe.nome}>"

    def __str__(self):
        if "__stringa__" in self.classe.metodi:
            metodo = MetodoDante(self.classe.metodi["__stringa__"], self)
            return str(metodo())
        return repr(self)


class MetodoDante:
    """Rappresenta un metodo legato a un'istanza."""

    def __init__(self, funzione: FunzioneDante, istanza: IstanzaDante):
        self.funzione = funzione
        self.istanza  = istanza

    def __call__(self, *args, **kwargs):
        return self.funzione.ambiente  # sarà gestito dall'interprete

    def __repr__(self):
        return f"<metodo {self.funzione.nome} di {self.istanza}>"


class ModuloDante:
    """Rappresenta un modulo importato."""

    def __init__(self, nome: str, attributi: dict):
        self.nome      = nome
        self.attributi = attributi

    def ottieni_attributo(self, nome: str, riga: int = 0):
        if nome in self.attributi:
            return self.attributi[nome]
        raise ErroreDante(f"'{nome}' non trovato nel modulo '{self.nome}'", riga)

    def __repr__(self):
        return f"<modulo {self.nome}>"


# ------------------------------------------------------------------ #
#  Interprete principale                                              #
# ------------------------------------------------------------------ #

class Interprete:
    """
    Visita ogni nodo dell'AST e lo esegue.
    Implementa il pattern Visitor tramite dispatch su tipo di nodo.
    """

    def __init__(self, percorso_file: str = ""):
        self.percorso_file  = percorso_file
        self.dir_file       = os.path.dirname(os.path.abspath(percorso_file)) if percorso_file else os.getcwd()
        self.ambiente_globale = Ambiente()
        self._registra_builtin()
        self._moduli_cache: dict = {}

    # ------------------------------------------------------------------ #
    #  Funzioni built-in                                                  #
    # ------------------------------------------------------------------ #

    def _registra_builtin(self):
        """Registra le funzioni built-in nell'ambiente globale."""
        env = self.ambiente_globale

        # I/O
        env.imposta("leggi", lambda prompt="": input(prompt))
        env.imposta("stampa", self._builtin_stampa)

        # Conversioni di tipo
        env.imposta("intero",   lambda v, r=0: self._converti_intero(v, r))
        env.imposta("decimale", lambda v, r=0: self._converti_decimale(v, r))
        env.imposta("testo",    lambda v="": str(v) if v is not None else "nulla")
        env.imposta("booleano", lambda v: bool(v))
        env.imposta("lista",    lambda v=None: list(v) if v is not None else [])
        # Alias Python-compatibili
        env.imposta("str",      lambda v="": str(v) if v is not None else "nulla")
        env.imposta("int",      lambda v, r=0: self._converti_intero(v, r))
        env.imposta("float",    lambda v, r=0: self._converti_decimale(v, r))
        env.imposta("bool",     lambda v: bool(v))

        # Informazioni sui tipi
        env.imposta("tipo",       self._builtin_tipo)
        env.imposta("lunghezza",  lambda v, r=0: self._builtin_lunghezza(v, r))
        env.imposta("len",        lambda v, r=0: self._builtin_lunghezza(v, r))

        # Utilità
        env.imposta("intervallo", lambda *a: list(range(*[int(x) for x in a])))
        env.imposta("range",      lambda *a: list(range(*[int(x) for x in a])))
        env.imposta("abs",        abs)
        env.imposta("arrotonda",  round)
        env.imposta("massimo",    lambda *a: max(*a) if len(a) > 1 else max(a[0]))
        env.imposta("minimo",     lambda *a: min(*a) if len(a) > 1 else min(a[0]))
        env.imposta("somma",      lambda v: sum(v))
        def _ordina_con_chiave(v, chiave_o_inv=False):
            if callable(chiave_o_inv) or isinstance(chiave_o_inv, (FunzioneDante, MetodoDante)):
                return sorted(v, key=lambda x: self._chiama(chiave_o_inv, [x], [], 0))
            return sorted(v, reverse=bool(chiave_o_inv))
        env.imposta("ordina",     _ordina_con_chiave)
        env.imposta("inverti",    lambda v: list(reversed(v)))
        env.imposta("enumera",    lambda v, s=0: list(enumerate(v, s)))
        env.imposta("zip",        lambda *a: list(zip(*a)))
        env.imposta("mappa",      lambda f, v: [self._chiama(f, [x], [], 0) for x in v])
        env.imposta("filtra",     lambda f, v: [x for x in v if self._chiama(f, [x], [], 0)])
        env.imposta("appiattisci", self._builtin_appiattisci)

        # Stringa
        env.imposta("formato",    lambda tmpl, *a, **kw: tmpl.format(*a, **kw))
        env.imposta("f",          lambda tmpl, *a, **kw: tmpl.format(*a, **kw))

        # Matematica di base
        env.imposta("radice",     lambda v: math.sqrt(v))
        env.imposta("potenza",    lambda b, e: b ** e)
        env.imposta("pi",         math.pi)
        env.imposta("e",          math.e)

        # Funzioni avanzate
        env.imposta("tutti",      lambda v: all(self._verita(x) for x in v))
        env.imposta("nessuno",    lambda v: not any(self._verita(x) for x in v))
        env.imposta("almeno_uno", lambda v: any(self._verita(x) for x in v))
        env.imposta("riduci",     self._builtin_riduci)
        env.imposta("zip_con_indice", lambda v, s=0: list(enumerate(v, int(s))))
        env.imposta("appiattisci", self._builtin_appiattisci)
        env.imposta("unico",      lambda v: list(dict.fromkeys(v)))
        env.imposta("conta_se",   lambda f, v: sum(1 for x in v if self._chiama(f, [x], [], 0)))
        env.imposta("primo_se",   lambda f, v, d=None: next(
            (x for x in v if self._chiama(f, [x], [], 0)), d))
        env.imposta("dizionario", lambda v=None: dict(v) if v is not None else {})
        env.imposta("insieme",    lambda v=None: list(set(v)) if v is not None else [])
        env.imposta("carattere",  lambda n: chr(int(n)))
        env.imposta("codice",     lambda c: ord(c[0]) if c else 0)
        env.imposta("bin",        lambda n: bin(int(n))[2:])
        env.imposta("esadecimale",lambda n: hex(int(n))[2:])
        env.imposta("ottale",     lambda n: oct(int(n))[2:])
        env.imposta("input",      lambda prompt="": input(prompt))  # alias di leggi
        env.imposta("stampa_errore", lambda *a: print(*a, file=sys.stderr))

        # Controllo
        env.imposta("esci",       lambda codice=0: sys.exit(codice))
        env.imposta("aiuto",      self._builtin_aiuto)

        # Booleani come costanti
        env.imposta("vero",  True)
        env.imposta("falso", False)
        env.imposta("nulla", None)

        # Eccezioni
        env.imposta("Errore",           ErroreDante)
        env.imposta("ErroreValore",     ValueError)
        env.imposta("ErroreTipo",       TypeError)
        env.imposta("ErroreIndice",     IndexError)
        env.imposta("ErroreChiave",     KeyError)
        env.imposta("ErroreIO",         IOError)
        env.imposta("ErroreRete",       ConnectionError)

    def _builtin_stampa(self, *args, sep=" ", end="\n", **kwargs):
        print(*[str(a) if a is not None else "nulla" for a in args], sep=sep, end=end)

    def _builtin_tipo(self, valore):
        mappa = {
            int:   "intero",
            float: "decimale",
            str:   "testo",
            bool:  "booleano",
            list:  "lista",
            dict:  "dizionario",
            type(None): "nulla",
        }
        if isinstance(valore, IstanzaDante):
            return valore.classe.nome
        if isinstance(valore, ClasseDante):
            return "classe"
        if isinstance(valore, FunzioneDante):
            return "funzione"
        return mappa.get(type(valore), type(valore).__name__)

    def _builtin_lunghezza(self, valore, riga=0):
        try:
            return len(valore)
        except TypeError:
            raise ErroreDante(f"impossibile calcolare la lunghezza di '{self._builtin_tipo(valore)}'", riga)

    def _builtin_appiattisci(self, lista):
        risultato = []
        for elem in lista:
            if isinstance(elem, list):
                risultato.extend(self._builtin_appiattisci(elem))
            else:
                risultato.append(elem)
        return risultato

    def _builtin_riduci(self, funzione, iterabile, iniziale=None):
        """Riduce una lista applicando una funzione binaria."""
        import functools
        def _f(acc, x):
            return self._chiama(funzione, [acc, x], [], 0)
        try:
            if iniziale is not None:
                return functools.reduce(_f, iterabile, iniziale)
            return functools.reduce(_f, iterabile)
        except TypeError as e:
            raise ErroreDante(f"riduci: {e}")

    def _builtin_aiuto(self, oggetto=None):
        if oggetto is None:
            print("Dante+ — Linguaggio di programmazione italiano")
            print("Usa aiuto(funzione) per informazioni su una funzione specifica.")
        elif isinstance(oggetto, FunzioneDante):
            print(f"Funzione: {oggetto.nome}")
            print(f"Parametri: {[p[0] for p in oggetto.parametri]}")
        else:
            print(f"Oggetto di tipo: {self._builtin_tipo(oggetto)}")

    def _converti_intero(self, valore, riga=0):
        try:
            return int(valore)
        except (ValueError, TypeError):
            raise ErroreDante(f"impossibile convertire '{valore}' in intero", riga)

    def _converti_decimale(self, valore, riga=0):
        try:
            return float(valore)
        except (ValueError, TypeError):
            raise ErroreDante(f"impossibile convertire '{valore}' in decimale", riga)

    # ------------------------------------------------------------------ #
    #  Esecuzione principale                                              #
    # ------------------------------------------------------------------ #

    def esegui(self, nodo: NodoAST, ambiente: Ambiente = None):
        """Dispatch sul tipo di nodo."""
        if ambiente is None:
            ambiente = self.ambiente_globale

        nome_metodo = f"_esegui_{type(nodo).__name__}"
        metodo = getattr(self, nome_metodo, None)
        if metodo is None:
            raise ErroreDante(f"Nodo AST non gestito: {type(nodo).__name__}", getattr(nodo, 'riga', 0))
        return metodo(nodo, ambiente)

    # ------------------------------------------------------------------ #
    #  Esecuzione dei nodi                                                #
    # ------------------------------------------------------------------ #

    def _esegui_Programma(self, nodo: Programma, ambiente: Ambiente):
        risultato = None
        for istr in nodo.istruzioni:
            risultato = self.esegui(istr, ambiente)
        return risultato

    def _esegui_DichiarazioneVariabile(self, nodo: DichiarazioneVariabile, ambiente: Ambiente):
        valore = self.esegui(nodo.valore, ambiente)
        ambiente.imposta(nodo.nome, valore)
        return valore

    def _esegui_Assegnazione(self, nodo: Assegnazione, ambiente: Ambiente):
        valore_nuovo = self.esegui(nodo.valore, ambiente)
        dest = nodo.destinazione

        # Gestione operatori composti
        if nodo.operatore != "=":
            valore_attuale = self.esegui(dest, ambiente)
            op = nodo.operatore[0]  # "+", "-", "*", "/"
            valore_nuovo = self._applica_operatore(op, valore_attuale, valore_nuovo, nodo.riga)

        if isinstance(dest, Identificatore):
            if ambiente.esiste(dest.nome):
                ambiente.aggiorna(dest.nome, valore_nuovo, nodo.riga)
            else:
                ambiente.imposta(dest.nome, valore_nuovo)

        elif isinstance(dest, AccessoAttributo):
            obj = self.esegui(dest.oggetto, ambiente)
            if isinstance(obj, IstanzaDante):
                obj.imposta_attributo(dest.attributo, valore_nuovo)
            elif isinstance(obj, ModuloDante):
                obj.attributi[dest.attributo] = valore_nuovo
            else:
                setattr(obj, dest.attributo, valore_nuovo)

        elif isinstance(dest, AccessoIndice):
            obj   = self.esegui(dest.oggetto, ambiente)
            indice = self.esegui(dest.indice, ambiente)
            try:
                obj[indice] = valore_nuovo
            except (IndexError, KeyError, TypeError) as e:
                raise ErroreDante(str(e), nodo.riga)
        else:
            raise ErroreDante("destinazione di assegnazione non valida", nodo.riga)

        return valore_nuovo

    def _esegui_AssegnazioneMolteplice(self, nodo: AssegnazioneMolteplice, ambiente: Ambiente):
        # Valuta tutti i valori PRIMA di assegnare (permette lo scambio: a, b = b, a)
        valori = [self.esegui(v, ambiente) for v in nodo.valori]
        if len(valori) != len(nodo.destinazioni):
            raise ErroreDante(
                f"assegnazione multipla: {len(nodo.destinazioni)} variabili ma {len(valori)} valori",
                nodo.riga
            )
        for dest, valore in zip(nodo.destinazioni, valori):
            if isinstance(dest, Identificatore):
                if ambiente.esiste(dest.nome):
                    ambiente.aggiorna(dest.nome, valore, nodo.riga)
                else:
                    ambiente.imposta(dest.nome, valore)
            elif isinstance(dest, AccessoAttributo):
                obj = self.esegui(dest.oggetto, ambiente)
                if isinstance(obj, IstanzaDante):
                    obj.imposta_attributo(dest.attributo, valore)
                elif isinstance(obj, ModuloDante):
                    obj.attributi[dest.attributo] = valore
                else:
                    setattr(obj, dest.attributo, valore)
            elif isinstance(dest, AccessoIndice):
                obj    = self.esegui(dest.oggetto, ambiente)
                indice = self.esegui(dest.indice, ambiente)
                try:
                    obj[indice] = valore
                except (IndexError, KeyError, TypeError) as e:
                    raise ErroreDante(str(e), nodo.riga)
            else:
                raise ErroreDante("destinazione non valida nell'assegnazione multipla", nodo.riga)

    def _esegui_IstruzioneStampa(self, nodo: IstruzioneStampa, ambiente: Ambiente):
        valori = [self.esegui(a, ambiente) for a in nodo.argomenti]
        sep = self.esegui(nodo.separatore, ambiente) if nodo.separatore else " "
        fin = self.esegui(nodo.fine, ambiente) if nodo.fine else "\n"

        def _str(v):
            if v is None:
                return "nulla"
            if isinstance(v, bool):
                return "vero" if v else "falso"
            return str(v)

        print(sep.join(_str(v) for v in valori), end=fin)

    def _esegui_IstruzioneSe(self, nodo: IstruzioneSe, ambiente: Ambiente):
        condizione = self.esegui(nodo.condizione, ambiente)
        if self._verita(condizione):
            return self._esegui_blocco(nodo.corpo, Ambiente(genitore=ambiente))
        for cond_alt, corpo_alt in nodo.rami_altrim:
            if self._verita(self.esegui(cond_alt, ambiente)):
                return self._esegui_blocco(corpo_alt, Ambiente(genitore=ambiente))
        if nodo.corpo_altrim:
            return self._esegui_blocco(nodo.corpo_altrim, Ambiente(genitore=ambiente))

    def _esegui_CicloPer(self, nodo: CicloPer, ambiente: Ambiente):
        inizio   = int(self.esegui(nodo.inizio, ambiente))
        fine_val = int(self.esegui(nodo.fine_val, ambiente))
        passo    = int(self.esegui(nodo.passo, ambiente)) if nodo.passo else 1

        env_ciclo = Ambiente(genitore=ambiente)
        for i in range(inizio, fine_val + (1 if passo > 0 else -1), passo):
            env_ciclo.imposta(nodo.variabile, i)
            try:
                self._esegui_blocco(nodo.corpo, env_ciclo)
            except EccezioneInterrompi:
                break
            except EccezioneContinua:
                continue

    def _esegui_CicloPerIn(self, nodo: CicloPerIn, ambiente: Ambiente):
        iterabile = self.esegui(nodo.iterabile, ambiente)
        env_ciclo = Ambiente(genitore=ambiente)
        try:
            for elem in iterabile:
                env_ciclo.imposta(nodo.variabile, elem)
                try:
                    self._esegui_blocco(nodo.corpo, env_ciclo)
                except EccezioneInterrompi:
                    break
                except EccezioneContinua:
                    continue
        except TypeError:
            raise ErroreDante(f"'{self._builtin_tipo(iterabile)}' non è iterabile", nodo.riga)

    def _esegui_CicloMentre(self, nodo: CicloMentre, ambiente: Ambiente):
        env_ciclo = Ambiente(genitore=ambiente)
        while self._verita(self.esegui(nodo.condizione, ambiente)):
            try:
                self._esegui_blocco(nodo.corpo, env_ciclo)
            except EccezioneInterrompi:
                break
            except EccezioneContinua:
                continue

    def _esegui_DichiarazioneFunzione(self, nodo: DichiarazioneFunzione, ambiente: Ambiente):
        funzione = FunzioneDante(
            nome=nodo.nome or '<anonima>',
            parametri=nodo.parametri,
            corpo=nodo.corpo,
            ambiente=ambiente
        )
        # Le funzioni anonime (nome=None) non vengono registrate nell'ambiente
        if nodo.nome is not None:
            ambiente.imposta(nodo.nome, funzione)
        return funzione

    def _esegui_IstruzioneRitorna(self, nodo: IstruzioneRitorna, ambiente: Ambiente):
        valore = self.esegui(nodo.valore, ambiente) if nodo.valore else None
        raise EccezioneRitorna(valore)

    def _esegui_IstruzioneInterrompi(self, nodo: IstruzioneInterrompi, ambiente: Ambiente):
        raise EccezioneInterrompi()

    def _esegui_IstruzioneContinua(self, nodo: IstruzioneContinua, ambiente: Ambiente):
        raise EccezioneContinua()

    def _esegui_DichiarazioneClasse(self, nodo: DichiarazioneClasse, ambiente: Ambiente):
        genitore = None
        if nodo.genitore:
            genitore = ambiente.ottieni(nodo.genitore, nodo.riga)

        metodi = {}
        env_classe = Ambiente(genitore=ambiente)
        for istr in nodo.corpo:
            if isinstance(istr, DichiarazioneFunzione):
                funzione = FunzioneDante(
                    nome=istr.nome,
                    parametri=istr.parametri,
                    corpo=istr.corpo,
                    ambiente=ambiente
                )
                metodi[istr.nome] = funzione
            else:
                self.esegui(istr, env_classe)

        classe = ClasseDante(nome=nodo.nome, genitore=genitore, metodi=metodi, interprete=self)
        ambiente.imposta(nodo.nome, classe)
        return classe

    def _esegui_IstruzioneProva(self, nodo: IstruzioneProva, ambiente: Ambiente):
        try:
            self._esegui_blocco(nodo.corpo, Ambiente(genitore=ambiente))
        except (EccezioneRitorna, EccezioneInterrompi, EccezioneContinua):
            # Non catturare le eccezioni di controllo del flusso
            raise
        except ErroreDante as e:
            gestito = False
            for tipo_errore, nome_var, corpo_cat in nodo.rami_cattura:
                # Accetta None, 'Errore', 'errore' come cattura generica
                if tipo_errore is None or tipo_errore.lower() in ("errore", "error"):
                    env_cat = Ambiente(genitore=ambiente)
                    env_cat.imposta(nome_var, str(e))
                    self._esegui_blocco(corpo_cat, env_cat)
                    gestito = True
                    break
            if not gestito:
                raise
        except Exception as e:
            # Non catturare le eccezioni di controllo del flusso
            if isinstance(e, (EccezioneRitorna, EccezioneInterrompi, EccezioneContinua)):
                raise
            gestito = False
            for tipo_errore, nome_var, corpo_cat in nodo.rami_cattura:
                env_cat = Ambiente(genitore=ambiente)
                env_cat.imposta(nome_var, str(e))
                self._esegui_blocco(corpo_cat, env_cat)
                gestito = True
                break
            if not gestito:
                raise ErroreDante(str(e), nodo.riga)
        finally:
            if nodo.corpo_infine:
                self._esegui_blocco(nodo.corpo_infine, ambiente)

    def _esegui_IstruzioneLancia(self, nodo: IstruzioneLancia, ambiente: Ambiente):
        errore = self.esegui(nodo.errore, ambiente)
        if isinstance(errore, str):
            raise ErroreDante(errore, nodo.riga)
        elif isinstance(errore, ErroreDante):
            raise errore
        else:
            raise ErroreDante(str(errore), nodo.riga)

    def _esegui_IstruzioneImporta(self, nodo: IstruzioneImporta, ambiente: Ambiente):
        modulo = self._carica_modulo(nodo.modulo, nodo.riga)
        alias  = nodo.alias or nodo.modulo.split(".")[-1]
        ambiente.imposta(alias, modulo)
        return modulo

    def _esegui_IstruzioneImportaDa(self, nodo: IstruzioneImportaDa, ambiente: Ambiente):
        modulo = self._carica_modulo(nodo.modulo, nodo.riga)
        for nome, alias in nodo.nomi:
            valore = modulo.ottieni_attributo(nome, nodo.riga)
            ambiente.imposta(alias or nome, valore)

    def _esegui_IstruzioneElimina(self, nodo: IstruzioneElimina, ambiente: Ambiente):
        target = nodo.target
        if isinstance(target, Identificatore):
            if not ambiente.esiste(target.nome):
                raise ErroreDante(f"variabile '{target.nome}' non definita", nodo.riga)
            # Rimuove dalla variabili
            env = ambiente
            while env:
                if target.nome in env.variabili:
                    del env.variabili[target.nome]
                    return
                env = env.genitore
        elif isinstance(target, AccessoIndice):
            obj   = self.esegui(target.oggetto, ambiente)
            indice = self.esegui(target.indice, ambiente)
            try:
                del obj[indice]
            except (IndexError, KeyError) as e:
                raise ErroreDante(str(e), nodo.riga)

    def _esegui_IstruzioneEspressione(self, nodo: IstruzioneEspressione, ambiente: Ambiente):
        return self.esegui(nodo.espressione, ambiente)

    # ------------------------------------------------------------------ #
    #  Espressioni                                                        #
    # ------------------------------------------------------------------ #

    def _esegui_LiteraleIntero(self, nodo: LiteraleIntero, ambiente: Ambiente):
        return nodo.valore

    def _esegui_LiteraleDecimale(self, nodo: LiteraleDecimale, ambiente: Ambiente):
        return nodo.valore

    def _esegui_LiteraleTesto(self, nodo: LiteraleTesto, ambiente: Ambiente):
        return nodo.valore

    def _esegui_LiteraleBooleano(self, nodo: LiteraleBooleano, ambiente: Ambiente):
        return nodo.valore

    def _esegui_LiteraleNulla(self, nodo: LiteraleNulla, ambiente: Ambiente):
        return None

    def _esegui_Identificatore(self, nodo: Identificatore, ambiente: Ambiente):
        return ambiente.ottieni(nodo.nome, nodo.riga)

    def _esegui_LiteraleLista(self, nodo: LiteraleLista, ambiente: Ambiente):
        return [self.esegui(e, ambiente) for e in nodo.elementi]

    def _esegui_LiteraleDizionario(self, nodo: LiteraleDizionario, ambiente: Ambiente):
        return {self.esegui(k, ambiente): self.esegui(v, ambiente) for k, v in nodo.coppie}

    def _esegui_OperazioneBinaria(self, nodo: OperazioneBinaria, ambiente: Ambiente):
        # Valutazione pigra per operatori logici
        if nodo.operatore == "e":
            sinistra = self.esegui(nodo.sinistra, ambiente)
            if not self._verita(sinistra):
                return sinistra
            return self.esegui(nodo.destra, ambiente)
        if nodo.operatore == "o":
            sinistra = self.esegui(nodo.sinistra, ambiente)
            if self._verita(sinistra):
                return sinistra
            return self.esegui(nodo.destra, ambiente)

        sinistra = self.esegui(nodo.sinistra, ambiente)
        destra   = self.esegui(nodo.destra, ambiente)
        return self._applica_operatore(nodo.operatore, sinistra, destra, nodo.riga)

    def _applica_operatore(self, op: str, sinistra, destra, riga: int):
        try:
            if op == "+":
                # Supporta concatenazione lista + lista
                if isinstance(sinistra, list) and isinstance(destra, list):
                    return sinistra + destra
                return sinistra + destra
            elif op == "-":  return sinistra - destra
            elif op == "*":
                if isinstance(sinistra, str) and isinstance(destra, int):
                    return sinistra * destra
                return sinistra * destra
            elif op == "/":
                if destra == 0:
                    raise ErroreDante("divisione per zero", riga)
                return sinistra / destra
            elif op == "%":  return sinistra % destra
            elif op == "**": return sinistra ** destra
            elif op == "//":
                if destra == 0:
                    raise ErroreDante("divisione intera per zero", riga)
                return sinistra // destra
            elif op == "==": return sinistra == destra
            elif op == "!=": return sinistra != destra
            elif op == "<":  return sinistra < destra
            elif op == ">":  return sinistra > destra
            elif op == "<=": return sinistra <= destra
            elif op == ">=": return sinistra >= destra
            else:
                raise ErroreDante(f"operatore '{op}' non riconosciuto", riga)
        except ErroreDante:
            raise
        except TypeError as e:
            raise ErroreDante(f"operazione '{op}' non valida tra '{self._builtin_tipo(sinistra)}' e '{self._builtin_tipo(destra)}'", riga)
        except Exception as e:
            raise ErroreDante(str(e), riga)

    def _esegui_OperazioneUnaria(self, nodo: OperazioneUnaria, ambiente: Ambiente):
        operando = self.esegui(nodo.operando, ambiente)
        if nodo.operatore == "-":
            return -operando
        if nodo.operatore == "+":
            return +operando
        if nodo.operatore == "non":
            return not self._verita(operando)
        raise ErroreDante(f"operatore unario '{nodo.operatore}' non riconosciuto", nodo.riga)

    def _esegui_ChiamateFunzione(self, nodo: ChiamateFunzione, ambiente: Ambiente):
        funzione  = self.esegui(nodo.funzione, ambiente)
        argomenti = [self.esegui(a, ambiente) for a in nodo.argomenti]
        kwargs    = {k: self.esegui(v, ambiente) for k, v in nodo.kwargs}

        return self._chiama(funzione, argomenti, kwargs, nodo.riga)

    def _chiama(self, funzione, argomenti: list, kwargs: dict, riga: int):
        if isinstance(funzione, FunzioneDante):
            return self._chiama_funzione_dante(funzione, argomenti, kwargs, riga)
        elif isinstance(funzione, MetodoDante):
            return self._chiama_funzione_dante(funzione.funzione, [funzione.istanza] + argomenti, kwargs, riga)
        elif isinstance(funzione, ClasseDante):
            return funzione(*argomenti)
        elif callable(funzione):
            try:
                return funzione(*argomenti, **kwargs)
            except ErroreDante:
                raise
            except TypeError as e:
                raise ErroreDante(f"errore nella chiamata: {e}", riga)
            except Exception as e:
                raise ErroreDante(str(e), riga)
        else:
            raise ErroreDante(f"'{self._builtin_tipo(funzione)}' non è una funzione chiamabile", riga)

    def _chiama_funzione_dante(self, funzione: FunzioneDante, argomenti: list, kwargs: dict, riga: int):
        env_funzione = Ambiente(genitore=funzione.ambiente)

        # Associa i parametri agli argomenti
        for i, (nome_param, default) in enumerate(funzione.parametri):
            if i < len(argomenti):
                env_funzione.imposta(nome_param, argomenti[i])
            elif nome_param in kwargs:
                env_funzione.imposta(nome_param, kwargs[nome_param])
            elif default is not None:
                env_funzione.imposta(nome_param, self.esegui(default, funzione.ambiente))
            else:
                raise ErroreDante(
                    f"parametro '{nome_param}' mancante nella chiamata a '{funzione.nome}'",
                    riga
                )

        try:
            self._esegui_blocco(funzione.corpo, env_funzione)
            return None
        except EccezioneRitorna as r:
            return r.valore

    def _esegui_AccessoAttributo(self, nodo: AccessoAttributo, ambiente: Ambiente):
        oggetto = self.esegui(nodo.oggetto, ambiente)
        return self._ottieni_attributo(oggetto, nodo.attributo, nodo.riga)

    def _ottieni_attributo(self, oggetto, attributo: str, riga: int):
        if isinstance(oggetto, IstanzaDante):
            return oggetto.ottieni_attributo(attributo, riga)
        elif isinstance(oggetto, ModuloDante):
            return oggetto.ottieni_attributo(attributo, riga)
        elif isinstance(oggetto, ClasseDante):
            if attributo in oggetto.metodi:
                return oggetto.metodi[attributo]
            raise ErroreDante(f"attributo '{attributo}' non trovato nella classe '{oggetto.nome}'", riga)
        elif isinstance(oggetto, list):
            return self._metodo_lista(oggetto, attributo, riga)
        elif isinstance(oggetto, str):
            return self._metodo_stringa(oggetto, attributo, riga)
        elif isinstance(oggetto, dict):
            return self._metodo_dizionario(oggetto, attributo, riga)
        else:
            # Prima controlla se l'oggetto ha un metodo ottieni_attributo() (es. RispostaHTTP)
            if hasattr(oggetto, 'ottieni_attributo'):
                try:
                    return oggetto.ottieni_attributo(attributo, riga)
                except Exception:
                    pass
            # Prova con getattr Python
            try:
                val = getattr(oggetto, attributo)
                return val
            except AttributeError:
                raise ErroreDante(f"attributo '{attributo}' non trovato", riga)

    def _metodo_lista(self, lista: list, nome: str, riga: int):
        """Metodi built-in per le liste."""
        metodi = {
            "aggiungi":   lambda v: lista.append(v),
            "inserisci":  lambda i, v: lista.insert(i, v),
            "rimuovi":    lambda v: lista.remove(v) or None,
            "estrai":     lambda i=-1: lista.pop(i),
            "pulisci":    lambda: lista.clear() or None,
            "copia":      lambda: lista.copy(),
            "conta":      lambda v: lista.count(v),
            "trova":      lambda v: lista.index(v) if v in lista else -1,
            "ordina":     lambda inv=False: lista.sort(reverse=inv) or None,
            "inverti":    lambda: lista.reverse() or None,
            "estendi":    lambda altra: lista.extend(altra) or None,
            "lunghezza":  lambda: len(lista),
            "contiene":   lambda v: v in lista,
            "unisci":     lambda sep="": sep.join(str(x) for x in lista),
        }
        if nome in metodi:
            return metodi[nome]
        raise ErroreDante(f"metodo '{nome}' non trovato per le liste", riga)

    def _metodo_stringa(self, stringa: str, nome: str, riga: int):
        """Metodi built-in per le stringhe."""
        metodi = {
            "maiuscolo":     lambda: stringa.upper(),
            "minuscolo":     lambda: stringa.lower(),
            "capitalizza":   lambda: stringa.capitalize(),
            "taglia":        lambda c=None: stringa.strip(c),
            "taglia_sx":     lambda c=None: stringa.lstrip(c),
            "taglia_dx":     lambda c=None: stringa.rstrip(c),
            "sostituisci":   lambda v, n: stringa.replace(v, n),
            "dividi":        lambda sep=None, n=-1: stringa.split(sep, n),
            "unisci":        lambda lst: stringa.join(lst),
            "inizia_con":    lambda p: stringa.startswith(p),
            "finisce_con":   lambda s: stringa.endswith(s),
            "contiene":      lambda s: s in stringa,
            "trova":         lambda s: stringa.find(s),
            "lunghezza":     lambda: len(stringa),
            "formato":       lambda *a, **kw: stringa.format(*a, **kw),
            "e_numero":      lambda: stringa.isdigit(),
            "e_lettere":     lambda: stringa.isalpha(),
            "e_alfanumerico":lambda: stringa.isalnum(),
            "conta":         lambda s: stringa.count(s),
            "inverti":       lambda: stringa[::-1],
            "a_lista":       lambda: list(stringa),
            "codifica":      lambda enc="utf-8": stringa.encode(enc),
            "allinea_dx":    lambda n, c=" ": stringa.rjust(int(n), c),
            "allinea_sx":    lambda n, c=" ": stringa.ljust(int(n), c),
            "centra":        lambda n, c=" ": stringa.center(int(n), c),
            "ripeti":        lambda n: stringa * int(n),
            "riempi_zero":   lambda n: stringa.zfill(int(n)),
        }
        if nome in metodi:
            return metodi[nome]
        raise ErroreDante(f"metodo '{nome}' non trovato per le stringhe", riga)

    def _metodo_dizionario(self, diz: dict, nome: str, riga: int):
        """Metodi built-in per i dizionari."""
        metodi = {
            "chiavi":     lambda: list(diz.keys()),
            "valori":     lambda: list(diz.values()),
            "coppie":     lambda: list(diz.items()),
            "contiene":   lambda k: k in diz,
            "ottieni":    lambda k, d=None: diz.get(k, d),
            "rimuovi":    lambda k: diz.pop(k, None),
            "aggiorna":   lambda altro: diz.update(altro) or None,
            "pulisci":    lambda: diz.clear() or None,
            "copia":      lambda: diz.copy(),
            "lunghezza":  lambda: len(diz),
        }
        if nome in metodi:
            return metodi[nome]
        raise ErroreDante(f"metodo '{nome}' non trovato per i dizionari", riga)

    def _esegui_AccessoIndice(self, nodo: AccessoIndice, ambiente: Ambiente):
        oggetto = self.esegui(nodo.oggetto, ambiente)
        indice  = self.esegui(nodo.indice, ambiente)
        try:
            return oggetto[indice]
        except IndexError:
            raise ErroreDante(f"indice {indice} fuori dai limiti della lista", nodo.riga)
        except KeyError:
            raise ErroreDante(f"chiave '{indice}' non trovata nel dizionario", nodo.riga)
        except TypeError:
            raise ErroreDante(f"'{self._builtin_tipo(oggetto)}' non supporta l'accesso per indice", nodo.riga)

    def _esegui_CreazioneOggetto(self, nodo: CreazioneOggetto, ambiente: Ambiente):
        classe    = self.esegui(nodo.classe, ambiente)
        argomenti = [self.esegui(a, ambiente) for a in nodo.argomenti]
        return self._chiama(classe, argomenti, {}, nodo.riga)

    def _esegui_EspressioneIn(self, nodo: EspressioneIn, ambiente: Ambiente):
        elemento    = self.esegui(nodo.elemento, ambiente)
        contenitore = self.esegui(nodo.contenitore, ambiente)
        try:
            risultato = elemento in contenitore
            return not risultato if nodo.negato else risultato
        except TypeError:
            raise ErroreDante(f"impossibile verificare l'appartenenza in '{self._builtin_tipo(contenitore)}'", nodo.riga)

    # ------------------------------------------------------------------ #
    #  Utilità                                                            #
    # ------------------------------------------------------------------ #

    def _verita(self, valore) -> bool:
        """Converte un valore in booleano secondo le regole di Dante+."""
        if valore is None:
            return False
        if isinstance(valore, bool):
            return valore
        if isinstance(valore, (int, float)):
            return valore != 0
        if isinstance(valore, (str, list, dict)):
            return len(valore) > 0
        return True

    def _esegui_EspressioneTernaria(self, nodo, ambiente: Ambiente):
        """Esegue un'espressione ternaria: valore_vero se condizione altrimenti valore_falso."""
        condizione = self.esegui(nodo.condizione, ambiente)
        if self._verita(condizione):
            return self.esegui(nodo.valore_vero, ambiente)
        else:
            return self.esegui(nodo.valore_falso, ambiente)

    def _esegui_FStringNodo(self, nodo, ambiente: Ambiente):
        """Esegue una f-string interpolando le espressioni."""
        parti_risultato = []
        for tipo_parte, valore_parte in nodo.parti:
            if tipo_parte == 'testo':
                parti_risultato.append(self.esegui(valore_parte, ambiente))
            else:  # 'espressione'
                val = self.esegui(valore_parte, ambiente)
                if val is None:
                    parti_risultato.append('nulla')
                elif isinstance(val, bool):
                    parti_risultato.append('vero' if val else 'falso')
                else:
                    parti_risultato.append(str(val))
        return ''.join(parti_risultato)

    def _esegui_ComprensioneLista(self, nodo, ambiente: Ambiente):
        """Esegue una comprensione di lista: [expr per var in iterabile se cond]."""
        iterabile = self.esegui(nodo.iterabile, ambiente)
        risultato = []
        env_comp = Ambiente(genitore=ambiente)
        try:
            for elem in iterabile:
                env_comp.imposta(nodo.variabile, elem)
                # Applica la condizione se presente
                if nodo.condizione is not None:
                    if not self._verita(self.esegui(nodo.condizione, env_comp)):
                        continue
                risultato.append(self.esegui(nodo.espressione, env_comp))
        except TypeError:
            raise ErroreDante(
                f"'{self._builtin_tipo(iterabile)}' non è iterabile nella comprensione di lista",
                nodo.riga
            )
        return risultato

    def _esegui_IstruzioneAsserzione(self, nodo, ambiente: Ambiente):
        """Esegue un'asserzione: asserisci condizione, messaggio."""
        condizione = self.esegui(nodo.condizione, ambiente)
        if not self._verita(condizione):
            if nodo.messaggio is not None:
                msg = self.esegui(nodo.messaggio, ambiente)
                raise ErroreDante(f"Asserzione fallita: {msg}", nodo.riga)
            else:
                raise ErroreDante("Asserzione fallita", nodo.riga)

    def _esegui_blocco(self, istruzioni: list, ambiente: Ambiente):
        """Esegue una lista di istruzioni in un ambiente dato."""
        risultato = None
        for istr in istruzioni:
            risultato = self.esegui(istr, ambiente)
        return risultato

    # ------------------------------------------------------------------ #
    #  Sistema di moduli                                                  #
    # ------------------------------------------------------------------ #

    def _carica_modulo(self, nome: str, riga: int) -> ModuloDante:
        """Carica un modulo dalla libreria standard o da file .dante."""
        if nome in self._moduli_cache:
            return self._moduli_cache[nome]

        # Prima cerca nella libreria standard
        modulo = self._carica_modulo_standard(nome, riga)
        if modulo:
            self._moduli_cache[nome] = modulo
            return modulo

        # Poi cerca file .dante nella stessa directory
        percorso = os.path.join(self.dir_file, nome.replace(".", os.sep) + ".dante")
        if os.path.exists(percorso):
            modulo = self._carica_file_dante(percorso, nome, riga)
            self._moduli_cache[nome] = modulo
            return modulo

        raise ErroreDante(f"modulo '{nome}' non trovato", riga)

    def _carica_modulo_standard(self, nome: str, riga: int):
        """Carica un modulo dalla libreria standard di Dante+.

        Supporta:
          - File flat:        libreria_standard/matematica.py     ('matematica')
          - Pacchetto dir:    libreria_standard/dati/__init__.py  ('dati')
          - Sottopacchetto:   libreria_standard/dati/dataframe.py ('dati.dataframe')
        """
        percorso_lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "libreria_standard")

        # Determina i candidati possibili in ordine di priorità
        candidati = []
        if "." in nome:
            # Sottopacchetto: dati.dataframe → libreria_standard/dati/dataframe.py
            parti = nome.split(".")
            candidati.append(os.path.join(percorso_lib, *parti) + ".py")
        else:
            # 1. File flat:    libreria_standard/<nome>.py
            candidati.append(os.path.join(percorso_lib, nome + ".py"))
            # 2. Pacchetto:    libreria_standard/<nome>/__init__.py
            candidati.append(os.path.join(percorso_lib, nome, "__init__.py"))

        for percorso_mod in candidati:
            if os.path.exists(percorso_mod):
                import importlib.util
                nome_py = "dante_lib_" + nome.replace(".", "_")
                spec = importlib.util.spec_from_file_location(nome_py, percorso_mod)
                modulo_py = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(modulo_py)
                if hasattr(modulo_py, "crea_modulo"):
                    return modulo_py.crea_modulo(self)
                raise ErroreDante(f"il modulo '{nome}' non espone la funzione 'crea_modulo'", riga)

        return None

    def _carica_file_dante(self, percorso: str, nome: str, riga: int) -> ModuloDante:
        """Carica e interpreta un file .dante come modulo."""
        from dante_lexer  import Lexer
        from dante_parser import Parser

        with open(percorso, "r", encoding="utf-8") as f:
            sorgente = f.read()

        lexer   = Lexer(sorgente, percorso)
        tokens  = lexer.analizza()
        parser  = Parser(tokens)
        ast     = parser.analizza()

        env_modulo = Ambiente()
        interp_mod = Interprete(percorso)
        interp_mod.ambiente_globale = env_modulo
        interp_mod._registra_builtin()
        interp_mod.esegui(ast, env_modulo)

        return ModuloDante(nome=nome, attributi=env_modulo.variabili.copy())
