# libreria_standard/grafica.py — Modulo 'grafica' per Dante+
# Fornisce un'interfaccia grafica italiana basata su tkinter

import sys
from dante_interprete import ModuloDante, ErroreDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'grafica'."""

    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, filedialog, simpledialog, colorchooser
        _tk_disponibile = True
    except ImportError:
        _tk_disponibile = False

    if not _tk_disponibile:
        # Modulo stub se tkinter non è disponibile
        def _non_disponibile(*a, **kw):
            raise ErroreDante("tkinter non è installato. Installa python3-tk per usare il modulo 'grafica'.")
        attributi = {nome: _non_disponibile for nome in [
            "Finestra", "Etichetta", "Bottone", "CampoTesto", "AreaTesto",
            "ListaScelta", "MenuTendina", "Cursore", "Casella", "Radiobutton",
            "Cornice", "Separatore", "Immagine", "Tela", "avvia", "messaggio",
            "chiedi_testo", "chiedi_numero", "chiedi_file", "chiedi_colore",
            "avviso", "errore_gui", "conferma"
        ]}
        return ModuloDante(nome="grafica", attributi=attributi)

    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog, simpledialog, colorchooser

    # ------------------------------------------------------------------ #
    #  Classe Finestra                                                    #
    # ------------------------------------------------------------------ #

    class Finestra:
        """Finestra principale dell'applicazione."""

        def __init__(self, titolo: str = "Dante+", larghezza: int = 800, altezza: int = 600):
            self.radice = tk.Tk()
            self.radice.title(titolo)
            self.radice.geometry(f"{larghezza}x{altezza}")
            self._widget = self.radice

        def ottieni_attributo(self, nome: str, riga: int = 0):
            metodi = {
                "titolo":           lambda t: self.radice.title(t),
                "dimensione":       lambda l, a: self.radice.geometry(f"{l}x{a}"),
                "posizione":        lambda x, y: self.radice.geometry(f"+{x}+{y}"),
                "colore_sfondo":    lambda c: self.radice.configure(bg=c),
                "ridimensionabile": lambda l=True, a=True: self.radice.resizable(l, a),
                "sempre_in_primo":  lambda v=True: self.radice.attributes("-topmost", v),
                "icona":            lambda p: self.radice.iconphoto(True, tk.PhotoImage(file=p)),
                "avvia":            self.radice.mainloop,
                "chiudi":           self.radice.destroy,
                "aggiorna":         self.radice.update,
                "nascondi":         self.radice.withdraw,
                "mostra":           self.radice.deiconify,
                "al_chiudi":        lambda f: self.radice.protocol("WM_DELETE_WINDOW", f),
                "widget":           self.radice,
            }
            if nome in metodi:
                return metodi[nome]
            raise ErroreDante(f"attributo '{nome}' non trovato nella Finestra", riga)

        def __repr__(self):
            return "<Finestra Dante+>"

    # ------------------------------------------------------------------ #
    #  Classe Etichetta                                                   #
    # ------------------------------------------------------------------ #

    class Etichetta:
        def __init__(self, genitore, testo: str = "", **kw):
            contenitore = _ottieni_widget(genitore)
            self._var = tk.StringVar(value=testo)
            self._widget = tk.Label(contenitore, textvariable=self._var, **kw)

        def ottieni_attributo(self, nome: str, riga: int = 0):
            metodi = {
                "testo":        lambda t: self._var.set(t),
                "ottieni_testo":lambda: self._var.get(),
                "colore":       lambda c: self._widget.configure(fg=c),
                "sfondo":       lambda c: self._widget.configure(bg=c),
                "carattere":    lambda f: self._widget.configure(font=f),
                "posiziona":    lambda **kw: self._widget.pack(**kw) or self,
                "griglia":      lambda **kw: self._widget.grid(**kw) or self,
                "posto":        lambda **kw: self._widget.place(**kw) or self,
                "widget":       self._widget,
            }
            if nome in metodi:
                return metodi[nome]
            raise ErroreDante(f"attributo '{nome}' non trovato in Etichetta", riga)

        def __repr__(self):
            return f"<Etichetta '{self._var.get()}'>"

    # ------------------------------------------------------------------ #
    #  Classe Bottone                                                     #
    # ------------------------------------------------------------------ #

    class Bottone:
        def __init__(self, genitore, testo: str = "Bottone", comando=None, **kw):
            contenitore = _ottieni_widget(genitore)
            self._widget = tk.Button(
                contenitore,
                text=testo,
                command=lambda: _chiama_dante(interprete, comando) if comando else None,
                **kw
            )

        def ottieni_attributo(self, nome: str, riga: int = 0):
            metodi = {
                "testo":        lambda t: self._widget.configure(text=t),
                "comando":      lambda f: self._widget.configure(command=lambda: _chiama_dante(interprete, f)),
                "abilita":      lambda: self._widget.configure(state=tk.NORMAL),
                "disabilita":   lambda: self._widget.configure(state=tk.DISABLED),
                "colore":       lambda c: self._widget.configure(fg=c),
                "sfondo":       lambda c: self._widget.configure(bg=c),
                "carattere":    lambda f: self._widget.configure(font=f),
                "posiziona":    lambda **kw: self._widget.pack(**kw) or self,
                "griglia":      lambda **kw: self._widget.grid(**kw) or self,
                "posto":        lambda **kw: self._widget.place(**kw) or self,
                "widget":       self._widget,
            }
            if nome in metodi:
                return metodi[nome]
            raise ErroreDante(f"attributo '{nome}' non trovato in Bottone", riga)

        def __repr__(self):
            return "<Bottone>"

    # ------------------------------------------------------------------ #
    #  Classe CampoTesto                                                  #
    # ------------------------------------------------------------------ #

    class CampoTesto:
        def __init__(self, genitore, testo_default: str = "", password: bool = False, **kw):
            contenitore = _ottieni_widget(genitore)
            self._var = tk.StringVar(value=testo_default)
            mostra = "*" if password else ""
            self._widget = tk.Entry(contenitore, textvariable=self._var, show=mostra, **kw)

        def ottieni_attributo(self, nome: str, riga: int = 0):
            metodi = {
                "testo":        lambda: self._var.get(),
                "imposta":      lambda t: self._var.set(t),
                "pulisci":      lambda: self._var.set(""),
                "abilita":      lambda: self._widget.configure(state=tk.NORMAL),
                "disabilita":   lambda: self._widget.configure(state=tk.DISABLED),
                "larghezza":    lambda n: self._widget.configure(width=n),
                "posiziona":    lambda **kw: self._widget.pack(**kw) or self,
                "griglia":      lambda **kw: self._widget.grid(**kw) or self,
                "posto":        lambda **kw: self._widget.place(**kw) or self,
                "widget":       self._widget,
            }
            if nome in metodi:
                return metodi[nome]
            raise ErroreDante(f"attributo '{nome}' non trovato in CampoTesto", riga)

        def __repr__(self):
            return "<CampoTesto>"

    # ------------------------------------------------------------------ #
    #  Classe AreaTesto                                                   #
    # ------------------------------------------------------------------ #

    class AreaTesto:
        def __init__(self, genitore, righe: int = 10, colonne: int = 40, **kw):
            contenitore = _ottieni_widget(genitore)
            self._widget = tk.Text(contenitore, height=righe, width=colonne, **kw)

        def ottieni_attributo(self, nome: str, riga: int = 0):
            metodi = {
                "testo":        lambda: self._widget.get("1.0", tk.END).rstrip("\n"),
                "imposta":      lambda t: (self._widget.delete("1.0", tk.END), self._widget.insert("1.0", t)),
                "aggiungi":     lambda t: self._widget.insert(tk.END, t),
                "pulisci":      lambda: self._widget.delete("1.0", tk.END),
                "abilita":      lambda: self._widget.configure(state=tk.NORMAL),
                "disabilita":   lambda: self._widget.configure(state=tk.DISABLED),
                "posiziona":    lambda **kw: self._widget.pack(**kw) or self,
                "griglia":      lambda **kw: self._widget.grid(**kw) or self,
                "posto":        lambda **kw: self._widget.place(**kw) or self,
                "widget":       self._widget,
            }
            if nome in metodi:
                return metodi[nome]
            raise ErroreDante(f"attributo '{nome}' non trovato in AreaTesto", riga)

        def __repr__(self):
            return "<AreaTesto>"

    # ------------------------------------------------------------------ #
    #  Classe Cornice                                                     #
    # ------------------------------------------------------------------ #

    class Cornice:
        def __init__(self, genitore, **kw):
            contenitore = _ottieni_widget(genitore)
            self._widget = tk.Frame(contenitore, **kw)

        def ottieni_attributo(self, nome: str, riga: int = 0):
            metodi = {
                "sfondo":   lambda c: self._widget.configure(bg=c),
                "posiziona":lambda **kw: self._widget.pack(**kw) or self,
                "griglia":  lambda **kw: self._widget.grid(**kw) or self,
                "posto":    lambda **kw: self._widget.place(**kw) or self,
                "widget":   self._widget,
            }
            if nome in metodi:
                return metodi[nome]
            raise ErroreDante(f"attributo '{nome}' non trovato in Cornice", riga)

        def __repr__(self):
            return "<Cornice>"

    # ------------------------------------------------------------------ #
    #  Classe Tela (Canvas)                                               #
    # ------------------------------------------------------------------ #

    class Tela:
        def __init__(self, genitore, larghezza: int = 400, altezza: int = 300, **kw):
            contenitore = _ottieni_widget(genitore)
            self._widget = tk.Canvas(contenitore, width=larghezza, height=altezza, **kw)

        def ottieni_attributo(self, nome: str, riga: int = 0):
            metodi = {
                "rettangolo":  lambda x1, y1, x2, y2, **kw: self._widget.create_rectangle(x1, y1, x2, y2, **kw),
                "ovale":       lambda x1, y1, x2, y2, **kw: self._widget.create_oval(x1, y1, x2, y2, **kw),
                "linea":       lambda x1, y1, x2, y2, **kw: self._widget.create_line(x1, y1, x2, y2, **kw),
                "testo":       lambda x, y, t, **kw: self._widget.create_text(x, y, text=t, **kw),
                "poligono":    lambda *punti, **kw: self._widget.create_polygon(*punti, **kw),
                "elimina":     lambda id: self._widget.delete(id),
                "pulisci":     lambda: self._widget.delete("all"),
                "sfondo":      lambda c: self._widget.configure(bg=c),
                "posiziona":   lambda **kw: self._widget.pack(**kw) or self,
                "griglia":     lambda **kw: self._widget.grid(**kw) or self,
                "posto":       lambda **kw: self._widget.place(**kw) or self,
                "widget":      self._widget,
            }
            if nome in metodi:
                return metodi[nome]
            raise ErroreDante(f"attributo '{nome}' non trovato in Tela", riga)

        def __repr__(self):
            return "<Tela>"

    # ------------------------------------------------------------------ #
    #  Funzioni di utilità                                                #
    # ------------------------------------------------------------------ #

    def _ottieni_widget(oggetto):
        """Estrae il widget tkinter da un oggetto Dante+."""
        if hasattr(oggetto, "_widget"):
            return oggetto._widget
        if hasattr(oggetto, "radice"):
            return oggetto.radice
        return oggetto

    def _chiama_dante(interp, funzione):
        """Chiama una funzione Dante+ dall'interfaccia grafica."""
        try:
            interp._chiama(funzione, [], {}, 0)
        except Exception as e:
            messagebox.showerror("Errore Dante+", str(e))

    attributi = {
        # Widget
        "Finestra":     Finestra,
        "Etichetta":    Etichetta,
        "Bottone":      Bottone,
        "CampoTesto":   CampoTesto,
        "AreaTesto":    AreaTesto,
        "Cornice":      Cornice,
        "Tela":         Tela,

        # Dialoghi
        "messaggio":    lambda titolo, testo: messagebox.showinfo(titolo, testo),
        "avviso":       lambda titolo, testo: messagebox.showwarning(titolo, testo),
        "errore_gui":   lambda titolo, testo: messagebox.showerror(titolo, testo),
        "conferma":     lambda titolo, testo: messagebox.askyesno(titolo, testo),
        "chiedi_testo": lambda titolo, prompt="": simpledialog.askstring(titolo, prompt) or "",
        "chiedi_numero":lambda titolo, prompt="": simpledialog.askfloat(titolo, prompt),
        "chiedi_file":  lambda titolo="Apri file", tipi=None: filedialog.askopenfilename(title=titolo, filetypes=tipi or [("Tutti", "*.*")]),
        "salva_file":   lambda titolo="Salva file": filedialog.asksaveasfilename(title=titolo),
        "chiedi_colore":lambda titolo="Scegli colore": colorchooser.askcolor(title=titolo)[1],
        "chiedi_cartella": lambda titolo="Scegli cartella": filedialog.askdirectory(title=titolo),

        # Costanti colori
        "BIANCO":  "white",
        "NERO":    "black",
        "ROSSO":   "red",
        "VERDE":   "green",
        "BLU":     "blue",
        "GIALLO":  "yellow",
        "ARANCIONE":"orange",
        "VIOLA":   "purple",
        "GRIGIO":  "gray",
        "AZZURRO": "cyan",
        "ROSA":    "pink",
    }

    return ModuloDante(nome="grafica", attributi=attributi)
