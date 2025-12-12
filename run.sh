#!/bin/bash

cd "$(dirname "$0")"

# Activer l'environnement virtuel
source venv/bin/activate

echo "🚀 Démarrage du bot..."
python main.py
