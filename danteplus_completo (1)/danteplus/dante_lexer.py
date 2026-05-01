# dante_lexer.py — Analizzatore Lessicale (Lexer) per Dante+
# Converte il codice sorgente in una sequenza di Token

from dante_token import Token, TipoToken, PAROLE_CHIAVE


class ErroreLessicale(Exception):
    """Errore generato durante l'analisi lessicale."""
    def __init__(self, messaggio: str, riga: int, colonna: int):
        super().__init__(f"Errore lessicale alla riga {riga}, colonna {colonna}: {messaggio}")
        self.riga    = riga
        self.colonna = colonna


class Lexer:
    """
    Analizzatore lessicale per Dante+.
    Trasforma il testo sorgente in una lista di Token.
    """

    def __init__(self, sorgente: str, nome_file: str = "<sorgente>"):
        self.sorgente   = sorgente
        self.nome_file  = nome_file
        self.posizione  = 0
        self.riga       = 1
        self.colonna    = 1
        self.tokens: list[Token] = []

    # ------------------------------------------------------------------ #
    #  Metodi di navigazione                                               #
    # ------------------------------------------------------------------ #

    def _corrente(self) -> str:
        """Restituisce il carattere corrente senza avanzare."""
        if self.posizione >= len(self.sorgente):
            return ""
        return self.sorgente[self.posizione]

    def _prossimo(self) -> str:
        """Restituisce il carattere successivo senza avanzare."""
        if self.posizione + 1 >= len(self.sorgente):
            return ""
        return self.sorgente[self.posizione + 1]

    def _avanza(self) -> str:
        """Consuma il carattere corrente e avanza di una posizione."""
        carattere = self.sorgente[self.posizione]
        self.posizione += 1
        if carattere == "\n":
            self.riga   += 1
            self.colonna = 1
        else:
            self.colonna += 1
        return carattere

    def _aggiungi_token(self, tipo: TipoToken, valore=None):
        self.tokens.append(Token(tipo, valore, self.riga, self.colonna))

    # ------------------------------------------------------------------ #
    #  Metodo principale                                                   #
    # ------------------------------------------------------------------ #

    def analizza(self) -> list[Token]:
        """Esegue l'analisi lessicale e restituisce la lista di token."""
        while self.posizione < len(self.sorgente):
            self._prossimo_token()

        self._aggiungi_token(TipoToken.FINE_FILE, None)
        return self.tokens

    # ------------------------------------------------------------------ #
    #  Riconoscimento dei token                                            #
    # ------------------------------------------------------------------ #

    def _prossimo_token(self):
        riga_corrente    = self.riga
        colonna_corrente = self.colonna
        c = self._corrente()

        # Spazi e tabulazioni (ignorati)
        if c in (" ", "\t", "\r"):
            self._avanza()
            return

        # Nuova riga
        if c == "\n":
            self._avanza()
            # Emetti NUOVA_RIGA solo se l'ultimo token non è già una nuova riga
            if self.tokens and self.tokens[-1].tipo != TipoToken.NUOVA_RIGA:
                self.tokens.append(Token(TipoToken.NUOVA_RIGA, "\n", riga_corrente, colonna_corrente))
            return

        # Commento
        if c == "#":
            while self._corrente() and self._corrente() != "\n":
                self._avanza()
            return

        # Stringhe con doppi apici
        if c == '"':
            self._leggi_stringa('"', riga_corrente, colonna_corrente)
            return

        # Stringhe con apici singoli
        if c == "'":
            self._leggi_stringa("'", riga_corrente, colonna_corrente)
            return

        # F-string: f"testo {espressione}"
        if c in ('f', 'F') and self._prossimo() in ('"', "'"):
            self._avanza()  # consuma 'f'
            self._leggi_fstring(self._corrente(), riga_corrente, colonna_corrente)
            return

        # Numeri
        if c.isdigit():
            self._leggi_numero(riga_corrente, colonna_corrente)
            return

        # Identificatori e parole chiave
        if c.isalpha() or c == "_":
            self._leggi_identificatore(riga_corrente, colonna_corrente)
            return

        # Operatori e punteggiatura
        self._leggi_operatore(c, riga_corrente, colonna_corrente)

    def _leggi_fstring(self, delimitatore: str, riga: int, colonna: int):
        """Legge una f-string e la tokenizza come FSTRING con il contenuto grezzo."""
        self._avanza()  # consuma il delimitatore di apertura
        contenuto = []
        while self._corrente() and self._corrente() != delimitatore:
            if self._corrente() == '\\' and self._prossimo() == delimitatore:
                self._avanza()
                contenuto.append(self._avanza())
            elif self._corrente() == '\\' and self._prossimo() == 'n':
                self._avanza(); self._avanza()
                contenuto.append('\n')
            elif self._corrente() == '\\' and self._prossimo() == 't':
                self._avanza(); self._avanza()
                contenuto.append('\t')
            else:
                contenuto.append(self._avanza())

        if not self._corrente():
            raise ErroreLessicale("F-string non chiusa", riga, colonna)

        self._avanza()  # consuma il delimitatore di chiusura
        # Il valore del token FSTRING è il template grezzo (con {expr})
        self.tokens.append(Token(TipoToken.FSTRING, "".join(contenuto), riga, colonna))

    def _leggi_stringa(self, delimitatore: str, riga: int, colonna: int):
        """Legge una stringa delimitata da apici singoli o doppi."""
        self._avanza()  # consuma il delimitatore di apertura
        contenuto = []
        while self._corrente() and self._corrente() != delimitatore:
            if self._corrente() == "\\":
                self._avanza()
                escape = self._avanza()
                mappa_escape = {
                    "n": "\n", "t": "\t", "r": "\r",
                    "\\": "\\", '"': '"', "'": "'"
                }
                contenuto.append(mappa_escape.get(escape, escape))
            else:
                contenuto.append(self._avanza())

        if not self._corrente():
            raise ErroreLessicale("Stringa non chiusa", riga, colonna)

        self._avanza()  # consuma il delimitatore di chiusura
        self.tokens.append(Token(TipoToken.TESTO, "".join(contenuto), riga, colonna))

    def _leggi_numero(self, riga: int, colonna: int):
        """Legge un numero intero o decimale."""
        cifre = []
        while self._corrente().isdigit():
            cifre.append(self._avanza())

        if self._corrente() == "." and self._prossimo().isdigit():
            cifre.append(self._avanza())  # punto decimale
            while self._corrente().isdigit():
                cifre.append(self._avanza())
            self.tokens.append(Token(TipoToken.NUMERO_DECIMALE, float("".join(cifre)), riga, colonna))
        else:
            self.tokens.append(Token(TipoToken.NUMERO_INTERO, int("".join(cifre)), riga, colonna))

    def _leggi_identificatore(self, riga: int, colonna: int):
        """Legge un identificatore o una parola chiave."""
        caratteri = []
        while self._corrente() and (self._corrente().isalnum() or self._corrente() in ("_",)):
            caratteri.append(self._avanza())

        parola = "".join(caratteri)
        parola_lower = parola.lower()

        # Gestione speciale per "altrimenti se" come due parole
        tipo = PAROLE_CHIAVE.get(parola_lower)
        if tipo:
            self.tokens.append(Token(tipo, parola, riga, colonna))
        else:
            self.tokens.append(Token(TipoToken.IDENTIFICATORE, parola, riga, colonna))

    def _leggi_operatore(self, c: str, riga: int, colonna: int):
        """Legge operatori e simboli di punteggiatura."""
        self._avanza()

        # Operatori a due caratteri
        n = self._corrente()

        if c == "=" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.UGUALE, "==", riga, colonna))
        elif c == "!" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.DIVERSO, "!=", riga, colonna))
        elif c == "<" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.MINORE_UGUALE, "<=", riga, colonna))
        elif c == ">" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.MAGGIORE_UGUALE, ">=", riga, colonna))
        elif c == "+" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.PIU_UGUALE, "+=", riga, colonna))
        elif c == "-" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.MENO_UGUALE, "-=", riga, colonna))
        elif c == "*" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.MOLTIPLICA_UGUALE, "*=", riga, colonna))
        elif c == "/" and n == "=":
            self._avanza()
            self.tokens.append(Token(TipoToken.DIVIDI_UGUALE, "/=", riga, colonna))
        elif c == "*" and n == "*":
            self._avanza()
            self.tokens.append(Token(TipoToken.POTENZA, "**", riga, colonna))
        elif c == "/" and n == "/":
            self._avanza()
            self.tokens.append(Token(TipoToken.DIVIDI_INTERO, "//", riga, colonna))
        elif c == "-" and n == ">":
            self._avanza()
            self.tokens.append(Token(TipoToken.FRECCIA, "->", riga, colonna))

        # Operatori a un carattere
        elif c == "=":
            self.tokens.append(Token(TipoToken.ASSEGNA, "=", riga, colonna))
        elif c == "+":
            self.tokens.append(Token(TipoToken.PIU, "+", riga, colonna))
        elif c == "-":
            self.tokens.append(Token(TipoToken.MENO, "-", riga, colonna))
        elif c == "*":
            self.tokens.append(Token(TipoToken.MOLTIPLICA, "*", riga, colonna))
        elif c == "/":
            self.tokens.append(Token(TipoToken.DIVIDI, "/", riga, colonna))
        elif c == "%":
            self.tokens.append(Token(TipoToken.MODULO, "%", riga, colonna))
        elif c == "<":
            self.tokens.append(Token(TipoToken.MINORE, "<", riga, colonna))
        elif c == ">":
            self.tokens.append(Token(TipoToken.MAGGIORE, ">", riga, colonna))
        elif c == "(":
            self.tokens.append(Token(TipoToken.PARENTESI_APERTA, "(", riga, colonna))
        elif c == ")":
            self.tokens.append(Token(TipoToken.PARENTESI_CHIUSA, ")", riga, colonna))
        elif c == "[":
            self.tokens.append(Token(TipoToken.QUADRA_APERTA, "[", riga, colonna))
        elif c == "]":
            self.tokens.append(Token(TipoToken.QUADRA_CHIUSA, "]", riga, colonna))
        elif c == "{":
            self.tokens.append(Token(TipoToken.GRAFFA_APERTA, "{", riga, colonna))
        elif c == "}":
            self.tokens.append(Token(TipoToken.GRAFFA_CHIUSA, "}", riga, colonna))
        elif c == ",":
            self.tokens.append(Token(TipoToken.VIRGOLA, ",", riga, colonna))
        elif c == ".":
            self.tokens.append(Token(TipoToken.PUNTO, ".", riga, colonna))
        elif c == ":":
            self.tokens.append(Token(TipoToken.DUE_PUNTI, ":", riga, colonna))
        elif c == ";":
            self.tokens.append(Token(TipoToken.PUNTO_VIRGOLA, ";", riga, colonna))
        else:
            raise ErroreLessicale(f"Carattere non riconosciuto: '{c}'", riga, colonna)
