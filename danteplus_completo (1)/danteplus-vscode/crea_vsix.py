#!/usr/bin/env python3
"""
Script per creare il pacchetto .vsix dell'estensione Dante+ per VS Code.
Il formato .vsix è uno ZIP con struttura specifica.
"""

import zipfile
import json
import os
import sys

def crea_vsix():
    """Crea il file .vsix dell'estensione Dante+."""
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(base_dir, "danteplus-1.0.0.vsix")
    
    # File da includere nel pacchetto
    files_to_include = [
        "package.json",
        "extension.js",
        "language-configuration.json",
        "README.md",
        "CHANGELOG.md",
        "syntaxes/danteplus.tmLanguage.json",
        "snippets/danteplus.json",
        "themes/danteplus-dark-theme.json",
        "themes/danteplus-light-theme.json",
    ]
    
    # Leggi il package.json per i metadati
    with open(os.path.join(base_dir, "package.json"), "r", encoding="utf-8") as f:
        pkg = json.load(f)
    
    print(f"Creazione {output_file}...")
    print(f"  Nome: {pkg['displayName']}")
    print(f"  Versione: {pkg['version']}")
    print(f"  Descrizione: {pkg['description']}")
    print()
    
    with zipfile.ZipFile(output_file, "w", zipfile.ZIP_DEFLATED) as zf:
        # Aggiungi [Content_Types].xml (richiesto dal formato VSIX/OPC)
        content_types = '''<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/json"/>
  <Default Extension="js" ContentType="application/javascript"/>
  <Default Extension="md" ContentType="text/markdown"/>
  <Default Extension="png" ContentType="image/png"/>
  <Default Extension="vsixmanifest" ContentType="text/xml"/>
</Types>'''
        zf.writestr("[Content_Types].xml", content_types)
        
        # Aggiungi _rels/.rels
        rels = '''<?xml version="1.0" encoding="utf-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Type="http://schemas.microsoft.com/packaging/2010/07/manifest" Target="extension.vsixmanifest" Id="R1"/>
</Relationships>'''
        zf.writestr("_rels/.rels", rels)
        
        # Crea il manifest VSIX
        manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="it-IT" Id="{pkg['name']}" Version="{pkg['version']}" Publisher="{pkg['publisher']}"/>
    <DisplayName>{pkg['displayName']}</DisplayName>
    <Description xml:space="preserve">{pkg['description']}</Description>
    <Tags>dante,italiano,italian,programming,linguaggio</Tags>
    <Categories>Programming Languages,Snippets,Themes</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.74.0"/>
    </Properties>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code"/>
  </Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Changelog" Path="extension/CHANGELOG.md" Addressable="true"/>
  </Assets>
</PackageManifest>'''
        zf.writestr("extension.vsixmanifest", manifest)
        
        # Aggiungi tutti i file dell'estensione nella cartella "extension/"
        for file_rel in files_to_include:
            file_abs = os.path.join(base_dir, file_rel)
            if os.path.exists(file_abs):
                arcname = f"extension/{file_rel}"
                zf.write(file_abs, arcname)
                print(f"  + {arcname}")
            else:
                print(f"  ! MANCANTE: {file_rel}")
    
    size_kb = os.path.getsize(output_file) / 1024
    print(f"\n✅ Creato: {output_file} ({size_kb:.1f} KB)")
    print(f"\nInstallazione in VS Code:")
    print(f"  1. Apri VS Code")
    print(f"  2. Premi Ctrl+Shift+X (Estensioni)")
    print(f"  3. Clicca sui tre puntini (⋯) in alto a destra")
    print(f"  4. Seleziona 'Installa da VSIX...'")
    print(f"  5. Scegli il file: {os.path.basename(output_file)}")
    print(f"  6. Riavvia VS Code")
    
    return output_file

if __name__ == "__main__":
    crea_vsix()
