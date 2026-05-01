// Estensione VS Code per Dante+
// Il linguaggio di programmazione italiano
// Versione 1.0.0

const vscode = require('vscode');
const path = require('path');
const fs = require('fs');

/**
 * Attivazione dell'estensione
 */
function activate(context) {
    console.log('Dante+ Extension attivata!');

    // Registra il comando "Esegui file Dante+"
    const eseguiCmd = vscode.commands.registerCommand('danteplus.esegui', async function () {
        const editor = vscode.window.activeTextEditor;

        if (!editor) {
            vscode.window.showErrorMessage('Dante+: Nessun file aperto. Apri un file .dante per eseguirlo.');
            return;
        }

        const documento = editor.document;

        if (documento.languageId !== 'danteplus' && !documento.fileName.endsWith('.dante')) {
            vscode.window.showWarningMessage('Dante+: Questo non è un file .dante. Apri un file .dante per eseguirlo.');
            return;
        }

        // Salva il file prima di eseguirlo
        if (documento.isDirty) {
            await documento.save();
        }

        const config = vscode.workspace.getConfiguration('danteplus');
        const interprete = config.get('percorsoInterprete', 'dante');
        const pulisci = config.get('pulisciTerminale', false);

        const filePath = documento.fileName;
        const fileDir = path.dirname(filePath);
        const fileName = path.basename(filePath);

        // Ottieni o crea il terminale Dante+
        let terminale = vscode.window.terminals.find(t => t.name === 'Dante+');
        if (!terminale) {
            terminale = vscode.window.createTerminal({
                name: 'Dante+',
                cwd: fileDir,
                iconPath: new vscode.ThemeIcon('play-circle'),
                color: new vscode.ThemeColor('terminal.ansiGreen')
            });
        }

        terminale.show(true);

        if (pulisci) {
            terminale.sendText('clear', true);
        }

        // Cambia directory e esegui
        terminale.sendText(`cd "${fileDir}"`, true);
        terminale.sendText(`${interprete} "${fileName}"`, true);
    });

    // Registra il comando "Esegui selezione"
    const eseguiSelCmd = vscode.commands.registerCommand('danteplus.eseguiSelezione', async function () {
        const editor = vscode.window.activeTextEditor;
        if (!editor) return;

        const selezione = editor.selection;
        const testo = editor.document.getText(selezione);

        if (!testo.trim()) {
            vscode.window.showWarningMessage('Dante+: Seleziona del codice prima di eseguirlo.');
            return;
        }

        // Crea un file temporaneo
        const tmpFile = path.join(require('os').tmpdir(), 'dante_selezione_tmp.dante');
        fs.writeFileSync(tmpFile, testo, 'utf8');

        const config = vscode.workspace.getConfiguration('danteplus');
        const interprete = config.get('percorsoInterprete', 'dante');

        let terminale = vscode.window.terminals.find(t => t.name === 'Dante+ (Selezione)');
        if (!terminale) {
            terminale = vscode.window.createTerminal({
                name: 'Dante+ (Selezione)',
                iconPath: new vscode.ThemeIcon('play')
            });
        }

        terminale.show(true);
        terminale.sendText(`${interprete} "${tmpFile}"`, true);
    });

    // Registra il comando "Nuovo file .dante"
    const nuovoFileCmd = vscode.commands.registerCommand('danteplus.nuovoFile', async function () {
        const cartella = vscode.workspace.workspaceFolders
            ? vscode.workspace.workspaceFolders[0].uri.fsPath
            : require('os').homedir();

        const nomeFile = await vscode.window.showInputBox({
            prompt: 'Nome del nuovo file Dante+',
            placeHolder: 'mio_programma',
            validateInput: (val) => {
                if (!val || val.trim() === '') return 'Inserisci un nome valido';
                if (val.includes(' ')) return 'Usa il trattino basso invece degli spazi (es: mio_programma)';
                return null;
            }
        });

        if (!nomeFile) return;

        const percorso = path.join(cartella, nomeFile.endsWith('.dante') ? nomeFile : nomeFile + '.dante');

        const template = `# ${nomeFile} — programma Dante+
# Scritto il: ${new Date().toLocaleDateString('it-IT')}

# Il tuo codice inizia qui
variabile nome = leggi("Come ti chiami? ")
stampa("Ciao " + nome + "! Benvenuto in Dante+!")
`;

        fs.writeFileSync(percorso, template, 'utf8');

        const uri = vscode.Uri.file(percorso);
        const doc = await vscode.workspace.openTextDocument(uri);
        await vscode.window.showTextDocument(doc);

        vscode.window.showInformationMessage(`File "${path.basename(percorso)}" creato!`);
    });

    // Registra il comando "Apri documentazione"
    const docCmd = vscode.commands.registerCommand('danteplus.apriDocumentazione', function () {
        vscode.env.openExternal(vscode.Uri.parse('https://danteplus.it'));
    });

    // Provider per la barra di stato (mostra il linguaggio attivo)
    const statusBar = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 100);
    statusBar.command = 'danteplus.esegui';
    statusBar.tooltip = 'Esegui questo file Dante+ (F5)';

    // Aggiorna la barra di stato quando cambia l'editor
    function aggiornaStatusBar() {
        const editor = vscode.window.activeTextEditor;
        if (editor && (editor.document.languageId === 'danteplus' || editor.document.fileName.endsWith('.dante'))) {
            statusBar.text = '$(play) Esegui Dante+';
            statusBar.backgroundColor = new vscode.ThemeColor('statusBarItem.warningBackground');
            statusBar.show();
        } else {
            statusBar.hide();
        }
    }

    // Provider per hover (mostra documentazione al passaggio del mouse)
    const hoverProvider = vscode.languages.registerHoverProvider('danteplus', {
        provideHover(document, position) {
            const range = document.getWordRangeAtPosition(position);
            if (!range) return;
            const parola = document.getText(range);

            const documentazione = {
                'variabile': new vscode.MarkdownString('**variabile** — Dichiara una variabile\n\n```dante\nvariabile nome = "valore"\n```'),
                'stampa': new vscode.MarkdownString('**stampa()** — Stampa un valore a schermo\n\n```dante\nstampa("Ciao mondo!")\nstampa("Valore:", x)\n```'),
                'leggi': new vscode.MarkdownString('**leggi()** — Legge input dall\'utente\n\n```dante\nvariabile nome = leggi("Come ti chiami? ")\n```'),
                'se': new vscode.MarkdownString('**se...allora...fine** — Condizione\n\n```dante\nse x > 0 allora\n    stampa("Positivo")\naltrimenti\n    stampa("Non positivo")\nfine\n```'),
                'allora': new vscode.MarkdownString('**allora** — Parte del blocco `se...allora...fine`'),
                'altrimenti': new vscode.MarkdownString('**altrimenti** — Ramo alternativo del blocco `se`'),
                'mentre': new vscode.MarkdownString('**mentre...fine** — Ciclo while\n\n```dante\nmentre condizione\n    # codice\nfine\n```'),
                'per': new vscode.MarkdownString('**per...da...a...fine** — Ciclo for\n\n```dante\nper i da 1 a 10\n    stampa(i)\nfine\n\n# oppure su lista:\nper elemento in lista\n    stampa(elemento)\nfine\n```'),
                'funzione': new vscode.MarkdownString('**funzione...fine** — Definisce una funzione\n\n```dante\nfunzione saluta(nome)\n    stampa("Ciao " + nome)\nfine\n\nsaluta("Marco")\n```'),
                'ritorna': new vscode.MarkdownString('**ritorna** — Restituisce un valore da una funzione\n\n```dante\nfunzione doppio(n)\n    ritorna n * 2\nfine\n```'),
                'classe': new vscode.MarkdownString('**classe...fine** — Definisce una classe\n\n```dante\nclasse Persona\n    funzione inizializza(sestesso, nome)\n        sestesso.nome = nome\n    fine\nfine\n\nvariabile p = nuovo Persona("Giulia")\n```'),
                'nuovo': new vscode.MarkdownString('**nuovo** — Crea un\'istanza di una classe\n\n```dante\nvariabile obj = nuovo NomeClasse(parametri)\n```'),
                'sestesso': new vscode.MarkdownString('**sestesso** — Riferimento all\'istanza corrente (come `self` in Python)\n\n```dante\nfunzione inizializza(sestesso, nome)\n    sestesso.nome = nome\nfine\n```'),
                'prova': new vscode.MarkdownString('**prova...cattura...fine** — Gestione errori\n\n```dante\nprova\n    # codice rischioso\ncattura errore come e\n    stampa("Errore:", str(e))\nfine\n```'),
                'cattura': new vscode.MarkdownString('**cattura** — Cattura un errore nel blocco `prova`'),
                'lancia': new vscode.MarkdownString('**lancia** — Genera un errore\n\n```dante\nlancia "Messaggio di errore"\n```'),
                'importa': new vscode.MarkdownString('**importa** — Importa un modulo della libreria standard\n\n```dante\nimporta matematica\nimporta rete\nimporta database\n```'),
                'vero': new vscode.MarkdownString('**vero** — Valore booleano `True`'),
                'falso': new vscode.MarkdownString('**falso** — Valore booleano `False`'),
                'nulla': new vscode.MarkdownString('**nulla** — Valore `None` (assenza di valore)'),
                'e': new vscode.MarkdownString('**e** — Operatore logico AND\n\n```dante\nse a > 0 e b > 0 allora ...\n```'),
                'o': new vscode.MarkdownString('**o** — Operatore logico OR\n\n```dante\nse a == 0 o b == 0 allora ...\n```'),
                'non': new vscode.MarkdownString('**non** — Operatore logico NOT\n\n```dante\nse non condizione allora ...\n```'),
                'in': new vscode.MarkdownString('**in** — Verifica appartenenza o itera su una lista\n\n```dante\nse "ciao" in lista allora ...\nper elemento in lista ...\n```'),
                'interrompi': new vscode.MarkdownString('**interrompi** — Esce dal ciclo corrente (come `break`)\n\n```dante\nmentre vero\n    se condizione allora\n        interrompi\n    fine\nfine\n```'),
                'continua': new vscode.MarkdownString('**continua** — Salta all\'iterazione successiva (come `continue`)'),
                'lunghezza': new vscode.MarkdownString('**lunghezza(x)** — Restituisce la lunghezza di una stringa o lista\n\n```dante\nstampa(lunghezza("Dante"))  # 5\nstampa(lunghezza([1,2,3]))  # 3\n```'),
                'intero': new vscode.MarkdownString('**intero(x)** — Converte in numero intero\n\n```dante\nvariabile n = intero("42")  # 42\n```'),
                'decimale': new vscode.MarkdownString('**decimale(x)** — Converte in numero decimale\n\n```dante\nvariabile n = decimale("3.14")  # 3.14\n```'),
                'tipo': new vscode.MarkdownString('**tipo(x)** — Restituisce il tipo di un valore\n\n```dante\nstampa(tipo(42))    # intero\nstampa(tipo("hi"))  # testo\n```'),
            };

            if (documentazione[parola]) {
                return new vscode.Hover(documentazione[parola]);
            }
        }
    });

    // Provider per completamento automatico
    const completionProvider = vscode.languages.registerCompletionItemProvider('danteplus', {
        provideCompletionItems(document, position) {
            const items = [];

            const keywords = [
                'variabile', 'stampa', 'leggi', 'se', 'allora', 'altrimenti',
                'fine', 'mentre', 'per', 'da', 'a', 'in', 'funzione', 'ritorna',
                'classe', 'nuovo', 'sestesso', 'prova', 'cattura', 'infine',
                'lancia', 'importa', 'vero', 'falso', 'nulla', 'e', 'o', 'non',
                'interrompi', 'continua', 'lunghezza', 'intero', 'decimale',
                'tipo', 'ordina', 'inverti', 'mappa', 'filtra', 'somma',
                'massimo', 'minimo', 'str', 'intervallo'
            ];

            keywords.forEach(kw => {
                const item = new vscode.CompletionItem(kw, vscode.CompletionItemKind.Keyword);
                item.detail = 'Dante+ — parola chiave';
                items.push(item);
            });

            // Snippet di completamento
            const snippets = [
                {
                    label: 'se...allora',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('se ${1:condizione} allora\n    ${2:# codice}\nfine'),
                    detail: 'Blocco condizionale'
                },
                {
                    label: 'se...allora...altrimenti',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('se ${1:condizione} allora\n    ${2:# codice vero}\naltrimenti\n    ${3:# codice falso}\nfine'),
                    detail: 'Blocco condizionale con alternativa'
                },
                {
                    label: 'per...da...a',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('per ${1:i} da ${2:1} a ${3:10}\n    ${4:stampa(i)}\nfine'),
                    detail: 'Ciclo for numerico'
                },
                {
                    label: 'per...in',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('per ${1:elemento} in ${2:lista}\n    ${3:stampa(elemento)}\nfine'),
                    detail: 'Ciclo for su lista'
                },
                {
                    label: 'mentre',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('mentre ${1:condizione}\n    ${2:# codice}\nfine'),
                    detail: 'Ciclo while'
                },
                {
                    label: 'funzione',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('funzione ${1:nome}(${2:parametri})\n    ${3:# codice}\nfine'),
                    detail: 'Definizione funzione'
                },
                {
                    label: 'classe',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('classe ${1:NomeClasse}\n    funzione inizializza(sestesso${2:, parametri})\n        ${3:sestesso.attributo = valore}\n    fine\nfine'),
                    detail: 'Definizione classe'
                },
                {
                    label: 'prova...cattura',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('prova\n    ${1:# codice rischioso}\ncattura errore come e\n    stampa("Errore:", str(e))\nfine'),
                    detail: 'Gestione errori'
                },
                {
                    label: 'importa matematica',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('importa matematica'),
                    detail: 'Modulo matematica'
                },
                {
                    label: 'importa rete',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('importa rete'),
                    detail: 'Modulo rete (HTTP)'
                },
                {
                    label: 'importa database',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('importa database'),
                    detail: 'Modulo database (SQLite)'
                },
                {
                    label: 'importa file',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('importa file'),
                    detail: 'Modulo file'
                },
                {
                    label: 'importa grafica',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('importa grafica'),
                    detail: 'Modulo grafica (GUI)'
                },
                {
                    label: 'importa tempo',
                    kind: vscode.CompletionItemKind.Snippet,
                    insertText: new vscode.SnippetString('importa tempo'),
                    detail: 'Modulo tempo'
                },
            ];

            snippets.forEach(s => {
                const item = new vscode.CompletionItem(s.label, s.kind);
                item.insertText = s.insertText;
                item.detail = s.detail;
                items.push(item);
            });

            return items;
        }
    });

    // Listener per aggiornare la barra di stato
    context.subscriptions.push(
        vscode.window.onDidChangeActiveTextEditor(aggiornaStatusBar),
        vscode.workspace.onDidOpenTextDocument(aggiornaStatusBar)
    );

    // Registra tutti i comandi e provider
    context.subscriptions.push(
        eseguiCmd,
        eseguiSelCmd,
        nuovoFileCmd,
        docCmd,
        statusBar,
        hoverProvider,
        completionProvider
    );

    // Aggiorna subito la barra di stato
    aggiornaStatusBar();

    // Mostra messaggio di benvenuto alla prima installazione
    const versione = context.globalState.get('danteplus.versione');
    if (!versione) {
        context.globalState.update('danteplus.versione', '1.0.0');
        vscode.window.showInformationMessage(
            '🇮🇹 Dante+ installato! Apri un file .dante e premi F5 per eseguirlo.',
            'Apri documentazione',
            'Crea file .dante'
        ).then(scelta => {
            if (scelta === 'Apri documentazione') {
                vscode.commands.executeCommand('danteplus.apriDocumentazione');
            } else if (scelta === 'Crea file .dante') {
                vscode.commands.executeCommand('danteplus.nuovoFile');
            }
        });
    }
}

function deactivate() {}

module.exports = { activate, deactivate };
