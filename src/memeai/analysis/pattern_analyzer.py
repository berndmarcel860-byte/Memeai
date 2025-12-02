"""
Pattern recognition for token behavior and market trends
"""

from typing import Dict, Any, List, Optional
from loguru import logger
import numpy as np


class PatternAnalyzer:
    """Analyze patterns in token data"""
    
    KNOWN_PATTERNS = {
        'pump_and_dump': {
            'rapid_price_increase': True,
            'high_volume': True,
            'followed_by_dump': True
        },
        'organic_growth': {
            'steady_growth': True,
            'consistent_volume': True,
            'holder_growth': True
        },
        'whale_accumulation': {
            'large_transactions': True,
            'price_stability': True,
            'decreasing_supply': True
        }
    }
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    def analyze_price_pattern(self, price_history: List[float]) -> Dict[str, Any]:
        """
        Analyze price movement patterns
        
        Args:
            price_history: List of historical prices
            
        Returns:
            Pattern analysis results
        """
        if len(price_history) < 2:
            return {
                'pattern': 'insufficient_data',
                'confidence': 0.0
            }
        
        # Calculate returns
        returns = [
            (price_history[i] - price_history[i-1]) / price_history[i-1]
            for i in range(1, len(price_history))
        ]
        
        # Analyze volatility
        volatility = np.std(returns) if returns else 0.0
        
        # Analyze trend
        trend = self._identify_trend(price_history)
        
        # Detect specific patterns
        pattern = self._detect_pattern(price_history, returns)
        
        return {
            'pattern': pattern,
            'trend': trend,
            'volatility': float(volatility),
            'confidence': 0.7,  # Mock confidence
            'returns': returns[-5:] if len(returns) >= 5 else returns
        }
    
    def _identify_trend(self, prices: List[float]) -> str:
        """Identify price trend"""
        if len(prices) < 2:
            return 'unknown'
        
        # Simple moving average comparison
        if len(prices) >= 10:
            recent_avg = np.mean(prices[-5:])
            older_avg = np.mean(prices[:5])
        else:
            recent_avg = prices[-1]
            older_avg = prices[0]
        
        if recent_avg > older_avg * 1.1:
            return 'uptrend'
        elif recent_avg < older_avg * 0.9:
            return 'downtrend'
        else:
            return 'sideways'
    
    def _detect_pattern(self, prices: List[float], returns: List[float]) -> str:
        """Detect specific price patterns"""
        if not returns:
            return 'unknown'
        
        # Check for pump and dump
        if len(returns) >= 5:
            recent_returns = returns[-5:]
            max_return = max(recent_returns)
            min_return = min(recent_returns)
            
            # Rapid increase followed by decrease
            if max_return > 0.5 and min_return < -0.3:
                return 'pump_and_dump'
        
        # Check for organic growth
        positive_count = sum(1 for r in returns[-10:] if r > 0)
        if positive_count >= 7:
            return 'organic_growth'
        
        return 'consolidation'
    
    def analyze_volume_pattern(self, volume_history: List[float]) -> Dict[str, Any]:
        """
        Analyze trading volume patterns
        
        Args:
            volume_history: List of historical volumes
            
        Returns:
            Volume pattern analysis
        """
        if len(volume_history) < 2:
            return {
                'pattern': 'insufficient_data',
                'trend': 'unknown'
            }
        
        # Calculate volume changes
        changes = [
            (volume_history[i] - volume_history[i-1]) / volume_history[i-1]
            if volume_history[i-1] > 0 else 0
            for i in range(1, len(volume_history))
        ]
        
        avg_change = np.mean(changes) if changes else 0.0
        
        # Detect spikes
        spikes = [c for c in changes if c > 2.0]
        
        if len(spikes) > 0:
            pattern = 'volume_spike'
        elif avg_change > 0.2:
            pattern = 'increasing_volume'
        elif avg_change < -0.2:
            pattern = 'decreasing_volume'
        else:
            pattern = 'stable_volume'
        
        return {
            'pattern': pattern,
            'spike_count': len(spikes),
            'average_change': float(avg_change),
            'current_volume': volume_history[-1] if volume_history else 0
        }
    
    def detect_manipulation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect potential market manipulation
        
        Args:
            data: Market data including price, volume, transactions
            
        Returns:
            Manipulation detection results
        """
        signals = []
        risk_score = 0.0
        
        # Check for wash trading (high volume, low price movement)
        volume = data.get('volume', 0)
        price_change = data.get('price_change', 0)
        
        if volume > 1000000 and abs(price_change) < 0.01:
            signals.append('possible_wash_trading')
            risk_score += 0.3
        
        # Check for coordinated buying
        large_buys = data.get('large_buy_count', 0)
        if large_buys > 10:
            signals.append('coordinated_buying')
            risk_score += 0.2
        
        # Check for pump signals
        rapid_increase = data.get('price_change_1h', 0) > 0.5
        if rapid_increase:
            signals.append('potential_pump')
            risk_score += 0.4
        
        return {
            'manipulation_detected': risk_score > 0.5,
            'risk_score': min(1.0, risk_score),
            'signals': signals,
            'recommendation': 'avoid' if risk_score > 0.7 else 'caution'
        }
    
    def compare_patterns(self, current_data: Dict[str, Any],
                        historical_successes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compare current pattern with historical successful trades
        
        Args:
            current_data: Current token data
            historical_successes: Historical successful pattern data
            
        Returns:
            Similarity analysis
        """
        if not historical_successes:
            return {
                'similarity_score': 0.0,
                'matches': []
            }
        
        # Simplified similarity calculation
        similarity_score = 0.5  # Mock
        
        return {
            'similarity_score': similarity_score,
            'similar_patterns': len(historical_successes),
            'confidence': 0.6
        }
