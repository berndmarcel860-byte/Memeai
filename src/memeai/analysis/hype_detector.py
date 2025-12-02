"""
ML-based hype detection for early signal identification
"""

from typing import Dict, Any, List
from loguru import logger
import numpy as np


class HypeDetector:
    """Detect early hype signals using ML algorithms"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get('ml_models', {})
        self.threshold = self.config.get('hype_detection_threshold', 0.7)
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load trained hype detection model"""
        # In production, load a trained ML model
        # For now, use rule-based approach
        logger.info("Hype detector initialized (rule-based)")
    
    def detect_hype(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect hype signals from multiple data sources
        
        Args:
            data: Combined data from social, blockchain, etc.
            
        Returns:
            Hype detection results
        """
        # Extract features
        features = self._extract_features(data)
        
        # Calculate hype score
        hype_score = self._calculate_hype_score(features)
        
        # Determine if above threshold
        is_hyped = hype_score >= self.threshold
        
        return {
            'hype_score': hype_score,
            'is_hyped': is_hyped,
            'confidence': self._calculate_confidence(features),
            'features': features,
            'signals': self._identify_signals(features)
        }
    
    def _extract_features(self, data: Dict[str, Any]) -> Dict[str, float]:
        """Extract features from raw data"""
        features = {}
        
        # Social media features
        social = data.get('social', {})
        features['mention_velocity'] = social.get('mention_count', 0) / 100.0
        features['sentiment_score'] = social.get('sentiment', 0.5)
        features['engagement_rate'] = social.get('engagement', 0.0) / 1000.0
        
        # Blockchain features
        blockchain = data.get('blockchain', {})
        features['liquidity_growth'] = blockchain.get('liquidity_change', 0.0)
        features['holder_growth'] = blockchain.get('holder_change', 0.0)
        features['volume_spike'] = blockchain.get('volume_ratio', 1.0)
        
        # Normalize features to 0-1 range
        for key in features:
            features[key] = max(0.0, min(1.0, features[key]))
        
        return features
    
    def _calculate_hype_score(self, features: Dict[str, float]) -> float:
        """Calculate overall hype score from features"""
        # Weighted average of features
        weights = {
            'mention_velocity': 0.25,
            'sentiment_score': 0.20,
            'engagement_rate': 0.15,
            'liquidity_growth': 0.15,
            'holder_growth': 0.15,
            'volume_spike': 0.10
        }
        
        score = sum(
            features.get(feature, 0.0) * weight
            for feature, weight in weights.items()
        )
        
        return min(1.0, score)
    
    def _calculate_confidence(self, features: Dict[str, float]) -> float:
        """Calculate confidence in the hype detection"""
        # Confidence based on feature availability and consistency
        available_features = len([v for v in features.values() if v > 0])
        total_features = len(features)
        
        if total_features == 0:
            return 0.0
        
        return available_features / total_features
    
    def _identify_signals(self, features: Dict[str, float]) -> List[str]:
        """Identify which signals contributed to hype detection"""
        signals = []
        
        # Check each feature
        if features.get('mention_velocity', 0) > 0.6:
            signals.append('high_mention_velocity')
        
        if features.get('sentiment_score', 0) > 0.7:
            signals.append('positive_sentiment')
        
        if features.get('engagement_rate', 0) > 0.5:
            signals.append('high_engagement')
        
        if features.get('liquidity_growth', 0) > 0.5:
            signals.append('liquidity_increase')
        
        if features.get('volume_spike', 0) > 0.7:
            signals.append('volume_spike')
        
        return signals
    
    def track_hype_trend(self, historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Track hype trend over time
        
        Args:
            historical_data: Time series of hype data
            
        Returns:
            Trend analysis
        """
        if not historical_data:
            return {
                'trend': 'unknown',
                'velocity': 0.0,
                'peak_time': None
            }
        
        # Calculate hype scores for historical data
        scores = [
            self.detect_hype(data)['hype_score']
            for data in historical_data
        ]
        
        # Analyze trend
        if len(scores) < 2:
            trend = 'insufficient_data'
            velocity = 0.0
        else:
            # Simple trend detection
            recent_avg = np.mean(scores[-3:]) if len(scores) >= 3 else scores[-1]
            older_avg = np.mean(scores[:3]) if len(scores) >= 3 else scores[0]
            
            velocity = recent_avg - older_avg
            
            if velocity > 0.1:
                trend = 'rising'
            elif velocity < -0.1:
                trend = 'falling'
            else:
                trend = 'stable'
        
        return {
            'trend': trend,
            'velocity': float(velocity),
            'current_score': scores[-1] if scores else 0.0,
            'max_score': max(scores) if scores else 0.0
        }
