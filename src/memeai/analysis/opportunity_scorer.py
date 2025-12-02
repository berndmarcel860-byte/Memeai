"""
Opportunity scoring and ranking system
"""

from typing import Dict, Any, List
from loguru import logger


class OpportunityScorer:
    """Score and rank trading opportunities"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.weights = self._get_scoring_weights()
    
    def _get_scoring_weights(self) -> Dict[str, float]:
        """Get scoring weights for different factors"""
        return {
            'hype_score': 0.25,
            'sentiment': 0.20,
            'liquidity': 0.15,
            'holder_distribution': 0.10,
            'contract_safety': 0.15,
            'volume': 0.10,
            'social_engagement': 0.05
        }
    
    def score_opportunity(self, token_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate comprehensive opportunity score
        
        Args:
            token_data: All available data about the token
            
        Returns:
            Scoring results with breakdown
        """
        scores = {}
        
        # Score each factor
        scores['hype_score'] = self._score_hype(token_data)
        scores['sentiment'] = self._score_sentiment(token_data)
        scores['liquidity'] = self._score_liquidity(token_data)
        scores['holder_distribution'] = self._score_holders(token_data)
        scores['contract_safety'] = self._score_contract(token_data)
        scores['volume'] = self._score_volume(token_data)
        scores['social_engagement'] = self._score_social(token_data)
        
        # Calculate weighted total
        total_score = sum(
            scores[factor] * weight
            for factor, weight in self.weights.items()
        )
        
        # Determine rating
        rating = self._get_rating(total_score)
        
        return {
            'total_score': total_score,
            'rating': rating,
            'factor_scores': scores,
            'recommendation': self._get_recommendation(total_score, scores)
        }
    
    def _score_hype(self, data: Dict[str, Any]) -> float:
        """Score hype level (0-1)"""
        hype = data.get('analysis', {}).get('hype_score', 0.5)
        return min(1.0, max(0.0, hype))
    
    def _score_sentiment(self, data: Dict[str, Any]) -> float:
        """Score sentiment (0-1)"""
        sentiment = data.get('social', {}).get('sentiment', 0.5)
        # Convert from -1,1 to 0,1
        return (sentiment + 1) / 2
    
    def _score_liquidity(self, data: Dict[str, Any]) -> float:
        """Score liquidity (0-1)"""
        liquidity = data.get('blockchain', {}).get('liquidity', 0)
        min_liquidity = self.config.get('trading', {}).get('min_liquidity', 10)
        
        if liquidity >= min_liquidity * 2:
            return 1.0
        elif liquidity >= min_liquidity:
            return 0.7
        elif liquidity >= min_liquidity * 0.5:
            return 0.4
        else:
            return 0.1
    
    def _score_holders(self, data: Dict[str, Any]) -> float:
        """Score holder distribution (0-1)"""
        holder_count = data.get('blockchain', {}).get('holder_count', 0)
        concentration = data.get('blockchain', {}).get('top_holder_concentration', 1.0)
        
        # More holders is better
        holder_score = min(1.0, holder_count / 1000)
        
        # Lower concentration is better
        concentration_score = 1.0 - concentration
        
        return (holder_score + concentration_score) / 2
    
    def _score_contract(self, data: Dict[str, Any]) -> float:
        """Score contract safety (0-1)"""
        safety_checks = data.get('scam_detection', {})
        
        score = 1.0
        
        # Deduct points for red flags
        if safety_checks.get('is_honeypot'):
            score -= 0.5
        
        if not safety_checks.get('verified'):
            score -= 0.2
        
        if safety_checks.get('high_risk'):
            score -= 0.3
        
        return max(0.0, score)
    
    def _score_volume(self, data: Dict[str, Any]) -> float:
        """Score trading volume (0-1)"""
        volume = data.get('blockchain', {}).get('volume_24h', 0)
        
        if volume >= 100000:
            return 1.0
        elif volume >= 50000:
            return 0.8
        elif volume >= 10000:
            return 0.5
        elif volume >= 1000:
            return 0.3
        else:
            return 0.1
    
    def _score_social(self, data: Dict[str, Any]) -> float:
        """Score social engagement (0-1)"""
        engagement = data.get('social', {}).get('engagement_score', 0)
        return min(1.0, engagement / 1000)
    
    def _get_rating(self, score: float) -> str:
        """Convert score to rating"""
        if score >= 0.8:
            return 'excellent'
        elif score >= 0.6:
            return 'good'
        elif score >= 0.4:
            return 'fair'
        elif score >= 0.2:
            return 'poor'
        else:
            return 'very_poor'
    
    def _get_recommendation(self, score: float, factors: Dict[str, float]) -> str:
        """Get trading recommendation"""
        # Check for critical issues
        if factors.get('contract_safety', 1.0) < 0.3:
            return 'avoid_high_risk'
        
        if factors.get('liquidity', 0) < 0.3:
            return 'avoid_low_liquidity'
        
        # Score-based recommendations
        if score >= 0.7:
            return 'strong_buy'
        elif score >= 0.5:
            return 'buy'
        elif score >= 0.3:
            return 'hold_monitor'
        else:
            return 'avoid'
    
    def rank_opportunities(self, opportunities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rank multiple opportunities
        
        Args:
            opportunities: List of token opportunities
            
        Returns:
            Ranked list with scores
        """
        scored = []
        
        for opp in opportunities:
            score_result = self.score_opportunity(opp)
            scored.append({
                'token': opp,
                'score': score_result['total_score'],
                'rating': score_result['rating'],
                'recommendation': score_result['recommendation']
            })
        
        # Sort by score descending
        scored.sort(key=lambda x: x['score'], reverse=True)
        
        return scored
