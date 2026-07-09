import os
import logging
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import redis
import requests
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import pickle
import feedparser
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from apscheduler.schedulers.background import BackgroundScheduler
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://esx_user:esx_password@postgres:5432/esx_db")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)

class AIDecisionEngine:
    """
    AI/ML Decision Making System for Ethiopian Securities Exchange
    - Sentiment Analysis from news and social media
    - Market Intelligence and trend analysis
    - Price prediction using ML models
    - Dynamic buy/sell recommendations
    - Risk assessment
    """
    
    def __init__(self):
        self.symbols = ['DASHEN', 'MIDROC', 'AWASH', 'ETHIO', 'ADDIS']
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        self.model = None
        self.scaler = StandardScaler()
        self.load_model()
    
    def load_model(self):
        """Load pre-trained ML model or train new one"""
        try:
            with open('models/price_predictor.pkl', 'rb') as f:
                self.model = pickle.load(f)
            logger.info("Pre-trained model loaded")
        except:
            logger.info("No pre-trained model found. Training new model...")
            self.train_model()
    
    def train_model(self):
        """Train Random Forest model on historical data"""
        db = SessionLocal()
        try:
            # Fetch historical data
            query = text("""
                SELECT mt.close_price, mt.volume, mt.high_price, mt.low_price,
                       COUNT(*) OVER (PARTITION BY mt.symbol ORDER BY mt.tick_time ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) as volume_ma_20,
                       LAG(mt.close_price) OVER (PARTITION BY mt.symbol ORDER BY mt.tick_time) as prev_close
                FROM market_ticks mt
                WHERE mt.date >= CURRENT_DATE - INTERVAL '90 days'
                ORDER BY mt.tick_time
            """)
            
            df = pd.read_sql(query, db.connection())
            
            if len(df) < 100:
                logger.warning("Insufficient data for training")
                return
            
            # Feature engineering
            df['price_change'] = df['close_price'].pct_change()
            df['volatility'] = df['price_change'].rolling(20).std()
            df['volume_change'] = df['volume'].pct_change()
            df['high_low_ratio'] = df['high_price'] / df['low_price']
            
            # Create target: 1 if price goes up next day, 0 otherwise
            df['target'] = (df['close_price'].shift(-1) > df['close_price']).astype(int)
            
            # Drop NaN values
            df = df.dropna()
            
            features = ['volume', 'price_change', 'volatility', 'volume_change', 'high_low_ratio']
            X = df[features]
            y = df['target']
            
            # Train model
            self.model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
            self.model.fit(X, y)
            
            # Save model
            os.makedirs('models', exist_ok=True)
            with open('models/price_predictor.pkl', 'wb') as f:
                pickle.dump(self.model, f)
            
            logger.info(f"Model trained with accuracy: {self.model.score(X, y):.2%}")
        except Exception as e:
            logger.error(f"Model training error: {e}")
        finally:
            db.close()
    
    def fetch_market_news(self, symbol):
        """Fetch news and market intelligence for symbol"""
        news_sources = [
            f"https://feeds.bloomberg.com/markets/news.rss",
            f"https://feeds.reuters.com/finance/worldNews",
            f"https://feeds.ft.com/world",
        ]
        
        articles = []
        for source in news_sources:
            try:
                feed = feedparser.parse(source)
                for entry in feed.entries[:5]:
                    if symbol.lower() in entry.title.lower() or symbol.lower() in entry.get('summary', '').lower():
                        articles.append({
                            'title': entry.title,
                            'summary': entry.get('summary', ''),
                            'link': entry.link,
                            'published': entry.get('published', ''),
                            'source': source
                        })
            except Exception as e:
                logger.error(f"Error fetching from {source}: {e}")
        
        return articles
    
    def perform_sentiment_analysis(self, text):
        """Perform sentiment analysis on text using VADER"""
        scores = self.sentiment_analyzer.polarity_scores(text)
        return scores
    
    def analyze_market_sentiment(self, symbol):
        """Comprehensive sentiment analysis for a symbol"""
        try:
            articles = self.fetch_market_news(symbol)
            
            if not articles:
                logger.warning(f"No news found for {symbol}")
                return {'sentiment': 'neutral', 'score': 0, 'articles': 0}
            
            sentiment_scores = []
            
            for article in articles:
                text = f"{article['title']} {article.get('summary', '')}"
                scores = self.perform_sentiment_analysis(text)
                sentiment_scores.append(scores['compound'])
            
            avg_sentiment = np.mean(sentiment_scores)
            
            # Classify sentiment
            if avg_sentiment > 0.1:
                sentiment = 'positive'
            elif avg_sentiment < -0.1:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            return {
                'sentiment': sentiment,
                'score': float(avg_sentiment),
                'articles': len(articles),
                'confidence': float(np.std(sentiment_scores)) if len(sentiment_scores) > 1 else 0
            }
        except Exception as e:
            logger.error(f"Sentiment analysis error for {symbol}: {e}")
            return {'sentiment': 'neutral', 'score': 0, 'articles': 0}
    
    def predict_price_direction(self, symbol):
        """Predict next day price direction using ML model"""
        db = SessionLocal()
        try:
            query = text("""
                SELECT mt.close_price, mt.volume, mt.high_price, mt.low_price
                FROM market_ticks mt
                WHERE mt.symbol = :symbol
                ORDER BY mt.tick_time DESC
                LIMIT 20
            """)
            
            df = pd.read_sql(query, db.connection(), params={'symbol': symbol})
            
            if len(df) < 20:
                logger.warning(f"Insufficient data for prediction: {symbol}")
                return {'direction': 'hold', 'confidence': 0, 'probability': 0.5}
            
            df = df.sort_values('tick_time')
            
            # Feature engineering
            df['price_change'] = df['close_price'].pct_change()
            df['volatility'] = df['price_change'].rolling(20).std()
            df['volume_change'] = df['volume'].pct_change()
            df['high_low_ratio'] = df['high_price'] / df['low_price']
            
            # Get latest features
            features = ['volume', 'price_change', 'volatility', 'volume_change', 'high_low_ratio']
            X = df[features].fillna(0).tail(1)
            
            if self.model:
                prediction = self.model.predict(X)[0]
                probability = self.model.predict_proba(X)[0][1]
                
                direction = 'up' if prediction == 1 else 'down'
                confidence = max(probability, 1 - probability)
                
                return {
                    'direction': direction,
                    'confidence': float(confidence),
                    'probability': float(probability)
                }
            else:
                return {'direction': 'hold', 'confidence': 0, 'probability': 0.5}
        except Exception as e:
            logger.error(f"Prediction error for {symbol}: {e}")
            return {'direction': 'hold', 'confidence': 0, 'probability': 0.5}
        finally:
            db.close()
    
    def calculate_risk_score(self, symbol):
        """Calculate risk score for a security"""
        db = SessionLocal()
        try:
            # Volatility risk
            query = text("""
                SELECT mt.close_price
                FROM market_ticks mt
                WHERE mt.symbol = :symbol
                AND mt.date >= CURRENT_DATE - INTERVAL '30 days'
                ORDER BY mt.tick_time DESC
                LIMIT 30
            """)
            
            prices = pd.read_sql(query, db.connection(), params={'symbol': symbol})['close_price'].values
            
            if len(prices) < 2:
                return {'risk_score': 50, 'risk_level': 'medium'}
            
            volatility = np.std(prices) / np.mean(prices)
            price_range = (np.max(prices) - np.min(prices)) / np.mean(prices)
            
            # Combined risk score (0-100)
            risk_score = (volatility * 100 + price_range * 50) / 2
            risk_score = min(100, max(0, risk_score))
            
            if risk_score > 70:
                risk_level = 'high'
            elif risk_score > 40:
                risk_level = 'medium'
            else:
                risk_level = 'low'
            
            return {
                'risk_score': float(risk_score),
                'risk_level': risk_level,
                'volatility': float(volatility),
                'price_range': float(price_range)
            }
        except Exception as e:
            logger.error(f"Risk calculation error for {symbol}: {e}")
            return {'risk_score': 50, 'risk_level': 'medium'}
        finally:
            db.close()
    
    def generate_recommendation(self, symbol):
        """Generate AI-powered investment recommendation"""
        try:
            sentiment = self.analyze_market_sentiment(symbol)
            prediction = self.predict_price_direction(symbol)
            risk = self.calculate_risk_score(symbol)
            
            # Weighted score calculation
            sentiment_weight = 0.3
            prediction_weight = 0.4
            risk_weight = 0.3
            
            sentiment_score = {
                'positive': 70,
                'neutral': 50,
                'negative': 30
            }.get(sentiment['sentiment'], 50)
            
            prediction_score = 70 if prediction['direction'] == 'up' else 30
            risk_score = 100 - risk['risk_score']
            
            # Calculate composite score
            composite_score = (
                sentiment_score * sentiment_weight +
                prediction_score * prediction_weight +
                risk_score * risk_weight
            )
            
            # Generate recommendation
            if composite_score > 65:
                recommendation = 'strong_buy'
                action = 'Consider increasing position'
            elif composite_score > 55:
                recommendation = 'buy'
                action = 'Good entry point for accumulation'
            elif composite_score > 45:
                recommendation = 'hold'
                action = 'Maintain current position'
            elif composite_score > 35:
                recommendation = 'sell'
                action = 'Consider reducing exposure'
            else:
                recommendation = 'strong_sell'
                action = 'Exit position if held'
            
            return {
                'symbol': symbol,
                'recommendation': recommendation,
                'action': action,
                'composite_score': float(composite_score),
                'confidence': float(max(
                    sentiment['confidence'] if sentiment['confidence'] > 0 else 0.3,
                    prediction['confidence']
                )),
                'sentiment': sentiment,
                'prediction': prediction,
                'risk': risk,
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Recommendation error for {symbol}: {e}")
            return {
                'symbol': symbol,
                'recommendation': 'hold',
                'action': 'Insufficient data for recommendation',
                'composite_score': 50,
                'confidence': 0
            }
    
    def save_recommendations(self, recommendations):
        """Save AI recommendations to database and cache"""
        db = SessionLocal()
        try:
            for rec in recommendations:
                # Cache in Redis (1 hour TTL)
                redis_client.setex(
                    f"ai_recommendation:{rec['symbol']}",
                    3600,
                    json.dumps(rec)
                )
                
                # Save to audit log
                db.execute(text("""
                    INSERT INTO audit_log (action, resource_type, resource_id, new_value)
                    VALUES (:action, :resource_type, :resource_id, :new_value)
                """), {
                    'action': 'ai_recommendation',
                    'resource_type': 'security',
                    'resource_id': rec['symbol'],
                    'new_value': json.dumps(rec)
                })
            
            db.commit()
            logger.info(f"Saved {len(recommendations)} recommendations")
        except Exception as e:
            logger.error(f"Save error: {e}")
            db.rollback()
        finally:
            db.close()
    
    def run_analysis(self):
        """Run full AI analysis for all symbols"""
        logger.info("Starting AI decision engine analysis...")
        
        recommendations = []
        for symbol in self.symbols:
            try:
                rec = self.generate_recommendation(symbol)
                recommendations.append(rec)
                logger.info(f"Generated recommendation for {symbol}: {rec['recommendation']}")
            except Exception as e:
                logger.error(f"Analysis error for {symbol}: {e}")
        
        self.save_recommendations(recommendations)
        logger.info("AI analysis completed")

def main():
    ai_engine = AIDecisionEngine()
    scheduler = BackgroundScheduler()
    
    # Schedule analysis to run every hour
    scheduler.add_job(ai_engine.run_analysis, 'interval', hours=1)
    scheduler.start()
    
    logger.info("AI Decision Engine started. Running every hour")
    
    try:
        # Run initial analysis
        ai_engine.run_analysis()
        
        # Keep scheduler running
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("AI Decision Engine stopped")
        scheduler.shutdown()

if __name__ == "__main__":
    main()
