# libreria_standard/rete.py — Modulo 'rete' per Dante+
# Fornisce funzioni per le richieste HTTP e la gestione della rete

import json
import urllib.request
import urllib.parse
import urllib.error
import socket
from dante_interprete import ModuloDante, ErroreDante


def crea_modulo(interprete) -> ModuloDante:
    """Crea e restituisce il modulo 'rete'."""

    attributi = {
        # Richieste HTTP
        "ottieni":          _ottieni,
        "pubblica":         _pubblica,
        "invia":            _invia,
        "elimina_risorsa":  _elimina_risorsa,
        "scarica":          _scarica,

        # Utilità URL
        "codifica_url":     urllib.parse.quote,
        "decodifica_url":   urllib.parse.unquote,
        "parametri_url":    lambda d: urllib.parse.urlencode(d),
        "analizza_url":     lambda url: dict(urllib.parse.urlparse(url)._asdict()),
        "unisci_url":       urllib.parse.urljoin,

        # JSON
        "a_json":           lambda obj: json.dumps(obj, ensure_ascii=False),
        "da_json":          json.loads,

        # Rete
        "nome_host":        socket.gethostname,
        "ip_locale":        lambda: socket.gethostbyname(socket.gethostname()),
        "risolvi_dns":      lambda host: socket.gethostbyname(host),
        "ping":             _ping,
        "porta_aperta":     _porta_aperta,
    }

    return ModuloDante(nome="rete", attributi=attributi)


class RispostaHTTP:
    """Rappresenta una risposta HTTP."""

    def __init__(self, codice: int, intestazioni: dict, corpo: str, url: str):
        self.codice      = codice
        self.intestazioni = intestazioni
        self.corpo       = corpo
        self.url         = url

    def json(self):
        """Analizza il corpo come JSON."""
        try:
            return json.loads(self.corpo)
        except json.JSONDecodeError as e:
            raise ErroreDante(f"risposta non è JSON valido: {e}")

    def ottieni_attributo(self, nome: str, riga: int = 0):
        attributi = {
            "codice":       self.codice,
            "intestazioni": self.intestazioni,
            "corpo":        self.corpo,
            "url":          self.url,
            "json":         self.json,
            "testo":        self.corpo,
            "ok":           200 <= self.codice < 300,
        }
        if nome in attributi:
            return attributi[nome]
        raise ErroreDante(f"attributo '{nome}' non trovato nella risposta HTTP", riga)

    def __repr__(self):
        return f"<RispostaHTTP codice={self.codice}>"


def _crea_richiesta(url: str, metodo: str, intestazioni: dict = None, dati=None, timeout: int = 30):
    """Funzione interna per creare ed eseguire una richiesta HTTP."""
    intestazioni = intestazioni or {}

    # Gestione dei dati
    corpo_bytes = None
    if dati is not None:
        if isinstance(dati, dict):
            corpo_bytes = json.dumps(dati, ensure_ascii=False).encode("utf-8")
            intestazioni.setdefault("Content-Type", "application/json")
        elif isinstance(dati, str):
            corpo_bytes = dati.encode("utf-8")
        elif isinstance(dati, bytes):
            corpo_bytes = dati

    req = urllib.request.Request(url, data=corpo_bytes, headers=intestazioni, method=metodo)

    try:
        with urllib.request.urlopen(req, timeout=timeout) as risposta:
            codice      = risposta.getcode()
            intestaz    = dict(risposta.headers)
            codifica    = risposta.headers.get_content_charset("utf-8")
            corpo       = risposta.read().decode(codifica, errors="replace")
            return RispostaHTTP(codice=codice, intestazioni=intestaz, corpo=corpo, url=url)
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8", errors="replace")
        return RispostaHTTP(codice=e.code, intestazioni=dict(e.headers), corpo=corpo, url=url)
    except urllib.error.URLError as e:
        raise ErroreDante(f"errore di rete: {e.reason}")
    except socket.timeout:
        raise ErroreDante(f"timeout nella richiesta a '{url}'")
    except Exception as e:
        raise ErroreDante(f"errore nella richiesta HTTP: {e}")


def _ottieni(url: str, intestazioni: dict = None, timeout: int = 30):
    """Esegue una richiesta GET."""
    return _crea_richiesta(url, "GET", intestazioni, timeout=timeout)


def _pubblica(url: str, dati=None, intestazioni: dict = None, timeout: int = 30):
    """Esegue una richiesta POST."""
    return _crea_richiesta(url, "POST", intestazioni, dati, timeout)


def _invia(url: str, dati=None, intestazioni: dict = None, timeout: int = 30):
    """Esegue una richiesta PUT."""
    return _crea_richiesta(url, "PUT", intestazioni, dati, timeout)


def _elimina_risorsa(url: str, intestazioni: dict = None, timeout: int = 30):
    """Esegue una richiesta DELETE."""
    return _crea_richiesta(url, "DELETE", intestazioni, timeout=timeout)


def _scarica(url: str, percorso: str, timeout: int = 60):
    """Scarica un file da un URL e lo salva localmente."""
    try:
        urllib.request.urlretrieve(url, percorso)
        return percorso
    except Exception as e:
        raise ErroreDante(f"errore nel download da '{url}': {e}")


def _ping(host: str, timeout: int = 3) -> bool:
    """Verifica se un host è raggiungibile."""
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, 80))
        return True
    except Exception:
        return False


def _porta_aperta(host: str, porta: int, timeout: int = 3) -> bool:
    """Verifica se una porta è aperta su un host."""
    try:
        with socket.create_connection((host, porta), timeout=timeout):
            return True
    except Exception:
        return False
