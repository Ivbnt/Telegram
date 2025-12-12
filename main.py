import os
import logging
import asyncio
import requests
import time
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv

try:
    from pyppeteer import launch
    PUPPETEER_AVAILABLE = True
except ImportError:
    PUPPETEER_AVAILABLE = False

# Configuration logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Charger les variables d'environnement
load_dotenv()
CHAT_ID = int(os.getenv("CHAT_ID", "0"))
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

MAX_PRICE = 150

SEARCH_KEYWORDS = [
    "préampli vintage",
    "compressor analogique",
    "preamp vintage",
    "synthé analogique",
    "clavier vintage"
]

logger.info(f"Puppeteer disponible: {PUPPETEER_AVAILABLE}")

# ========================================
# SCRAPER AVEC PUPPETEER (FONCTIONNE!)
# ========================================

async def scrape_ebay_puppeteer():
    """Scraper eBay avec Puppeteer - Version qui fonctionne vraiment!"""
    results = []
    browser = None
    
    try:
        browser = await launch(headless=True, args=['--no-sandbox', '--disable-setuid-sandbox'])
        
        for q in SEARCH_KEYWORDS:
            try:
                logger.info(f"[Puppeteer] Scraping eBay: {q}")
                
                page = await browser.newPage()
                await page.goto(
                    f"https://www.ebay.fr/sch/i.html?_nkw={q.replace(' ', '+')}&_sop=10&_udlo=0&_udhi={MAX_PRICE}",
                    waitUntil='networkidle2'
                )
                
                # Attendre que les annonces se chargent
                try:
                    await page.waitForSelector('.s-item', timeout=10000)
                except:
                    logger.warning(f"Timeout attente .s-item pour '{q}'")
                
                content = await page.content()
                soup = BeautifulSoup(content, "html.parser")
                
                items = soup.select(".s-item")
                logger.info(f"eBay {q}: {len(items)} éléments trouvés")
                
                for item in items:
                    try:
                        title_el = item.select_one(".s-item__title")
                        price_el = item.select_one(".s-item__price")
                        link_el = item.select_one("a.s-item__link")
                        
                        if not all([title_el, price_el, link_el]):
                            continue
                        
                        title = title_el.text.strip()
                        price_text = price_el.text.strip()
                        link = link_el.get("href", "")
                        
                        try:
                            price = float(price_text.split()[0].replace(",", ".").replace("€", ""))
                        except (ValueError, IndexError):
                            continue
                        
                        if price <= MAX_PRICE and title and link:
                            results.append((title, int(price), link))
                            
                    except (ValueError, AttributeError, IndexError):
                        continue
                
                await page.close()
                await asyncio.sleep(2)
                
            except Exception as e:
                logger.error(f"Erreur eBay '{q}' (Puppeteer): {e}")
        
        logger.info(f"eBay (Puppeteer): {len(results)} annonces trouvées")
        
    except Exception as e:
        logger.error(f"Erreur Puppeteer eBay: {e}")
    finally:
        if browser:
            await browser.close()
    
    return results


async def scrape_leboncoin_puppeteer():
    """Scraper LeBonCoin avec Puppeteer"""
    results = []
    browser = None
    
    try:
        browser = await launch(headless=True, args=['--no-sandbox', '--disable-setuid-sandbox'])
        
        for q in SEARCH_KEYWORDS:
            try:
                logger.info(f"[Puppeteer] Scraping LeBonCoin: {q}")
                
                page = await browser.newPage()
                await page.goto(
                    f"https://www.leboncoin.fr/recherche?category=29&text={q.replace(' ', '%20')}",
                    waitUntil='networkidle2'
                )
                
                # Attendre les annonces
                try:
                    await page.waitForSelector('a[data-test-id="ad-item-link"]', timeout=10000)
                except:
                    logger.warning(f"Timeout attente annonces LBC pour '{q}'")
                
                content = await page.content()
                soup = BeautifulSoup(content, "html.parser")
                
                items = soup.select("a[data-test-id='ad-item-link']")
                if not items:
                    items = soup.select("a.styles_adCard")
                
                logger.info(f"LeBonCoin {q}: {len(items)} éléments trouvés")
                
                for item in items:
                    try:
                        title = item.get("title", "").strip()
                        if not title:
                            title = item.text.strip()
                        
                        price_el = item.select_one("[data-qa-id='aditem_price']")
                        if not price_el:
                            price_el = item.find("span", string=lambda s: "€" in (s or ""))
                        
                        if price_el:
                            price_text = price_el.text.strip()
                            price = int(price_text.replace("€", "").replace(" ", "").split(',')[0])
                        else:
                            continue
                        
                        link = item.get("href", "")
                        if not link.startswith("http"):
                            link = "https://www.leboncoin.fr" + link
                        
                        if title and price and price <= MAX_PRICE:
                            results.append((title, price, link))
                            
                    except (ValueError, AttributeError):
                        continue
                
                await page.close()
                await asyncio.sleep(2)
                
            except Exception as e:
                logger.error(f"Erreur LBC '{q}' (Puppeteer): {e}")
        
        logger.info(f"LeBonCoin (Puppeteer): {len(results)} annonces trouvées")
        
    except Exception as e:
        logger.error(f"Erreur Puppeteer LeBonCoin: {e}")
    finally:
        if browser:
            await browser.close()
    
    return results


