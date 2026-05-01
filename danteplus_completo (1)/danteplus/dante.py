#!/usr/bin/env python3
# dante.py — Punto di ingresso dell'interprete Dante+
# Uso: dante nomefile.dante [opzioni]

import sys
import os
import argparse

# Aggiunge la directory dell'interprete al percorso di ricerca
_DIR_INTERPRETE = os.path.dirname(os.path.abspath(__file__))
if _DIR_INTERPRETE not in sys.path:
    sys.path.insert(0, _DIR_INTERPRETE)


def esegui_file(percorso: str, argomenti_programma: list = None, modalita_debug: bool = False):
    """Legge, analizza ed esegue un file .dante."""
    from dante_lexer      import Lexer, ErroreLessicale
    from dante_parser     import Parser, ErroreSintattico
    from dante_interprete import Interprete, ErroreDante

    # Lettura del file sorgente
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            sorgente = f.read()
    except FileNotFoundError:
        print(f"Errore: file '{percorso}' non trovato.", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"Errore: permesso negato per '{percorso}'.", file=sys.stderr)
        sys.exit(1)

    # Analisi lessicale
    try:
        lexer  = Lexer(sorgente, percorso)
        tokens = lexer.analizza()
    except ErroreLessicale as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if modalita_debug:
        print("=== TOKEN ===")
        for tok in tokens:
            print(f"  {tok}")
        print()

    # Analisi sintattica
    try:
        parser = Parser(tokens)
        ast    = parser.analizza()
    except ErroreSintattico as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if modalita_debug:
        print("=== AST ===")
        print(ast)
        print()

    # Esecuzione
    try:
        interprete = Interprete(percorso)
        # Rende disponibili gli argomenti della riga di comando
        interprete.ambiente_globale.imposta(
            "argomenti",
            argomenti_programma or []
        )
        interprete.esegui(ast)
    except ErroreDante as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nProgramma interrotto dall'utente.", file=sys.stderr)
        sys.exit(130)
    except SystemExit:
        raise
    except Exception as e:
        if modalita_debug:
            import traceback
            traceback.print_exc()
        print(f"Errore interno: {e}", file=sys.stderr)
        sys.exit(1)


def modalita_interattiva():
    """Avvia la modalità REPL (Read-Eval-Print Loop) interattiva."""
    from dante_lexer      import Lexer, ErroreLessicale
    from dante_parser     import Parser, ErroreSintattico
    from dante_interprete import Interprete, ErroreDante

    print("╔══════════════════════════════════════════════════╗")
    print("║          Dante+ — Linguaggio Italiano            ║")
    print("║  Versione 1.0  |  Scrivi 'esci()' per uscire    ║")
    print("╚══════════════════════════════════════════════════╝")
    print()

    interprete = Interprete("<interattivo>")
    buffer     = []

    while True:
        try:
            if buffer:
                riga = input("... ")
            else:
                riga = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print("\nArrivederci!")
            break

        if riga.strip() == "esci()":
            print("Arrivederci!")
            break

        buffer.append(riga)
        sorgente = "\n".join(buffer)

        # Controlla se il blocco è completo (non termina con ':' o è vuoto)
        if riga.strip() == "" and len(buffer) > 1:
            # Tenta l'esecuzione
            pass
        elif riga.strip().endswith(("allora", "mentre", "per", "funzione", "classe", "prova", "cattura", "infine")):
            continue
        elif len(buffer) == 1 and riga.strip() == "":
            buffer = []
            continue

        try:
            lexer  = Lexer(sorgente, "<interattivo>")
            tokens = lexer.analizza()
            parser = Parser(tokens)
            ast    = parser.analizza()
            risultato = interprete.esegui(ast)
            if risultato is not None:
                if isinstance(risultato, bool):
                    print("vero" if risultato else "falso")
                elif risultato is None:
                    pass
                else:
                    print(risultato)
            buffer = []
        except ErroreLessicale as e:
            print(str(e), file=sys.stderr)
            buffer = []
        except ErroreSintattico as e:
            # Potrebbe essere un blocco incompleto
            if "atteso 'fine'" in str(e).lower() or "fine_file" in str(e).lower():
                continue  # Continua a leggere
            print(str(e), file=sys.stderr)
            buffer = []
        except ErroreDante as e:
            print(str(e), file=sys.stderr)
            buffer = []
        except KeyboardInterrupt:
            print()
            buffer = []


def main():
    """Funzione principale dell'interprete Dante+."""
    analizzatore = argparse.ArgumentParser(
        prog="dante",
        description="Interprete per il linguaggio di programmazione Dante+",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi:
  dante programma.dante          Esegue un file .dante
  dante -i                       Avvia la modalità interattiva (REPL)
  dante --debug programma.dante  Esegue con output di debug
        """
    )
    analizzatore.add_argument(
        "file",
        nargs="?",
        help="File .dante da eseguire"
    )
    analizzatore.add_argument(
        "-i", "--interattivo",
        action="store_true",
        help="Avvia la modalità interattiva (REPL)"
    )
    analizzatore.add_argument(
        "--debug",
        action="store_true",
        help="Mostra informazioni di debug (token e AST)"
    )
    analizzatore.add_argument(
        "--versione",
        action="version",
        version="Dante+ 1.0 — Il linguaggio di programmazione italiano"
    )
    analizzatore.add_argument(
        "argomenti_programma",
        nargs="*",
        help="Argomenti passati al programma .dante"
    )

    args = analizzatore.parse_args()

    if args.interattivo or args.file is None:
        modalita_interattiva()
    else:
        if not args.file.endswith(".dante"):
            print(f"Avviso: il file '{args.file}' non ha estensione .dante", file=sys.stderr)
        esegui_file(args.file, args.argomenti_programma, args.debug)


if __name__ == "__main__":
    main()
