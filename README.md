# 🤖 Bot Telegram - Surveillance Annonces Vintage

Un bot Telegram qui surveille **LeBonCoin** et **eBay** pour trouver des équipements audio vintage pas cher (≤150€).

## ✅ État Actuel : FONCTIONNE MAINTENANT! 🚀

Depuis la mise à jour avec **Puppeteer**, le bot peut vraiment scraper les sites.

## Installation Rapide

```bash
cd /home/ivane/bot-telegram

# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Configurer les credentials dans .env
# (voir section Configuration ci-dessous)

# 3. Lancer le bot
python main.py
```

## Configuration

### 1. Récupérer les credentials Telegram

**BOT_TOKEN :**
- Parlez à [@BotFather](https://t.me/botfather)
- Tapez `/newbot` et suivez les instructions
- Vous recevrez quelque chose comme: `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`

**CHAT_ID :**
- Envoyez n'importe quel message à [@userinfobot](https://t.me/userinfobot)
- Vous recevrez votre ID utilisateur

### 2. Ajouter dans `.env`

```
CHAT_ID=votre_numero
BOT_TOKEN=votre_token_complet
```

## Fonctionnement

- **Scraping** : Utilise Puppeteer (navigateur headless automatisé)
- **Fréquence** : Scanne toutes les 2 minutes
- **Recherche** : 5 mots-clés (préampli, compressor, synthé, clavier vintage)
- **Alertes** : Envoie une notification Telegram pour chaque annonce ≤150€
- **Déduplication** : N'envoie pas deux fois la même annonce

## Commandes Telegram

- `/start` - Démarre le bot
- `/help` - Affiche l'aide
- `/status` - État du bot (Puppeteer actif ou non)

## Modification des Paramètres

Éditez `main.py` :

```python
MAX_PRICE = 150  # Budget max (ligne ~25)

SEARCH_KEYWORDS = [  # Mots-clés (ligne ~27)
    "préampli vintage",
    "compressor analogique",
    # ...
]

await asyncio.sleep(120)  # Délai en secondes (ligne ~350)
```

## Comment ça marche?

1. **Puppeteer** lance un navigateur Chromium headless
2. **Navigue** vers LeBonCoin et eBay
3. **Attend** que le JavaScript charge les annonces
4. **Parse** le HTML avec BeautifulSoup
5. **Filtre** par prix (≤150€)
6. **Envoie** les alertes via Telegram

## Dépendances

```
python-telegram-bot  # Bot Telegram
requests             # Requêtes HTTP
beautifulsoup4       # Parsing HTML
python-dotenv        # Charger .env
pyppeteer            # Navigateur headless (CRUCIAL!)
```

La première exécution télécharge Chromium (~150MB) - c'est normal!

## Architecture

```
/home/ivane/bot-telegram/
├── main.py           # Code principal
├── .env              # Credentials (À configurer!)
├── .gitignore        # Ignore les secrets
├── requirements.txt  # Dépendances
├── run.sh            # Script de lancement
└── README.md         # Ce fichier
```

## Troubleshooting

### "Chromium not found" / Téléchargement du navigateur
→ C'est normal! Puppeteer télécharge Chromium la première fois (~150MB)
→ La prochaine exécution sera plus rapide

### "Telegram API error"
→ Vérifiez que BOT_TOKEN et CHAT_ID sont corrects dans `.env`

### Le bot reçoit aucun message
→ Vérifiez que vous avez lancé `/start` dans le chat Telegram

### Aucune annonce trouvée
→ C'est normal si peu de résultats pour les critères
→ Attendez le prochain scan (2 minutes)
→ Vérifiez les logs (affichage en temps réel)

## Améliorations Possibles

1. **Base de données** : Sauvegarder les annonces vues
2. **Filtres avancés** : Par région, par vendeur, condition...
3. **Notifications multiples** : Plusieurs chats Telegram
4. **Stats** : Nombre d'annonces par jour/semaine
5. **API propres** : LeBonCoin/eBay API officielles si disponibles

## Logs

Le bot affiche les logs en temps réel :

```
2025-12-12 11:23:00,000 - INFO - 🔍 Scan en cours...
2025-12-12 11:23:01,000 - INFO - [Puppeteer] Scraping eBay: préampli vintage
2025-12-12 11:23:05,000 - INFO - eBay: 2 annonces trouvées
2025-12-12 11:23:06,000 - INFO - ✅ Alerte envoyée: Preamp Neve 1073...
```

## Performance

- **Temps par scan** : ~30-60 secondes (Puppeteer + 2 sites)
- **Utilisation mémoire** : ~200-300 MB
- **CPU** : Utilisation modérée pendant les scans
- **Réseau** : ~2-5 MB par scan

## Notes

- Les deux sites (LeBonCoin, eBay) modifient régulièrement leur structure HTML
- Si le scraping casse, les sélecteurs CSS peuvent nécessiter une mise à jour
- Puppeteer = **navigateur automatisé = plus lent mais plus fiable** que HTTP pur

## Créé

Décembre 2025 | Python 3.12+ | Telegram Bot API

---

**👉 Prêt à lancer ?** → `python main.py`


