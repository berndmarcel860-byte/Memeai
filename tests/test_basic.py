"""
Basic tests for Memeai bot
"""

import pytest
import sys
sys.path.insert(0, 'src')

from memeai.config import Config
from memeai.social import SentimentAnalyzer
from memeai.analysis import HypeDetector, OpportunityScorer
from memeai.risk import RiskManager


def test_config_loading():
    """Test configuration loading"""
    config = Config()
    assert config.config_data is not None
    assert 'blockchain' in config.config_data
    assert 'trading' in config.config_data


def test_sentiment_analysis():
    """Test sentiment analyzer"""
    analyzer = SentimentAnalyzer()
    
    # Positive text
    result = analyzer.analyze_text("This is an amazing coin! Moon incoming!")
    assert result['label'] == 'positive'
    assert result['sentiment'] > 0
    
    # Negative text
    result = analyzer.analyze_text("This is a scam, avoid this rug pull!")
    assert result['label'] == 'negative'
    assert result['sentiment'] < 0
    
    # Neutral text
    result = analyzer.analyze_text("The token has launched.")
    assert result['sentiment'] >= -0.2 and result['sentiment'] <= 0.2


def test_hype_detection():
    """Test hype detector"""
    config = Config()
    detector = HypeDetector(config.config_data)
    
    # High hype scenario
    data = {
        'social': {
            'mention_count': 200,
            'sentiment': 0.8,
            'engagement': 5000
        },
        'blockchain': {
            'liquidity_change': 0.5,
            'holder_change': 0.3,
            'volume_ratio': 2.0
        }
    }
    
    result = detector.detect_hype(data)
    assert 'hype_score' in result
    assert 'is_hyped' in result
    assert result['hype_score'] >= 0 and result['hype_score'] <= 1


def test_opportunity_scoring():
    """Test opportunity scorer"""
    config = Config()
    scorer = OpportunityScorer(config.config_data)
    
    token_data = {
        'analysis': {'hype_score': 0.8},
        'social': {'sentiment': 0.7, 'engagement_score': 800},
        'blockchain': {
            'liquidity': 20,
            'holder_count': 200,
            'volume_24h': 100000,
            'top_holder_concentration': 0.3
        },
        'scam_detection': {
            'is_honeypot': False,
            'verified': True,
            'high_risk': False
        }
    }
    
    result = scorer.score_opportunity(token_data)
    assert 'total_score' in result
    assert 'rating' in result
    assert 'recommendation' in result
    assert result['total_score'] >= 0 and result['total_score'] <= 1


def test_risk_management():
    """Test risk manager"""
    config = Config()
    risk_manager = RiskManager(config.config_data)
    
    # Test position sizing
    position_size = risk_manager.calculate_position_size(1.0, 0.02)
    assert position_size > 0
    assert position_size <= 0.1  # Max position size from config
    
    # Test stop-loss calculation
    stop_loss = risk_manager.calculate_stop_loss(1.0)
    assert stop_loss < 1.0
    assert stop_loss == 0.7  # 30% below entry
    
    # Test take-profit calculation
    take_profit = risk_manager.calculate_take_profit(1.0)
    assert take_profit > 1.0
    assert take_profit == 3.0  # 200% above entry


def test_hype_indicator_detection():
    """Test hype indicator detection in sentiment analyzer"""
    analyzer = SentimentAnalyzer()
    
    # Text with hype indicators
    text = "Don't miss this 100x gem! Get in now before it moons!"
    result = analyzer.detect_hype(text)
    
    assert 'hype_score' in result
    assert 'is_hyped' in result
    assert result['is_hyped'] == True
    assert len(result['indicators_detected']) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
