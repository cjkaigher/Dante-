#!/usr/bin/env python3
# setup.py — Script di installazione per Dante+

from setuptools import setup, find_packages
import os

# Legge il README
with open("README.md", "r", encoding="utf-8") as f:
    descrizione_lunga = f.read()

# Raccoglie i file della libreria standard
dati_pacchetto = []
for radice, cartelle, file_list in os.walk("libreria_standard"):
    for nome_file in file_list:
        if nome_file.endswith(".py"):
            dati_pacchetto.append(os.path.join(radice, nome_file))

setup(
    name="danteplus",
    version="1.0.0",
    author="Dante+ Team",
    author_email="danteplus@esempio.it",
    description="Dante+ — Il linguaggio di programmazione italiano",
    long_description=descrizione_lunga,
    long_description_content_type="text/markdown",
    url="https://github.com/danteplus/danteplus",
    license="MIT",
    python_requires=">=3.9",
    packages=find_packages(),
    py_modules=[
        "dante",
        "dante_token",
        "dante_lexer",
        "dante_ast",
        "dante_parser",
        "dante_interprete",
    ],
    package_data={
        "": ["libreria_standard/*.py"],
    },
    data_files=[
        ("share/danteplus/esempi", [
            "esempi/01_calcolatrice.dante",
            "esempi/02_rubrica.dante",
            "esempi/03_meteo.dante",
            "esempi/04_indovina_numero.dante",
            "esempi/05_analisi_dati.dante",
            "esempi/06_interfaccia_grafica.dante",
        ]),
    ],
    entry_points={
        "console_scripts": [
            "dante=dante:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Education",
        "Topic :: Software Development :: Interpreters",
        "Natural Language :: Italian",
        "Operating System :: OS Independent",
    ],
    keywords="italiano linguaggio programmazione interprete educazione",
)