# ========================================
# FALLBACK: SCRAPER SIMPLE (LIMITÉ)
# ========================================

def scrape_ebay_simple():
    """Scraper eBay simple - Fonctionne rarement"""
    results = []
    
    for q in SEARCH_KEYWORDS:
        try:
            url = f"https://www.ebay.fr/sch/i.html?_nkw={q.replace(' ', '+')}&_sop=10&_udlo=0&_udhi={MAX_PRICE}"
            headers = {
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            items = soup.select(".s-item")
            
            for item in items:
                try:
                    title_el = item.select_one(".s-item__title")
                    price_el = item.select_one(".s-item__price")
                    link_el = item.select_one("a.s-item__link")
                    
                    if not all([title_el, price_el, link_el]):
                        continue
                    
                    title = title_el.text.strip()
                    price_text = price_el.text.strip()
                    link = link_el.get("href", "")
                    
                    try:
                        price = float(price_text.split()[0].replace(",", ".").replace("€", ""))
                    except (ValueError, IndexError):
                        continue
                    
                    if price <= MAX_PRICE:
                        results.append((title, int(price), link))
                        
                except (ValueError, AttributeError, IndexError):
                    continue
            
            time.sleep(1)
            
        except Exception as e:
            logger.warning(f"eBay simple échoué: {e}")
    
    return results


def scrape_leboncoin_simple():
    """Scraper LeBonCoin simple - Probablement 403"""
    results = []
    
    for q in SEARCH_KEYWORDS:
        try:
            url = f"https://www.leboncoin.fr/recherche?category=29&text={q.replace(' ', '%20')}"
            headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}
            
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 403:
                logger.warning("LeBonCoin: 403 Forbidden")
                return results
            
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            items = soup.select("a[data-test-id='ad-item-link']")
            
            for item in items:
                try:
                    title = item.get("title", "").strip()
                    price_el = item.select_one("[data-qa-id='aditem_price']")
                    
                    if price_el:
                        price_text = price_el.text.strip()
                        price = int(price_text.replace("€", "").replace(" ", ""))
                    else:
                        continue
                    
                    link = item.get("href", "")
                    if not link.startswith("http"):
                        link = "https://www.leboncoin.fr" + link
                    
                    if price <= MAX_PRICE:
                        results.append((title, price, link))
                        
                except (ValueError, AttributeError):
                    continue
            
            time.sleep(1)
            
        except Exception as e:
            logger.warning(f"LBC simple échoué: {e}")
    
    return results


# ========================================
# ALERTE TELEGRAM
# ========================================

