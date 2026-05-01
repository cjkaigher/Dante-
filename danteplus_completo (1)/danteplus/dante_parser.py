# dante_parser.py — Analizzatore Sintattico (Parser) per Dante+
# Trasforma la sequenza di Token in un Albero Sintattico Astratto (AST)

from dante_token import Token, TipoToken
from dante_ast import *


class ErroreSintattico(Exception):
    """Errore generato durante l'analisi sintattica."""
    def __init__(self, messaggio: str, riga: int):
        super().__init__(f"Errore sintattico alla riga {riga}: {messaggio}")
        self.riga = riga


class Parser:
    """
    Analizzatore sintattico per Dante+.
    Implementa un parser discendente ricorsivo (recursive descent).
    """

    def __init__(self, tokens: list[Token]):
        self.tokens    = [t for t in tokens if t.tipo != TipoToken.COMMENTO]
        self.posizione = 0
        self._no_ternario = False  # flag per disabilitare il ternario dentro comprensioni

    # ------------------------------------------------------------------ #
    #  Metodi di navigazione                                               #
    # ------------------------------------------------------------------ #

    def _corrente(self) -> Token:
        return self.tokens[self.posizione]

    def _prossimo(self) -> Token:
        if self.posizione + 1 < len(self.tokens):
            return self.tokens[self.posizione + 1]
        return self.tokens[-1]

    def _guarda(self, offset: int = 0) -> Token:
        idx = self.posizione + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def _avanza(self) -> Token:
        token = self.tokens[self.posizione]
        if self.posizione < len(self.tokens) - 1:
            self.posizione += 1
        return token

    def _consuma(self, tipo: TipoToken, messaggio: str = None) -> Token:
        """Consuma un token del tipo atteso, altrimenti lancia un errore."""
        token = self._corrente()
        if token.tipo != tipo:
            msg = messaggio or f"atteso '{tipo.name}', trovato '{token.tipo.name}' ('{token.valore}')"
            raise ErroreSintattico(msg, token.riga)
        return self._avanza()

    def _controlla(self, *tipi: TipoToken) -> bool:
        return self._corrente().tipo in tipi

    def _salta_nuove_righe(self):
        while self._controlla(TipoToken.NUOVA_RIGA, TipoToken.PUNTO_VIRGOLA):
            self._avanza()

    def _riga_corrente(self) -> int:
        return self._corrente().riga

    # ------------------------------------------------------------------ #
    #  Punto di ingresso                                                   #
    # ------------------------------------------------------------------ #

    def analizza(self) -> Programma:
        """Analizza l'intero programma e restituisce il nodo radice."""
        riga = self._riga_corrente()
        self._salta_nuove_righe()
        istruzioni = []
        while not self._controlla(TipoToken.FINE_FILE):
            istr = self._istruzione()
            if istr is not None:
                istruzioni.append(istr)
            self._salta_nuove_righe()
        return Programma(istruzioni=istruzioni, riga=riga)

    # ------------------------------------------------------------------ #
    #  Istruzioni                                                          #
    # ------------------------------------------------------------------ #

    def _istruzione(self) -> NodoAST:
        """Analizza una singola istruzione."""
        self._salta_nuove_righe()
        token = self._corrente()

        if token.tipo == TipoToken.VARIABILE:
            return self._dichiarazione_variabile()
        elif token.tipo == TipoToken.STAMPA:
            return self._istruzione_stampa()
        elif token.tipo == TipoToken.SE:
            return self._istruzione_se()
        elif token.tipo == TipoToken.PER:
            return self._ciclo_per()
        elif token.tipo == TipoToken.MENTRE:
            return self._ciclo_mentre()
        elif token.tipo == TipoToken.FUNZIONE:
            return self._dichiarazione_funzione()
        elif token.tipo == TipoToken.RITORNA:
            return self._istruzione_ritorna()
        elif token.tipo == TipoToken.INTERROMPI:
            self._avanza()
            return IstruzioneInterrompi(riga=token.riga)
        elif token.tipo == TipoToken.CONTINUA:
            self._avanza()
            return IstruzioneContinua(riga=token.riga)
        elif token.tipo == TipoToken.CLASSE:
            return self._dichiarazione_classe()
        elif token.tipo == TipoToken.PROVA:
            return self._istruzione_prova()
        elif token.tipo == TipoToken.LANCIA:
            return self._istruzione_lancia()
        elif token.tipo == TipoToken.IMPORTA:
            return self._istruzione_importa()
        elif token.tipo == TipoToken.DA_MODULO:
            return self._istruzione_importa_da()
        elif token.tipo == TipoToken.ELIMINA:
            return self._istruzione_elimina()
        elif token.tipo == TipoToken.ASSERISCI:
            return self._istruzione_asserisci()
        else:
            return self._istruzione_espressione_o_assegnazione()

    def _dichiarazione_variabile(self) -> DichiarazioneVariabile:
        riga = self._riga_corrente()
        self._consuma(TipoToken.VARIABILE)
        # Accetta anche parole chiave brevi come nomi di variabile (a, b, e, o, da, in)
        _KW_NOMI_VAR = {
            TipoToken.A, TipoToken.E, TipoToken.O, TipoToken.DA, TipoToken.IN,
        }
        if self._corrente().tipo in _KW_NOMI_VAR:
            nome_tok = self._avanza()
        else:
            nome_tok = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome variabile")
        self._consuma(TipoToken.ASSEGNA, "atteso '=' dopo il nome della variabile")
        valore = self._espressione()
        return DichiarazioneVariabile(nome=nome_tok.valore, valore=valore, riga=riga)

    def _istruzione_stampa(self) -> IstruzioneStampa:
        riga = self._riga_corrente()
        self._consuma(TipoToken.STAMPA)
        self._consuma(TipoToken.PARENTESI_APERTA, "attesa '(' dopo 'stampa'")
        argomenti = []
        sep = None
        fin = None

        if not self._controlla(TipoToken.PARENTESI_CHIUSA):
            argomenti.append(self._espressione())
            while self._controlla(TipoToken.VIRGOLA):
                self._avanza()
                # Gestione parametri sep= e fine=
                if self._controlla(TipoToken.IDENTIFICATORE) and self._corrente().valore in ("sep", "fine"):
                    nome_param = self._avanza().valore
                    self._consuma(TipoToken.ASSEGNA)
                    val = self._espressione()
                    if nome_param == "sep":
                        sep = val
                    else:
                        fin = val
                else:
                    argomenti.append(self._espressione())

        self._consuma(TipoToken.PARENTESI_CHIUSA, "attesa ')' dopo gli argomenti di 'stampa'")
        return IstruzioneStampa(argomenti=argomenti, separatore=sep, fine=fin, riga=riga)

    def _istruzione_se(self) -> IstruzioneSe:
        riga = self._riga_corrente()
        self._consuma(TipoToken.SE)
        condizione = self._espressione()
        self._consuma(TipoToken.ALLORA, "atteso 'allora' dopo la condizione del 'se'")
        self._salta_nuove_righe()

        corpo = self._blocco_istruzioni()
        rami_altrim = []
        corpo_altrim = []

        while self._controlla(TipoToken.ALTRIMENTI, TipoToken.ALTRIMENTI_SE):
            tok = self._avanza()
            # "altrimentise" (token unico) oppure "altrimenti se" (due token)
            if tok.tipo == TipoToken.ALTRIMENTI_SE or self._controlla(TipoToken.SE):
                if tok.tipo != TipoToken.ALTRIMENTI_SE:
                    self._avanza()  # consuma SE separato
                cond_altrim = self._espressione()
                self._consuma(TipoToken.ALLORA, "atteso 'allora' dopo la condizione di 'altrimenti se'")
                self._salta_nuove_righe()
                corpo_altrim_se = self._blocco_istruzioni()
                rami_altrim.append((cond_altrim, corpo_altrim_se))
            else:
                self._salta_nuove_righe()
                corpo_altrim = self._blocco_istruzioni()
                break

        self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere il blocco 'se'")
        return IstruzioneSe(
            condizione=condizione,
            corpo=corpo,
            rami_altrim=rami_altrim,
            corpo_altrim=corpo_altrim,
            riga=riga
        )

    def _ciclo_per(self) -> NodoAST:
        riga = self._riga_corrente()
        self._consuma(TipoToken.PER)
        # Accetta anche parole chiave come nome variabile del ciclo (classe, a, e, o, da, in, ecc.)
        _KW_NOMI_VAR = {
            TipoToken.A, TipoToken.E, TipoToken.O, TipoToken.DA, TipoToken.IN,
            TipoToken.CLASSE, TipoToken.ELIMINA, TipoToken.NON,
        }
        if self._corrente().tipo in _KW_NOMI_VAR:
            nome_var = self._avanza().valore
        else:
            nome_var = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome variabile nel ciclo 'per'").valore

        # Controlla se è "per x in lista" oppure "per x da 1 a 10"
        if self._controlla(TipoToken.IN):
            self._avanza()
            iterabile = self._espressione()
            self._salta_nuove_righe()
            corpo = self._blocco_istruzioni()
            self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere il ciclo 'per'")
            return CicloPerIn(variabile=nome_var, iterabile=iterabile, corpo=corpo, riga=riga)
        else:
            self._consuma(TipoToken.DA, "atteso 'da' nel ciclo 'per'")
            inizio = self._espressione()
            self._consuma(TipoToken.A, "atteso 'a' nel ciclo 'per'")
            fine_val = self._espressione()
            passo = None
            if self._controlla(TipoToken.PASSO):
                self._avanza()
                passo = self._espressione()
            self._salta_nuove_righe()
            corpo = self._blocco_istruzioni()
            self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere il ciclo 'per'")
            return CicloPer(
                variabile=nome_var,
                inizio=inizio,
                fine_val=fine_val,
                passo=passo,
                corpo=corpo,
                riga=riga
            )

    def _ciclo_mentre(self) -> CicloMentre:
        riga = self._riga_corrente()
        self._consuma(TipoToken.MENTRE)
        condizione = self._espressione()
        self._salta_nuove_righe()
        corpo = self._blocco_istruzioni()
        self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere il ciclo 'mentre'")
        return CicloMentre(condizione=condizione, corpo=corpo, riga=riga)

    def _dichiarazione_funzione(self) -> DichiarazioneFunzione:
        riga = self._riga_corrente()
        self._consuma(TipoToken.FUNZIONE)
        # Accetta qualsiasi token come nome di funzione (le parole chiave possono essere nomi di metodo)
        _KW_NOMI_FN = {
            TipoToken.ELIMINA, TipoToken.A, TipoToken.E, TipoToken.O, TipoToken.DA,
            TipoToken.IN, TipoToken.NON, TipoToken.SE_STESSO,
        }
        if self._corrente().tipo in _KW_NOMI_FN:
            nome = self._avanza().valore
        else:
            nome = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome funzione").valore
        self._consuma(TipoToken.PARENTESI_APERTA, "attesa '(' dopo il nome della funzione")
        parametri = self._lista_parametri()
        self._consuma(TipoToken.PARENTESI_CHIUSA, "attesa ')' dopo i parametri")
        self._salta_nuove_righe()
        corpo = self._blocco_istruzioni()
        self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere la funzione")
        return DichiarazioneFunzione(nome=nome, parametri=parametri, corpo=corpo, riga=riga)

    def _lista_parametri(self) -> list:
        """Analizza la lista di parametri di una funzione."""
        parametri = []
        if self._controlla(TipoToken.PARENTESI_CHIUSA):
            return parametri

        # Token che possono essere usati come nomi di parametro (incluse parole chiave brevi)
        NOMI_VALIDI_PARAM = {
            TipoToken.SE_STESSO, TipoToken.A, TipoToken.E, TipoToken.O,
            TipoToken.DA, TipoToken.IN, TipoToken.NON,
        }

        while True:
            # Accetta IDENTIFICATORE, SE_STESSO e alcune parole chiave brevi come nomi di parametro
            if self._controlla(TipoToken.SE_STESSO):
                nome = self._avanza().valore  # 'sestesso'
            elif self._corrente().tipo in NOMI_VALIDI_PARAM:
                nome = self._avanza().valore
            else:
                nome = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome parametro").valore
            default = None
            if self._controlla(TipoToken.ASSEGNA):
                self._avanza()
                default = self._espressione()
            parametri.append((nome, default))
            if not self._controlla(TipoToken.VIRGOLA):
                break
            self._avanza()

        return parametri

    def _istruzione_ritorna(self) -> IstruzioneRitorna:
        riga = self._riga_corrente()
        self._consuma(TipoToken.RITORNA)
        valore = None
        if not self._controlla(TipoToken.NUOVA_RIGA, TipoToken.FINE_FILE, TipoToken.FINE):
            valore = self._espressione()
        return IstruzioneRitorna(valore=valore, riga=riga)

    def _dichiarazione_classe(self) -> DichiarazioneClasse:
        riga = self._riga_corrente()
        self._consuma(TipoToken.CLASSE)
        nome = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome classe").valore
        genitore = None
        if self._controlla(TipoToken.EREDITA):
            self._avanza()
            genitore = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome classe genitore").valore
        self._salta_nuove_righe()
        corpo = self._blocco_istruzioni()
        self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere la classe")
        return DichiarazioneClasse(nome=nome, genitore=genitore, corpo=corpo, riga=riga)

    def _istruzione_prova(self) -> IstruzioneProva:
        riga = self._riga_corrente()
        self._consuma(TipoToken.PROVA)
        self._salta_nuove_righe()
        corpo = self._blocco_istruzioni()
        rami_cattura = []
        corpo_infine = []

        while self._controlla(TipoToken.CATTURA):
            self._avanza()
            tipo_errore = None
            nome_var = "errore"
            if self._controlla(TipoToken.IDENTIFICATORE):
                tipo_errore = self._avanza().valore
                if self._controlla(TipoToken.COME):
                    self._avanza()
                    # Accetta qualsiasi identificatore, incluso 'e' (che è anche operatore)
                    if self._controlla(TipoToken.IDENTIFICATORE):
                        nome_var = self._avanza().valore
                    elif self._controlla(TipoToken.E):  # 'e' è anche operatore logico
                        nome_var = self._avanza().valore
                    else:
                        nome_var = self._consuma(TipoToken.IDENTIFICATORE).valore
            self._salta_nuove_righe()
            corpo_cat = self._blocco_istruzioni()
            rami_cattura.append((tipo_errore, nome_var, corpo_cat))

        if self._controlla(TipoToken.INFINE):
            self._avanza()
            self._salta_nuove_righe()
            corpo_infine = self._blocco_istruzioni()

        self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere il blocco 'prova'")
        return IstruzioneProva(corpo=corpo, rami_cattura=rami_cattura, corpo_infine=corpo_infine, riga=riga)

    def _istruzione_lancia(self) -> IstruzioneLancia:
        riga = self._riga_corrente()
        self._consuma(TipoToken.LANCIA)
        errore = self._espressione()
        return IstruzioneLancia(errore=errore, riga=riga)

    def _istruzione_importa(self) -> IstruzioneImporta:
        riga = self._riga_corrente()
        self._consuma(TipoToken.IMPORTA)
        modulo = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome modulo").valore
        # Supporta moduli con punto: matematica.avanzata
        while self._controlla(TipoToken.PUNTO):
            self._avanza()
            parte = self._consuma(TipoToken.IDENTIFICATORE).valore
            modulo += "." + parte
        alias = None
        if self._controlla(TipoToken.COME):
            self._avanza()
            alias = self._consuma(TipoToken.IDENTIFICATORE).valore
        return IstruzioneImporta(modulo=modulo, alias=alias, riga=riga)

    def _istruzione_importa_da(self) -> IstruzioneImportaDa:
        riga = self._riga_corrente()
        self._consuma(TipoToken.DA_MODULO)
        modulo = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome modulo").valore
        # Supporta sottopacchetti: da dati.dataframe importa ...
        while self._controlla(TipoToken.PUNTO):
            self._avanza()
            parte = self._consuma(TipoToken.IDENTIFICATORE).valore
            modulo += "." + parte
        self._consuma(TipoToken.IMPORTA, "atteso 'importa' dopo il nome del modulo")
        nomi = []
        while True:
            nome = self._consuma(TipoToken.IDENTIFICATORE).valore
            alias = None
            if self._controlla(TipoToken.COME):
                self._avanza()
                alias = self._consuma(TipoToken.IDENTIFICATORE).valore
            nomi.append((nome, alias))
            if not self._controlla(TipoToken.VIRGOLA):
                break
            self._avanza()
        return IstruzioneImportaDa(modulo=modulo, nomi=nomi, riga=riga)

    def _istruzione_elimina(self) -> IstruzioneElimina:
        riga = self._riga_corrente()
        self._consuma(TipoToken.ELIMINA)
        target = self._espressione()
        return IstruzioneElimina(target=target, riga=riga)

    def _istruzione_asserisci(self) -> IstruzioneAsserzione:
        riga = self._riga_corrente()
        self._consuma(TipoToken.ASSERISCI)
        condizione = self._espressione()
        messaggio = None
        if self._controlla(TipoToken.VIRGOLA):
            self._avanza()
            messaggio = self._espressione()
        return IstruzioneAsserzione(condizione=condizione, messaggio=messaggio, riga=riga)

    def _istruzione_espressione_o_assegnazione(self) -> NodoAST:
        """Analizza un'espressione che potrebbe essere un'assegnazione."""
        riga = self._riga_corrente()
        expr = self._espressione()

        # Assegnazione multipla: a, b = 1, 2  oppure  a, b = b, a
        if self._controlla(TipoToken.VIRGOLA):
            destinazioni = [expr]
            while self._controlla(TipoToken.VIRGOLA):
                self._avanza()
                destinazioni.append(self._espressione())
            self._consuma(TipoToken.ASSEGNA, "atteso '=' nell'assegnazione multipla")
            valori = [self._espressione()]
            while self._controlla(TipoToken.VIRGOLA):
                self._avanza()
                valori.append(self._espressione())
            return AssegnazioneMolteplice(destinazioni=destinazioni, valori=valori, riga=riga)

        # Assegnazione semplice o composta
        operatori_assegna = {
            TipoToken.ASSEGNA:           "=",
            TipoToken.PIU_UGUALE:        "+=",
            TipoToken.MENO_UGUALE:       "-=",
            TipoToken.MOLTIPLICA_UGUALE: "*=",
            TipoToken.DIVIDI_UGUALE:     "/=",
        }
        if self._corrente().tipo in operatori_assegna:
            op = operatori_assegna[self._avanza().tipo]
            valore = self._espressione()
            return Assegnazione(destinazione=expr, valore=valore, operatore=op, riga=riga)

        return IstruzioneEspressione(espressione=expr, riga=riga)

    def _blocco_istruzioni(self) -> list:
        """Analizza un blocco di istruzioni fino a fine/altrimenti/cattura/infine."""
        istruzioni = []
        TERMINATORI = {
            TipoToken.FINE, TipoToken.ALTRIMENTI, TipoToken.ALTRIMENTI_SE,
            TipoToken.CATTURA, TipoToken.INFINE, TipoToken.FINE_FILE
        }
        self._salta_nuove_righe()
        while self._corrente().tipo not in TERMINATORI:
            istr = self._istruzione()
            if istr is not None:
                istruzioni.append(istr)
            self._salta_nuove_righe()
        return istruzioni

    # ------------------------------------------------------------------ #
    #  Espressioni (precedenza crescente)                                  #
    # ------------------------------------------------------------------ #

    def _espressione(self) -> NodoAST:
        """Analizza un'espressione, inclusa quella ternaria: valore se condizione altrimenti altro."""
        expr = self._espressione_o()
        # Espressione ternaria: expr SE condizione ALTRIMENTI altro
        # Disabilitata quando _no_ternario=True (es. dentro comprensioni di lista)
        if not self._no_ternario and self._controlla(TipoToken.SE):
            self._avanza()
            condizione = self._espressione_o()
            self._consuma(TipoToken.ALTRIMENTI, "atteso 'altrimenti' nell'espressione ternaria")
            alternativa = self._espressione_o()
            from dante_ast import EspressioneTernaria
            return EspressioneTernaria(condizione=condizione, valore_vero=expr, valore_falso=alternativa, riga=self._riga_corrente())
        return expr

    def _espressione_o(self) -> NodoAST:
        riga = self._riga_corrente()
        sinistra = self._espressione_e()
        while self._controlla(TipoToken.O):
            self._avanza()
            destra = self._espressione_e()
            sinistra = OperazioneBinaria(sinistra=sinistra, operatore="o", destra=destra, riga=riga)
        return sinistra

    def _espressione_e(self) -> NodoAST:
        riga = self._riga_corrente()
        sinistra = self._espressione_non()
        while self._controlla(TipoToken.E):
            self._avanza()
            destra = self._espressione_non()
            sinistra = OperazioneBinaria(sinistra=sinistra, operatore="e", destra=destra, riga=riga)
        return sinistra

    def _espressione_non(self) -> NodoAST:
        riga = self._riga_corrente()
        if self._controlla(TipoToken.NON):
            self._avanza()
            operando = self._espressione_non()
            return OperazioneUnaria(operatore="non", operando=operando, riga=riga)
        return self._espressione_confronto()

    def _espressione_confronto(self) -> NodoAST:
        riga = self._riga_corrente()
        sinistra = self._espressione_in()

        OPERATORI_CONFRONTO = {
            TipoToken.UGUALE:          "==",
            TipoToken.DIVERSO:         "!=",
            TipoToken.MINORE:          "<",
            TipoToken.MAGGIORE:        ">",
            TipoToken.MINORE_UGUALE:   "<=",
            TipoToken.MAGGIORE_UGUALE: ">=",
        }
        if self._corrente().tipo not in OPERATORI_CONFRONTO:
            return sinistra

        # Raccoglie tutta la catena per supportare a < b < c
        termini = [sinistra]
        operatori = []
        while self._corrente().tipo in OPERATORI_CONFRONTO:
            operatori.append(OPERATORI_CONFRONTO[self._avanza().tipo])
            termini.append(self._espressione_in())

        if len(operatori) == 1:
            return OperazioneBinaria(sinistra=termini[0], operatore=operatori[0], destra=termini[1], riga=riga)

        # a < b < c  →  (a < b) e (b < c)
        parti = [
            OperazioneBinaria(sinistra=termini[i], operatore=operatori[i], destra=termini[i + 1], riga=riga)
            for i in range(len(operatori))
        ]
        risultato = parti[0]
        for parte in parti[1:]:
            risultato = OperazioneBinaria(sinistra=risultato, operatore="e", destra=parte, riga=riga)
        return risultato

    def _espressione_in(self) -> NodoAST:
        riga = self._riga_corrente()
        sinistra = self._espressione_addizione()
        if self._controlla(TipoToken.IN):
            self._avanza()
            contenitore = self._espressione_addizione()
            return EspressioneIn(elemento=sinistra, contenitore=contenitore, negato=False, riga=riga)
        if self._controlla(TipoToken.NON_IN):
            self._avanza()
            contenitore = self._espressione_addizione()
            return EspressioneIn(elemento=sinistra, contenitore=contenitore, negato=True, riga=riga)
        return sinistra

    def _espressione_addizione(self) -> NodoAST:
        riga = self._riga_corrente()
        sinistra = self._espressione_moltiplicazione()
        while self._controlla(TipoToken.PIU, TipoToken.MENO):
            op = "+" if self._corrente().tipo == TipoToken.PIU else "-"
            self._avanza()
            destra = self._espressione_moltiplicazione()
            sinistra = OperazioneBinaria(sinistra=sinistra, operatore=op, destra=destra, riga=riga)
        return sinistra

    def _espressione_moltiplicazione(self) -> NodoAST:
        riga = self._riga_corrente()
        sinistra = self._espressione_potenza()
        OPS = {
            TipoToken.MOLTIPLICA:   "*",
            TipoToken.DIVIDI:       "/",
            TipoToken.MODULO:       "%",
            TipoToken.DIVIDI_INTERO: "//",
        }
        while self._corrente().tipo in OPS:
            op = OPS[self._avanza().tipo]
            destra = self._espressione_potenza()
            sinistra = OperazioneBinaria(sinistra=sinistra, operatore=op, destra=destra, riga=riga)
        return sinistra

    def _espressione_potenza(self) -> NodoAST:
        riga = self._riga_corrente()
        base = self._espressione_unaria()
        if self._controlla(TipoToken.POTENZA):
            self._avanza()
            esponente = self._espressione_potenza()  # associatività destra
            return OperazioneBinaria(sinistra=base, operatore="**", destra=esponente, riga=riga)
        return base

    def _espressione_unaria(self) -> NodoAST:
        riga = self._riga_corrente()
        if self._controlla(TipoToken.MENO):
            self._avanza()
            operando = self._espressione_unaria()
            return OperazioneUnaria(operatore="-", operando=operando, riga=riga)
        if self._controlla(TipoToken.PIU):
            self._avanza()
            return self._espressione_unaria()
        return self._espressione_postfissa()

    def _espressione_postfissa(self) -> NodoAST:
        """Gestisce chiamate a funzione, accesso attributi e indici."""
        riga = self._riga_corrente()
        expr = self._espressione_primaria()

        while True:
            if self._controlla(TipoToken.PARENTESI_APERTA):
                # Chiamata a funzione
                self._avanza()
                argomenti, kwargs = self._lista_argomenti()
                self._consuma(TipoToken.PARENTESI_CHIUSA, "attesa ')' dopo gli argomenti")
                expr = ChiamateFunzione(funzione=expr, argomenti=argomenti, kwargs=kwargs, riga=riga)

            elif self._controlla(TipoToken.PUNTO):
                # Accesso attributo — accetta anche parole chiave come nomi di attributo
                self._avanza()
                tok_attr = self._corrente()
                if tok_attr.tipo == TipoToken.IDENTIFICATORE or tok_attr.tipo in (
                    TipoToken.ELIMINA, TipoToken.FINE, TipoToken.MENTRE,
                    TipoToken.STAMPA, TipoToken.RITORNA, TipoToken.IMPORTA,
                    TipoToken.FUNZIONE, TipoToken.CLASSE, TipoToken.VARIABILE,
                    TipoToken.PROVA, TipoToken.CATTURA, TipoToken.LANCIA,
                    TipoToken.INFINE, TipoToken.SE, TipoToken.PER, TipoToken.DA,
                    TipoToken.A, TipoToken.E, TipoToken.O, TipoToken.NON,
                    TipoToken.VERO, TipoToken.FALSO, TipoToken.NULLA,
                    TipoToken.INTERROMPI, TipoToken.CONTINUA, TipoToken.IN,
                    TipoToken.COME, TipoToken.NUOVO, TipoToken.EREDITA,
                    TipoToken.ALTRIMENTI, TipoToken.ALLORA, TipoToken.PASSO,
                ):
                    attributo = self._avanza().valore
                else:
                    raise ErroreSintattico("atteso nome attributo", tok_attr.riga)
                expr = AccessoAttributo(oggetto=expr, attributo=attributo, riga=riga)

            elif self._controlla(TipoToken.QUADRA_APERTA):
                # Accesso indice
                self._avanza()
                indice = self._espressione()
                self._consuma(TipoToken.QUADRA_CHIUSA, "attesa ']' dopo l'indice")
                expr = AccessoIndice(oggetto=expr, indice=indice, riga=riga)
            else:
                break

        return expr

    def _lista_argomenti(self) -> tuple[list, list]:
        """Analizza la lista di argomenti di una chiamata a funzione.
        Supporta la continuazione su più righe dentro le parentesi."""
        argomenti = []
        kwargs = []
        # Salta le nuove righe iniziali dentro la parentesi
        self._salta_nuove_righe()
        if self._controlla(TipoToken.PARENTESI_CHIUSA):
            return argomenti, kwargs

        while True:
            # Salta le nuove righe prima di ogni argomento
            self._salta_nuove_righe()
            if self._controlla(TipoToken.PARENTESI_CHIUSA):
                break
            # Controlla se è un argomento nominato (kwarg)
            if (self._controlla(TipoToken.IDENTIFICATORE) and
                    self._guarda(1).tipo == TipoToken.ASSEGNA):
                nome = self._avanza().valore
                self._avanza()  # consuma '='
                val = self._espressione()
                kwargs.append((nome, val))
            else:
                argomenti.append(self._espressione())

            # Salta nuove righe dopo ogni argomento
            self._salta_nuove_righe()
            if not self._controlla(TipoToken.VIRGOLA):
                break
            self._avanza()

        return argomenti, kwargs

    def _espressione_primaria(self) -> NodoAST:
        """Analizza le espressioni primarie (letterali, identificatori, ecc.)."""
        riga = self._riga_corrente()
        token = self._corrente()

        if token.tipo == TipoToken.NUMERO_INTERO:
            self._avanza()
            return LiteraleIntero(valore=token.valore, riga=riga)

        if token.tipo == TipoToken.NUMERO_DECIMALE:
            self._avanza()
            return LiteraleDecimale(valore=token.valore, riga=riga)

        if token.tipo == TipoToken.TESTO:
            self._avanza()
            # Concatenazione implicita di stringhe adiacenti
            valore = token.valore
            while self._controlla(TipoToken.TESTO):
                valore += self._avanza().valore
            return LiteraleTesto(valore=valore, riga=riga)

        # F-string: f"testo {espressione}"
        if token.tipo == TipoToken.FSTRING:
            self._avanza()
            return self._analizza_fstring(token)

        if token.tipo == TipoToken.VERO:
            self._avanza()
            return LiteraleBooleano(valore=True, riga=riga)

        if token.tipo == TipoToken.FALSO:
            self._avanza()
            return LiteraleBooleano(valore=False, riga=riga)

        if token.tipo == TipoToken.NULLA:
            self._avanza()
            return LiteraleNulla(riga=riga)

        if token.tipo == TipoToken.IDENTIFICATORE:
            self._avanza()
            return Identificatore(nome=token.valore, riga=riga)

        if token.tipo == TipoToken.SE_STESSO:
            self._avanza()
            return Identificatore(nome="sestesso", riga=riga)

        # Permetti l'uso di parole chiave come identificatori in contesti di espressione
        # Questo gestisce casi come: variabili 'classe', 'a', 'b', 'e', 'o', 'da', 'in' usate come nomi
        _KW_COME_IDENT = {
            TipoToken.E, TipoToken.O, TipoToken.A, TipoToken.DA, TipoToken.IN,
            TipoToken.CLASSE, TipoToken.ELIMINA, TipoToken.NON,
        }
        if token.tipo in _KW_COME_IDENT:
            self._avanza()
            return Identificatore(nome=token.valore, riga=riga)

        if token.tipo == TipoToken.NUOVO:
            return self._creazione_oggetto()

        # Funzione anonima (lambda): funzione(params) corpo fine
        if token.tipo == TipoToken.FUNZIONE:
            self._avanza()
            self._consuma(TipoToken.PARENTESI_APERTA, "attesa '(' dopo 'funzione' anonima")
            parametri = self._lista_parametri()
            self._consuma(TipoToken.PARENTESI_CHIUSA, "attesa ')' dopo i parametri")
            self._salta_nuove_righe()
            corpo = self._blocco_istruzioni()
            self._consuma(TipoToken.FINE, "atteso 'fine' per chiudere la funzione anonima")
            return DichiarazioneFunzione(nome=None, parametri=parametri, corpo=corpo, riga=riga)

        if token.tipo == TipoToken.PARENTESI_APERTA:
            self._avanza()
            expr = self._espressione()
            self._consuma(TipoToken.PARENTESI_CHIUSA, "attesa ')' di chiusura")
            return expr

        if token.tipo == TipoToken.QUADRA_APERTA:
            return self._literal_lista_o_comprensione()

        if token.tipo == TipoToken.GRAFFA_APERTA:
            return self._literal_dizionario()

        raise ErroreSintattico(
            f"Espressione non valida: token '{token.tipo.name}' ('{token.valore}')",
            riga
        )

    def _analizza_fstring(self, token) -> FStringNodo:
        """Analizza il template di una f-string e costruisce il nodo FStringNodo."""
        import re
        template = token.valore
        riga = token.riga
        parti = []
        pos = 0
        while pos < len(template):
            # Cerca la prossima { }
            inizio = template.find('{', pos)
            if inizio == -1:
                # Resto del testo senza espressioni
                if pos < len(template):
                    parti.append(('testo', LiteraleTesto(valore=template[pos:], riga=riga)))
                break
            # Testo prima della {
            if inizio > pos:
                parti.append(('testo', LiteraleTesto(valore=template[pos:inizio], riga=riga)))
            # Trova la }
            fine = template.find('}', inizio + 1)
            if fine == -1:
                # Nessuna chiusura — tratta come testo
                parti.append(('testo', LiteraleTesto(valore=template[inizio:], riga=riga)))
                break
            # Espressione dentro { }
            codice_expr = template[inizio+1:fine].strip()
            try:
                from dante_lexer import Lexer
                from dante_parser import Parser as _P
                lx = Lexer(codice_expr, '<fstring>')
                tk = lx.analizza()
                pr = _P(tk)
                nodo_expr = pr._espressione()
                parti.append(('espressione', nodo_expr))
            except Exception:
                # Fallback: tratta come testo grezzo
                parti.append(('testo', LiteraleTesto(valore='{' + codice_expr + '}', riga=riga)))
            pos = fine + 1
        return FStringNodo(parti=parti, riga=riga)

    def _literal_lista_o_comprensione(self) -> NodoAST:
        """Analizza una lista letterale o una comprensione di lista."""
        riga = self._riga_corrente()
        self._consuma(TipoToken.QUADRA_APERTA)
        self._salta_nuove_righe()
        if self._controlla(TipoToken.QUADRA_CHIUSA):
            self._avanza()
            return LiteraleLista(elementi=[], riga=riga)

        # Analizza il primo elemento
        primo = self._espressione()
        self._salta_nuove_righe()

        # Controlla se è una comprensione: [expr per var in iterabile se cond]
        if self._controlla(TipoToken.PER):
            self._avanza()  # consuma 'per'
            # Nome variabile (accetta anche parole chiave brevi)
            _KW_VAR = {TipoToken.A, TipoToken.E, TipoToken.O, TipoToken.DA, TipoToken.IN, TipoToken.CLASSE}
            if self._corrente().tipo in _KW_VAR:
                nome_var = self._avanza().valore
            else:
                nome_var = self._consuma(TipoToken.IDENTIFICATORE, "atteso nome variabile nella comprensione").valore
            self._consuma(TipoToken.IN, "atteso 'in' nella comprensione di lista")
            # Disabilita il ternario per l'iterabile (il 'se' dopo è il filtro, non ternario)
            self._no_ternario = True
            iterabile = self._espressione()
            self._no_ternario = False
            # Condizione opzionale: se ...
            condizione = None
            if self._controlla(TipoToken.SE):
                self._avanza()
                condizione = self._espressione()
            self._salta_nuove_righe()
            self._consuma(TipoToken.QUADRA_CHIUSA, "attesa ']' per chiudere la comprensione")
            return ComprensioneLista(
                espressione=primo, variabile=nome_var,
                iterabile=iterabile, condizione=condizione, riga=riga
            )

        # Altrimenti è una lista normale
        elementi = [primo]
        while self._controlla(TipoToken.VIRGOLA):
            self._avanza()
            self._salta_nuove_righe()
            if self._controlla(TipoToken.QUADRA_CHIUSA):
                break
            elementi.append(self._espressione())
        self._salta_nuove_righe()
        self._consuma(TipoToken.QUADRA_CHIUSA, "attesa ']' per chiudere la lista")
        return LiteraleLista(elementi=elementi, riga=riga)

    def _creazione_oggetto(self) -> CreazioneOggetto:
        riga = self._riga_corrente()
        self._consuma(TipoToken.NUOVO)
        classe = self._espressione_postfissa_semplice()
        self._consuma(TipoToken.PARENTESI_APERTA, "attesa '(' dopo il nome della classe")
        argomenti, _ = self._lista_argomenti()
        self._consuma(TipoToken.PARENTESI_CHIUSA, "attesa ')' dopo gli argomenti")
        return CreazioneOggetto(classe=classe, argomenti=argomenti, riga=riga)

    def _espressione_postfissa_semplice(self) -> NodoAST:
        """Versione semplificata per nomi di classe con punto."""
        riga = self._riga_corrente()
        nome = self._consuma(TipoToken.IDENTIFICATORE).valore
        expr = Identificatore(nome=nome, riga=riga)
        while self._controlla(TipoToken.PUNTO):
            self._avanza()
            attributo = self._consuma(TipoToken.IDENTIFICATORE).valore
            expr = AccessoAttributo(oggetto=expr, attributo=attributo, riga=riga)
        return expr

    def _literal_lista(self) -> LiteraleLista:
        riga = self._riga_corrente()
        self._consuma(TipoToken.QUADRA_APERTA)
        elementi = []
        self._salta_nuove_righe()
        if not self._controlla(TipoToken.QUADRA_CHIUSA):
            elementi.append(self._espressione())
            while self._controlla(TipoToken.VIRGOLA):
                self._avanza()
                self._salta_nuove_righe()
                if self._controlla(TipoToken.QUADRA_CHIUSA):
                    break
                elementi.append(self._espressione())
        self._salta_nuove_righe()
        self._consuma(TipoToken.QUADRA_CHIUSA, "attesa ']' per chiudere la lista")
        return LiteraleLista(elementi=elementi, riga=riga)

    def _literal_dizionario(self) -> LiteraleDizionario:
        riga = self._riga_corrente()
        self._consuma(TipoToken.GRAFFA_APERTA)
        coppie = []
        self._salta_nuove_righe()
        if not self._controlla(TipoToken.GRAFFA_CHIUSA):
            chiave = self._espressione()
            self._consuma(TipoToken.DUE_PUNTI, "atteso ':' nel dizionario")
            valore = self._espressione()
            coppie.append((chiave, valore))
            while self._controlla(TipoToken.VIRGOLA):
                self._avanza()
                self._salta_nuove_righe()
                if self._controlla(TipoToken.GRAFFA_CHIUSA):
                    break
                chiave = self._espressione()
                self._consuma(TipoToken.DUE_PUNTI, "atteso ':' nel dizionario")
                valore = self._espressione()
                coppie.append((chiave, valore))
        self._salta_nuove_righe()
        self._consuma(TipoToken.GRAFFA_CHIUSA, "attesa '}' per chiudere il dizionario")
        return LiteraleDizionario(coppie=coppie, riga=riga)
