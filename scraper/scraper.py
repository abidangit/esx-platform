import requests
from bs4 import BeautifulSoup
import psycopg2
from datetime import datetime, timedelta
import os
import time
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from apscheduler.schedulers.background import BackgroundScheduler
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://esx_user:esx_password@postgres:5432/esx_db")
ESX_BASE_URL = os.getenv("ESX_BASE_URL", "https://www.esx.com.et")
SCRAPER_INTERVAL = int(os.getenv("SCRAPER_INTERVAL", 900))  # 15 minutes

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

class ESXScraper:
    def __init__(self):
        self.symbols = ['DASHEN', 'MIDROC', 'AWASH', 'ETHIO', 'ADDIS']
        self.session = requests.Session()
        
    def scrape_prices(self):
        """Scrape current market prices from ESX"""
        logger.info("Starting price scrape...")
        
        try:
            for symbol in self.symbols:
                # Mock data generation (replace with real scraping)
                price_data = self.generate_mock_data(symbol)
                self.insert_price_data(price_data)
                logger.info(f"Scraped data for {symbol}")
            
            logger.info("Price scrape completed successfully")
        except Exception as e:
            logger.error(f"Scraping error: {e}")
    
    def generate_mock_data(self, symbol):
        """Generate mock market data for testing"""
        base_prices = {
            'DASHEN': 50000,
            'MIDROC': 25000,
            'AWASH': 32000,
            'ETHIO': 42000,
            'ADDIS': 15000
        }
        
        base = base_prices.get(symbol, 30000)
        variance = base * 0.02  # 2% variance
        
        open_price = base + random.uniform(-variance, variance)
        close_price = open_price + random.uniform(-variance, variance)
        
        return {
            'symbol': symbol,
            'open_price': round(open_price, 2),
            'high_price': round(max(open_price, close_price) + random.uniform(0, variance), 2),
            'low_price': round(min(open_price, close_price) - random.uniform(0, variance), 2),
            'close_price': round(close_price, 2),
            'volume': random.randint(100000, 2000000),
            'tick_time': datetime.now(),
            'date': datetime.now().date()
        }
    
    def insert_price_data(self, data):
        """Insert scraped data into database"""
        db = SessionLocal()
        try:
            # Get security ID
            result = db.execute(text(
                "SELECT id FROM securities WHERE symbol = :symbol"
            ), {"symbol": data['symbol']})
            security_id = result.scalar()
            
            if not security_id:
                logger.warning(f"Security {data['symbol']} not found")
                return
            
            # Insert tick data
            db.execute(text("""
                INSERT INTO market_ticks 
                (security_id, symbol, open_price, high_price, low_price, close_price, last_price, volume, value, tick_time, date)
                VALUES (:security_id, :symbol, :open_price, :high_price, :low_price, :close_price, :close_price, :volume, :value, :tick_time, :date)
            """), {
                'security_id': security_id,
                'symbol': data['symbol'],
                'open_price': data['open_price'],
                'high_price': data['high_price'],
                'low_price': data['low_price'],
                'close_price': data['close_price'],
                'volume': data['volume'],
                'value': data['close_price'] * data['volume'],
                'tick_time': data['tick_time'],
                'date': data['date']
            })
            
            db.commit()
            logger.info(f"Inserted data for {data['symbol']}")
        except Exception as e:
            logger.error(f"Insert error: {e}")
            db.rollback()
        finally:
            db.close()

def main():
    scraper = ESXScraper()
    scheduler = BackgroundScheduler()
    
    # Schedule scraper to run every 15 minutes
    scheduler.add_job(scraper.scrape_prices, 'interval', seconds=SCRAPER_INTERVAL)
    scheduler.start()
    
    logger.info(f"ESX Scraper started. Running every {SCRAPER_INTERVAL} seconds")
    
    try:
        # Run initial scrape
        scraper.scrape_prices()
        
        # Keep scheduler running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Scraper stopped")
        scheduler.shutdown()

if __name__ == "__main__":
    main()
