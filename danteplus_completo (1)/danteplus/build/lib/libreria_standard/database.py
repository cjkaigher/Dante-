# libreria_standard/database.py — Modulo 'database' per Dante+
# Fornisce accesso a database SQLite con interfaccia italiana

import sqlite3
import os
from dante_interprete import ModuloDante, ErroreDante, IstanzaDante, ClasseDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'database'."""

    attributi = {
        "connetti":         _connetti,
        "connetti_memoria":  lambda: _connetti(":memory:"),
        "esiste":           lambda percorso: os.path.exists(percorso),
        "versione":         lambda: sqlite3.sqlite_version,
    }

    return ModuloDante(nome="database", attributi=attributi)


class ConnessioneDB:
    """Rappresenta una connessione a un database SQLite."""

    def __init__(self, percorso: str):
        try:
            self.connessione = sqlite3.connect(percorso)
            self.connessione.row_factory = sqlite3.Row
            self.percorso = percorso
        except sqlite3.Error as e:
            raise ErroreDante(f"impossibile connettersi al database '{percorso}': {e}")

    def ottieni_attributo(self, nome: str, riga: int = 0):
        metodi = {
            "esegui":           self.esegui,
            "interroga":        self.interroga,
            "interroga_uno":    self.interroga_uno,
            "inserisci":        self.inserisci,
            "aggiorna":         self.aggiorna,
            "elimina":          self.elimina,
            "crea_tabella":     self.crea_tabella,
            "elimina_tabella":  self.elimina_tabella,
            "tabelle":          self.tabelle,
            "colonne":          self.colonne,
            "salva":            self.salva,
            "annulla":          self.annulla,
            "chiudi":           self.chiudi,
            "percorso":         self.percorso,
        }
        if nome in metodi:
            return metodi[nome]
        raise ErroreDante(f"attributo '{nome}' non trovato nella connessione database", riga)

    def esegui(self, sql: str, parametri: list = None):
        """Esegue un'istruzione SQL."""
        try:
            cursore = self.connessione.cursor()
            cursore.execute(sql, parametri or [])
            self.connessione.commit()
            return cursore.rowcount
        except sqlite3.Error as e:
            raise ErroreDante(f"errore SQL: {e}")

    def interroga(self, sql: str, parametri: list = None) -> list:
        """Esegue una query SELECT e restituisce tutte le righe."""
        try:
            cursore = self.connessione.cursor()
            cursore.execute(sql, parametri or [])
            righe = cursore.fetchall()
            return [dict(riga) for riga in righe]
        except sqlite3.Error as e:
            raise ErroreDante(f"errore nella query: {e}")

    def interroga_uno(self, sql: str, parametri: list = None):
        """Esegue una query SELECT e restituisce la prima riga."""
        try:
            cursore = self.connessione.cursor()
            cursore.execute(sql, parametri or [])
            riga = cursore.fetchone()
            return dict(riga) if riga else None
        except sqlite3.Error as e:
            raise ErroreDante(f"errore nella query: {e}")

    def inserisci(self, tabella: str, dati: dict) -> int:
        """Inserisce una riga in una tabella."""
        colonne = ", ".join(dati.keys())
        segnaposto = ", ".join(["?"] * len(dati))
        sql = f"INSERT INTO {tabella} ({colonne}) VALUES ({segnaposto})"
        try:
            cursore = self.connessione.cursor()
            cursore.execute(sql, list(dati.values()))
            self.connessione.commit()
            return cursore.lastrowid
        except sqlite3.Error as e:
            raise ErroreDante(f"errore nell'inserimento: {e}")

    def aggiorna(self, tabella: str, dati: dict, condizione: str, parametri: list = None) -> int:
        """Aggiorna righe in una tabella."""
        imposta = ", ".join(f"{k} = ?" for k in dati.keys())
        sql = f"UPDATE {tabella} SET {imposta} WHERE {condizione}"
        valori = list(dati.values()) + (parametri or [])
        try:
            cursore = self.connessione.cursor()
            cursore.execute(sql, valori)
            self.connessione.commit()
            return cursore.rowcount
        except sqlite3.Error as e:
            raise ErroreDante(f"errore nell'aggiornamento: {e}")

    def elimina(self, tabella: str, condizione: str = "1=1", parametri: list = None) -> int:
        """Elimina righe da una tabella."""
        sql = f"DELETE FROM {tabella} WHERE {condizione}"
        try:
            cursore = self.connessione.cursor()
            cursore.execute(sql, parametri or [])
            self.connessione.commit()
            return cursore.rowcount
        except sqlite3.Error as e:
            raise ErroreDante(f"errore nell'eliminazione: {e}")

    def crea_tabella(self, nome: str, colonne: dict, se_non_esiste: bool = True):
        """Crea una tabella nel database."""
        clausola = "IF NOT EXISTS" if se_non_esiste else ""
        definizioni = ", ".join(f"{col} {tipo}" for col, tipo in colonne.items())
        sql = f"CREATE TABLE {clausola} {nome} ({definizioni})"
        self.esegui(sql)

    def elimina_tabella(self, nome: str):
        """Elimina una tabella dal database."""
        self.esegui(f"DROP TABLE IF EXISTS {nome}")

    def tabelle(self) -> list:
        """Restituisce la lista delle tabelle nel database."""
        righe = self.interroga("SELECT name FROM sqlite_master WHERE type='table'")
        return [r["name"] for r in righe]

    def colonne(self, tabella: str) -> list:
        """Restituisce le colonne di una tabella."""
        righe = self.interroga(f"PRAGMA table_info({tabella})")
        return [r["name"] for r in righe]

    def salva(self):
        """Salva le modifiche (commit)."""
        self.connessione.commit()

    def annulla(self):
        """Annulla le modifiche (rollback)."""
        self.connessione.rollback()

    def chiudi(self):
        """Chiude la connessione al database."""
        self.connessione.close()

    def __repr__(self):
        return f"<ConnessioneDB '{self.percorso}'>"


def _connetti(percorso: str) -> ConnessioneDB:
    """Apre una connessione a un database SQLite."""
    return ConnessioneDB(percorso)
