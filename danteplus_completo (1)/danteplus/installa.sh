#!/bin/bash
# installa.sh — Installazione rapida di Dante+
# Uso: bash installa.sh

set -e

VERDE='\033[0;32m'
GIALLO='\033[1;33m'
ROSSO='\033[0;31m'
RESET='\033[0m'

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║          Installazione di Dante+                 ║"
echo "║   Il linguaggio di programmazione italiano       ║"
echo "╚══════════════════════════════════════════════════╝"
echo ""

# Verifica Python 3.9+
echo -e "${GIALLO}Verifica dei requisiti...${RESET}"
if ! command -v python3 &> /dev/null; then
    echo -e "${ROSSO}Errore: Python 3 non trovato. Installa Python 3.9 o superiore.${RESET}"
    exit 1
fi

VERSIONE_PY=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Python trovato: versione $VERSIONE_PY"

# Verifica versione minima
python3 -c "
import sys
if sys.version_info < (3, 9):
    print('Errore: richiesto Python 3.9 o superiore.')
    sys.exit(1)
"

echo -e "${VERDE}✓ Python $VERSIONE_PY — OK${RESET}"

# Directory di installazione
DIR_SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "Directory Dante+: $DIR_SCRIPT"

# Crea il comando dante
echo ""
echo -e "${GIALLO}Creazione del comando 'dante'...${RESET}"

# Determina la directory bin dell'utente
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    BIN_DIR="$HOME/.local/bin"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    BIN_DIR="$HOME/.local/bin"
else
    # Windows/altro
    BIN_DIR="$HOME/.local/bin"
fi

mkdir -p "$BIN_DIR"

# Crea lo script wrapper
cat > "$BIN_DIR/dante" << EOF
#!/bin/bash
# Wrapper per l'interprete Dante+
export PYTHONPATH="$DIR_SCRIPT:\$PYTHONPATH"
exec python3 "$DIR_SCRIPT/dante.py" "\$@"
EOF

chmod +x "$BIN_DIR/dante"
echo -e "${VERDE}✓ Comando 'dante' creato in $BIN_DIR${RESET}"

# Aggiunge al PATH se necessario
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo ""
    echo -e "${GIALLO}Aggiunta di $BIN_DIR al PATH...${RESET}"
    
    SHELL_RC=""
    if [[ -f "$HOME/.bashrc" ]]; then
        SHELL_RC="$HOME/.bashrc"
    elif [[ -f "$HOME/.zshrc" ]]; then
        SHELL_RC="$HOME/.zshrc"
    elif [[ -f "$HOME/.profile" ]]; then
        SHELL_RC="$HOME/.profile"
    fi
    
    if [[ -n "$SHELL_RC" ]]; then
        echo "" >> "$SHELL_RC"
        echo "# Dante+ — Linguaggio di programmazione italiano" >> "$SHELL_RC"
        echo "export PATH=\"$BIN_DIR:\$PATH\"" >> "$SHELL_RC"
        echo -e "${VERDE}✓ PATH aggiornato in $SHELL_RC${RESET}"
        echo -e "${GIALLO}  Esegui: source $SHELL_RC  (oppure riapri il terminale)${RESET}"
    fi
fi

# Test di installazione
echo ""
echo -e "${GIALLO}Test dell'installazione...${RESET}"
export PATH="$BIN_DIR:$PATH"
export PYTHONPATH="$DIR_SCRIPT:$PYTHONPATH"

# Crea un file di test temporaneo
TEMP_FILE=$(mktemp /tmp/test_dante_XXXXXX.dante)
cat > "$TEMP_FILE" << 'DANTE_EOF'
stampa("Dante+ funziona correttamente!")
variabile x = 2 + 2
stampa("2 + 2 = " + testo(x))
DANTE_EOF

if python3 "$DIR_SCRIPT/dante.py" "$TEMP_FILE" 2>&1; then
    echo -e "${VERDE}✓ Test superato!${RESET}"
else
    echo -e "${ROSSO}✗ Test fallito. Controlla l'installazione.${RESET}"
fi
rm -f "$TEMP_FILE"

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║   Installazione completata con successo!         ║"
echo "╠══════════════════════════════════════════════════╣"
echo "║                                                  ║"
echo "║  Comandi disponibili:                            ║"
echo "║    dante programma.dante   Esegui un programma  ║"
echo "║    dante -i                Modalità interattiva  ║"
echo "║    dante --versione        Mostra la versione    ║"
echo "║    dante --aiuto           Mostra l'aiuto        ║"
echo "║                                                  ║"
echo "║  Esempi in: $DIR_SCRIPT/esempi/   ║"
echo "╚══════════════════════════════════════════════════╝"
echo ""