def send_alert(title, price, url):
    """Envoyer une alerte via Telegram"""
    try:
        text = f"🔥 *BON PLAN DÉTECTÉ !*\n\n🎹 {title}\n💶 *{price}€*\n🔗 {url}"
        response = requests.get(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            params={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"},
            timeout=10
        )
        if response.status_code == 200:
            logger.info(f"✅ Alerte envoyée: {title} - {price}€")
        else:
            logger.error(f"❌ Erreur Telegram: {response.text}")
    except Exception as e:
        logger.error(f"Erreur alerte: {e}")

# ========================================
# COMMANDES TELEGRAM
# ========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "🤖 Bot Surveillance Vintage 🔥\n\n"
    if PUPPETEER_AVAILABLE:
        msg += "✅ Puppeteer activé - Scraping avancé fonctionnel!\n\n"
    else:
        msg += "⚠️ Puppeteer non installé - Scraping limité\n\n"
    msg += "Je cherche: Préampli, Compressor, Synthé, Clavier vintage\nBudget max: 150€\n\n/help"
    await update.message.reply_text(msg)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "📖 Aide\n\n"
    if PUPPETEER_AVAILABLE:
        msg += "✅ Puppeteer est installé - Le scraping fonctionne!\n\n"
    else:
        msg += "⚠️ Pour activer le scraping complètement:\n`pip install pyppeteer`\n\n"
    msg += "Je scanne LeBonCoin et eBay automatiquement."
    await update.message.reply_text(msg)

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status_text = "✅ Bot actif\n\n"
    if PUPPETEER_AVAILABLE:
        status_text += "🟢 Puppeteer: ACTIF\n"
        status_text += "📊 Scraping: EN PLEINE CAPACITÉ"
    else:
        status_text += "🔴 Puppeteer: NON INSTALLÉ\n"
        status_text += "📊 Scraping: CAPACITÉ RÉDUITE"
    await update.message.reply_text(status_text)

# ========================================
# BOUCLE PRINCIPALE
# ========================================

async def scraper_loop():
    """Boucle de scraping continue"""
    sent_memory = set()
    
    logger.info("🔍 Démarrage du scraper...")
    if not PUPPETEER_AVAILABLE:
        logger.warning("⚠️ Puppeteer non disponible - Capacité réduite")
    
    while True:
        try:
            logger.info("🔍 Scan en cours...")
            
            if PUPPETEER_AVAILABLE:
                logger.info("Utilisant Puppeteer (navigateur automatisé)")
                # Scraper avec Puppeteer (fonctionne vraiment!)
                leboncoin = await scrape_leboncoin_puppeteer()
                ebay = await scrape_ebay_puppeteer()
            else:
                logger.info("Utilisant fallback HTTP simple (capacité réduite)")
                # Fallback simple
                leboncoin = scrape_leboncoin_simple()
                ebay = scrape_ebay_simple()
            
            all_results = leboncoin + ebay
            
            if all_results:
                logger.info(f"📊 Total: {len(all_results)} annonces trouvées")
            else:
                logger.info("Aucune annonce trouvée ce scan")
            
            # Envoyer alertes
            for title, price, url in all_results:
                key = f"{title}-{price}"
                if key not in sent_memory:
                    send_alert(title, price, url)
                    sent_memory.add(key)
            
            if len(sent_memory) > 10000:
                sent_memory.clear()
                logger.info("🗑️ Mémoire nettoyée")
            
            await asyncio.sleep(120)  # Scan toutes les 2 minutes
            
        except asyncio.CancelledError:
            logger.info("Scraper arrêté")
            break
        except Exception as e:
            logger.error(f"❌ Erreur: {e}")
            await asyncio.sleep(60)

# ========================================
# RUN TELEGRAM
# ========================================

async def main():
    """Fonction principale"""
    
    if not BOT_TOKEN or BOT_TOKEN == "":
        logger.error("❌ BOT_TOKEN manquant dans .env")
        return
    if CHAT_ID == 0:
        logger.error("❌ CHAT_ID manquant dans .env")
        return
    
    logger.info("✅ Configuration valide")
    if PUPPETEER_AVAILABLE:
        logger.info("🟢 Puppeteer disponible - Scraping complet!")
    else:
        logger.info("⚠️ Puppeteer non installé - Installez avec: pip install pyppeteer")
    
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("status", status))

    async with app:
        await app.start()
        scraper_task = asyncio.create_task(scraper_loop())
        
        try:
            await app.updater.start_polling()
            logger.info("🚀 Bot démarré!")
            await asyncio.gather(scraper_task, return_exceptions=True)
        except KeyboardInterrupt:
            logger.info("⏹️ Arrêt...")
        finally:
            scraper_task.cancel()
            await app.stop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot arrêté")
