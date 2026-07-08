import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import time
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from apscheduler.schedulers.background import BackgroundScheduler
import redis

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://esx_user:esx_password@postgres:5432/esx_db")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)

class TechnicalAnalytics:
    def __init__(self):
        self.symbols = ['DASHEN', 'MIDROC', 'AWASH', 'ETHIO', 'ADDIS']
    
    def calculate_indicators(self, symbol, period_days=200):
        """Calculate technical indicators for a security"""
        db = SessionLocal()
        try:
            # Fetch price history
            query = text("""
                SELECT tick_time, close_price, volume
                FROM market_ticks
                WHERE symbol = :symbol
                AND date >= CURRENT_DATE - INTERVAL ':period days'
                ORDER BY tick_time ASC
            """)
            
            df = pd.read_sql(query, db.connection(), params={'symbol': symbol, 'period': period_days})
            
            if df.empty:
                logger.warning(f"No data found for {symbol}")
                return None
            
            # Calculate indicators
            indicators = {
                'symbol': symbol,
                'sma_20': self.calculate_sma(df['close_price'], 20),
                'sma_50': self.calculate_sma(df['close_price'], 50),
                'sma_200': self.calculate_sma(df['close_price'], 200),
                'ema_12': self.calculate_ema(df['close_price'], 12),
                'ema_26': self.calculate_ema(df['close_price'], 26),
                'rsi_14': self.calculate_rsi(df['close_price'], 14),
                'macd': self.calculate_macd(df['close_price']),
                'bollinger': self.calculate_bollinger_bands(df['close_price'], 20),
                'atr_14': self.calculate_atr(df, 14),
                'obv': self.calculate_obv(df),
            }
            
            return indicators
        except Exception as e:
            logger.error(f"Calculation error for {symbol}: {e}")
            return None
        finally:
            db.close()
    
    def calculate_sma(self, prices, period):
        """Simple Moving Average"""
        if len(prices) < period:
            return None
        return prices.tail(period).mean()
    
    def calculate_ema(self, prices, period):
        """Exponential Moving Average"""
        if len(prices) < period:
            return None
        return prices.ewm(span=period, adjust=False).mean().iloc[-1]
    
    def calculate_rsi(self, prices, period=14):
        """Relative Strength Index"""
        if len(prices) < period:
            return None
        
        deltas = prices.diff()
        seed = deltas[:period+1]
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        
        rs = up / down if down != 0 else 0
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_macd(self, prices, fast=12, slow=26, signal=9):
        """MACD Indicator"""
        if len(prices) < slow:
            return {'macd': None, 'signal': None, 'histogram': None}
        
        ema_fast = prices.ewm(span=fast, adjust=False).mean()
        ema_slow = prices.ewm(span=slow, adjust=False).mean()
        
        macd = ema_fast - ema_slow
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        histogram = macd - signal_line
        
        return {
            'macd': macd.iloc[-1],
            'signal': signal_line.iloc[-1],
            'histogram': histogram.iloc[-1]
        }
    
    def calculate_bollinger_bands(self, prices, period=20, num_std=2):
        """Bollinger Bands"""
        if len(prices) < period:
            return {'upper': None, 'middle': None, 'lower': None}
        
        middle = prices.tail(period).mean()
        std = prices.tail(period).std()
        
        return {
            'upper': middle + (std * num_std),
            'middle': middle,
            'lower': middle - (std * num_std)
        }
    
    def calculate_atr(self, df, period=14):
        """Average True Range"""
        if len(df) < period:
            return None
        
        high = df['high_price'] if 'high_price' in df.columns else df['close_price']
        low = df['low_price'] if 'low_price' in df.columns else df['close_price']
        close = df['close_price']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.tail(period).mean()
        
        return atr
    
    def calculate_obv(self, df):
        """On Balance Volume"""
        obv = (np.sign(df['close_price'].diff()) * df['volume']).fillna(0).cumsum()
        return obv.iloc[-1]
    
    def generate_signals(self, indicators):
        """Generate trading signals based on indicators"""
        if not indicators:
            return None
        
        signals = []
        
        # RSI signal
        rsi = indicators.get('rsi_14')
        if rsi and rsi < 30:
            signals.append(('buy', 0.3, 'RSI oversold'))
        elif rsi and rsi > 70:
            signals.append(('sell', 0.3, 'RSI overbought'))
        
        # MACD signal
        macd_data = indicators.get('macd', {})
        if macd_data.get('macd') and macd_data.get('signal'):
            if macd_data['macd'] > macd_data['signal']:
                signals.append(('buy', 0.25, 'MACD bullish'))
            else:
                signals.append(('sell', 0.25, 'MACD bearish'))
        
        # SMA crossover signal
        sma_20 = indicators.get('sma_20')
        sma_50 = indicators.get('sma_50')
        if sma_20 and sma_50:
            if sma_20 > sma_50:
                signals.append(('buy', 0.2, 'SMA crossover bullish'))
            else:
                signals.append(('sell', 0.2, 'SMA crossover bearish'))
        
        if not signals:
            return ('hold', 0, 'Neutral')
        
        # Calculate composite signal
        buy_score = sum(s[1] for s in signals if s[0] == 'buy')
        sell_score = sum(s[1] for s in signals if s[0] == 'sell')
        
        if buy_score > sell_score:
            return ('buy', min(buy_score * 100, 100), 'Multiple bullish signals')
        elif sell_score > buy_score:
            return ('sell', min(sell_score * 100, 100), 'Multiple bearish signals')
        else:
            return ('hold', 50, 'Mixed signals')
    
    def save_indicators(self, symbol, indicators, signal):
        """Save indicators to database"""
        db = SessionLocal()
        try:
            # Get security ID
            result = db.execute(text(
                "SELECT id FROM securities WHERE symbol = :symbol"
            ), {"symbol": symbol})
            security_id = result.scalar()
            
            if not security_id:
                logger.warning(f"Security {symbol} not found")
                return
            
            macd_data = indicators.get('macd', {})
            bollinger = indicators.get('bollinger', {})
            
            # Insert or update indicators
            db.execute(text("""
                INSERT INTO technical_indicators 
                (security_id, symbol, sma_20, sma_50, sma_200, ema_12, ema_26, rsi_14, 
                 macd, macd_signal, macd_histogram, bollinger_upper, bollinger_middle, 
                 bollinger_lower, atr_14, obv, signal_type, signal_strength)
                VALUES (:security_id, :symbol, :sma_20, :sma_50, :sma_200, :ema_12, :ema_26, :rsi_14,
                        :macd, :macd_signal, :macd_histogram, :bb_upper, :bb_middle, 
                        :bb_lower, :atr_14, :obv, :signal_type, :signal_strength)
                ON CONFLICT (symbol) DO UPDATE SET
                    sma_20 = EXCLUDED.sma_20,
                    sma_50 = EXCLUDED.sma_50,
                    rsi_14 = EXCLUDED.rsi_14,
                    signal_type = EXCLUDED.signal_type
            """), {
                'security_id': security_id,
                'symbol': symbol,
                'sma_20': indicators.get('sma_20'),
                'sma_50': indicators.get('sma_50'),
                'sma_200': indicators.get('sma_200'),
                'ema_12': indicators.get('ema_12'),
                'ema_26': indicators.get('ema_26'),
                'rsi_14': indicators.get('rsi_14'),
                'macd': macd_data.get('macd'),
                'macd_signal': macd_data.get('signal'),
                'macd_histogram': macd_data.get('histogram'),
                'bb_upper': bollinger.get('upper'),
                'bb_middle': bollinger.get('middle'),
                'bb_lower': bollinger.get('lower'),
                'atr_14': indicators.get('atr_14'),
                'obv': indicators.get('obv'),
                'signal_type': signal[0],
                'signal_strength': signal[1]
            })
            
            db.commit()
            logger.info(f"Saved indicators for {symbol}")
        except Exception as e:
            logger.error(f"Save error: {e}")
            db.rollback()
        finally:
            db.close()
    
    def run_analysis(self):
        """Run full analysis for all symbols"""
        logger.info("Starting technical analysis...")
        
        for symbol in self.symbols:
            try:
                indicators = self.calculate_indicators(symbol)
                if indicators:
                    signal = self.generate_signals(indicators)
                    self.save_indicators(symbol, indicators, signal)
                    
                    # Cache in Redis
                    redis_client.setex(
                        f"indicators:{symbol}",
                        3600,  # 1 hour TTL
                        str(indicators)
                    )
                    
                    logger.info(f"Analyzed {symbol}: Signal={signal[0]}, Strength={signal[1]}%")
            except Exception as e:
                logger.error(f"Analysis error for {symbol}: {e}")
        
        logger.info("Technical analysis completed")

def main():
    analytics = TechnicalAnalytics()
    scheduler = BackgroundScheduler()
    
    # Schedule analysis to run every 30 minutes
    scheduler.add_job(analytics.run_analysis, 'interval', minutes=30)
    scheduler.start()
    
    logger.info("Analytics Engine started. Running every 30 minutes")
    
    try:
        # Run initial analysis
        analytics.run_analysis()
        
        # Keep scheduler running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Analytics Engine stopped")
        scheduler.shutdown()

if __name__ == "__main__":
    main()
