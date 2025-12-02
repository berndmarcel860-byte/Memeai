"""
Sentiment analysis for social media content
"""

from typing import Dict, Any, List
from loguru import logger
import re


class SentimentAnalyzer:
    """Analyze sentiment of text content"""
    
    # Simple keyword-based sentiment (would use ML model in production)
    POSITIVE_WORDS = {
        'moon', 'bullish', 'gem', 'amazing', 'great', 'best', 'buy',
        'pump', 'gains', 'profit', 'win', 'success', 'awesome'
    }
    
    NEGATIVE_WORDS = {
        'scam', 'rug', 'dump', 'bearish', 'crash', 'loss', 'avoid',
        'fake', 'honeypot', 'dead', 'fail', 'warning', 'risk'
    }
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load sentiment analysis model"""
        # In production, load a trained model
        # For now, use keyword-based approach
        logger.info("Sentiment analyzer initialized (keyword-based)")
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text
        
        Args:
            text: Text to analyze
            
        Returns:
            Sentiment analysis results
        """
        if not text:
            return {
                'sentiment': 0.0,
                'confidence': 0.0,
                'label': 'neutral'
            }
        
        # Convert to lowercase and tokenize
        words = set(re.findall(r'\w+', text.lower()))
        
        # Count positive and negative words
        positive_count = len(words & self.POSITIVE_WORDS)
        negative_count = len(words & self.NEGATIVE_WORDS)
        
        # Calculate sentiment score (-1 to 1)
        total = positive_count + negative_count
        if total == 0:
            sentiment = 0.0
        else:
            sentiment = (positive_count - negative_count) / total
        
        # Determine label
        if sentiment > 0.2:
            label = 'positive'
        elif sentiment < -0.2:
            label = 'negative'
        else:
            label = 'neutral'
        
        # Calculate confidence based on word count
        confidence = min(1.0, total / 5.0)
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'label': label,
            'positive_words': positive_count,
            'negative_words': negative_count
        }
    
    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze sentiment for multiple texts
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            List of sentiment results
        """
        return [self.analyze_text(text) for text in texts]
    
    def aggregate_sentiment(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate sentiment results
        
        Args:
            results: List of sentiment analysis results
            
        Returns:
            Aggregated sentiment metrics
        """
        if not results:
            return {
                'average_sentiment': 0.0,
                'positive_ratio': 0.0,
                'negative_ratio': 0.0,
                'neutral_ratio': 0.0
            }
        
        sentiments = [r['sentiment'] for r in results]
        labels = [r['label'] for r in results]
        
        avg_sentiment = sum(sentiments) / len(sentiments)
        
        label_counts = {
            'positive': labels.count('positive'),
            'negative': labels.count('negative'),
            'neutral': labels.count('neutral')
        }
        
        total = len(labels)
        
        return {
            'average_sentiment': avg_sentiment,
            'positive_ratio': label_counts['positive'] / total,
            'negative_ratio': label_counts['negative'] / total,
            'neutral_ratio': label_counts['neutral'] / total,
            'total_analyzed': total
        }
    
    def detect_hype(self, text: str) -> Dict[str, Any]:
        """
        Detect hype indicators in text
        
        Args:
            text: Text to analyze
            
        Returns:
            Hype detection results
        """
        hype_indicators = {
            'urgency': ['now', 'asap', 'quick', 'fast', 'hurry'],
            'exaggeration': ['100x', '1000x', 'massive', 'huge', 'insane'],
            'fomo': ['miss', 'last chance', 'limited', 'early', 'before'],
            'promises': ['guarantee', 'sure', 'definitely', 'certain']
        }
        
        text_lower = text.lower()
        detected = {}
        
        for category, keywords in hype_indicators.items():
            matches = [kw for kw in keywords if kw in text_lower]
            if matches:
                detected[category] = matches
        
        # Calculate hype score
        hype_score = len(detected) / len(hype_indicators)
        
        return {
            'hype_score': hype_score,
            'indicators_detected': detected,
            'is_hyped': hype_score > 0.5
        }
