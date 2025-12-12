# 🚀 GUIDE DE SETUP COMPLET

## Vérifier l'installation

```bash
cd /home/ivane/bot-telegram
source venv/bin/activate
pip list | grep -E "telegram|requests|beautifulsoup|pyppeteer"
```

Vous devriez voir:
```
beautifulsoup4
pyppeteer
python-dotenv
python-telegram-bot
requests
```

## Configurer les Credentials

### 1. Créer un Bot Telegram

Ouvrir Telegram et aller à [@BotFather](https://t.me/botfather):
- Tapez `/newbot`
- Donnez un nom à votre bot
- Vous recevez un token: `123456:ABCdef...`

### 2. Récupérer votre CHAT_ID

Ouvrir Telegram et aller à [@userinfobot](https://t.me/userinfobot):
- Vous recevez votre ID: `5779076818` (ou un autre numéro)

### 3. Éditer `.env`

```bash
cd /home/ivane/bot-telegram
nano .env
```

Ajouter (remplacer par VOS vraies valeurs):
```
CHAT_ID=5779076818
BOT_TOKEN=123456:ABCdefghijklmnop
```

Sauvegarder: `Ctrl+X` puis `Y` puis `Enter`

## Lancer le Bot

### Option 1: Lancement direct

```bash
cd /home/ivane/bot-telegram
source venv/bin/activate
python main.py
```

### Option 2: Via le script (plus facile)

```bash
cd /home/ivane/bot-telegram
./run.sh
```

### Option 3: En arrière-plan (Linux/Mac)

```bash
cd /home/ivane/bot-telegram
nohup python main.py > bot.log 2>&1 &
```

Voir les logs:
```bash
tail -f /home/ivane/bot-telegram/bot.log
```

## Premier lancement

La première fois, vous verrez:
```
[INFO] Starting Chromium download.
[INFO] Downloaded 150MB...
```

C'est normal! Puppeteer télécharge le navigateur Chromium (~150MB).

Après, les lancements seront plus rapides.

## Tester dans Telegram

1. Ouvrir Telegram
2. Chercher le bot que vous avez créé
3. Envoyer `/start`
4. Attendez le premier scan (2 minutes max)
5. Vous recevrez les annonces trouvées!

## Arrêter le Bot

Dans le terminal:
```bash
Ctrl+C
```

## Logs en temps réel

Le bot affiche en direct:
- Les sites en cours de scan
- Les annonces trouvées
- Les erreurs éventuelles

Exemple:
```
2025-12-12 11:25:00 - INFO - 🔍 Scan en cours...
2025-12-12 11:25:02 - INFO - [Puppeteer] Scraping eBay: préampli vintage
2025-12-12 11:25:08 - INFO - eBay: 3 annonces trouvées
2025-12-12 11:25:09 - INFO - ✅ Alerte envoyée: Neve 1073 Preamp...
```

## Vérification Quick

```bash
# Vérifier que Puppeteer est installé
source venv/bin/activate
python -c "import pyppeteer; print('✅ Puppeteer OK')"

# Vérifier la config .env
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(f'CHAT_ID: {os.getenv(\"CHAT_ID\")}'); print(f'BOT_TOKEN: {os.getenv(\"BOT_TOKEN\")[:20]}...')"
```

## Modifications Utiles

### Changer le budget max
`main.py` ligne 26:
```python
MAX_PRICE = 200  # Au lieu de 150
```

### Ajouter des mots-clés
`main.py` lignes 28-33:
```python
SEARCH_KEYWORDS = [
    "préampli vintage",
    "VOS PROPRES MOTS-CLÉS",
]
```

### Changer la fréquence de scan
`main.py` ligne 351:
```python
await asyncio.sleep(300)  # 300 secondes = 5 minutes (au lieu de 120 = 2 min)
```

---

**Succès!** Si tout fonctionne, vous recevrez les annonces dans Telegram! 🎉
