"""
Portfolio management and diversification
"""

from typing import Dict, Any, List
from loguru import logger


class PortfolioManager:
    """Manage portfolio allocation and diversification"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.max_positions = config.get('risk_management', {}).get('max_concurrent_positions', 5)
    
    def calculate_allocation(self, opportunities: List[Dict[str, Any]],
                           total_capital: float) -> List[Dict[str, Any]]:
        """
        Calculate optimal allocation across opportunities
        
        Args:
            opportunities: List of scored opportunities
            total_capital: Total available capital
            
        Returns:
            Allocation recommendations
        """
        if not opportunities:
            return []
        
        # Sort by score
        sorted_opps = sorted(
            opportunities,
            key=lambda x: x.get('score', {}).get('total_score', 0),
            reverse=True
        )
        
        # Take top opportunities up to max positions
        selected = sorted_opps[:self.max_positions]
        
        # Calculate allocation weights based on scores
        total_score = sum(opp.get('score', {}).get('total_score', 0) for opp in selected)
        
        allocations = []
        for opp in selected:
            score = opp.get('score', {}).get('total_score', 0)
            weight = score / total_score if total_score > 0 else 0
            allocation = total_capital * weight
            
            allocations.append({
                'token': opp.get('token', {}),
                'score': score,
                'weight': weight,
                'allocation': allocation
            })
        
        return allocations
    
    def check_diversification(self, positions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check portfolio diversification
        
        Args:
            positions: Current positions
            
        Returns:
            Diversification metrics
        """
        if not positions:
            return {
                'diversification_score': 0.0,
                'concentration_risk': 0.0,
                'recommendations': ['Add positions to diversify']
            }
        
        # Calculate position sizes
        total_value = sum(p.get('invested', 0) for p in positions)
        
        # Check if any position is too large
        max_position = max(p.get('invested', 0) for p in positions)
        concentration = max_position / total_value if total_value > 0 else 0
        
        # Calculate diversification score (higher is better)
        num_positions = len(positions)
        ideal_positions = self.max_positions
        
        diversification_score = min(1.0, num_positions / ideal_positions)
        
        # Penalize high concentration
        if concentration > 0.5:
            diversification_score *= 0.5
        
        recommendations = []
        if concentration > 0.5:
            recommendations.append('Reduce concentration in largest position')
        if num_positions < 3:
            recommendations.append('Add more positions for better diversification')
        
        return {
            'diversification_score': diversification_score,
            'concentration_risk': concentration,
            'num_positions': num_positions,
            'max_position_percent': concentration * 100,
            'recommendations': recommendations
        }
    
    def rebalance_portfolio(self, positions: List[Dict[str, Any]],
                           target_allocation: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Generate rebalancing recommendations
        
        Args:
            positions: Current positions
            target_allocation: Target allocation weights
            
        Returns:
            Rebalancing actions
        """
        actions = []
        
        # Calculate current allocation
        total_value = sum(p.get('current_price', 0) * p.get('amount', 0) for p in positions)
        
        for position in positions:
            token = position.get('token')
            current_value = position.get('current_price', 0) * position.get('amount', 0)
            current_weight = current_value / total_value if total_value > 0 else 0
            
            target_weight = target_allocation.get(token, 0)
            difference = target_weight - current_weight
            
            if abs(difference) > 0.05:  # 5% threshold
                action_type = 'buy' if difference > 0 else 'sell'
                amount = abs(difference) * total_value
                
                actions.append({
                    'token': token,
                    'action': action_type,
                    'amount': amount,
                    'reason': f'Rebalance to target weight {target_weight*100:.1f}%'
                })
        
        return actions
    
    def calculate_portfolio_metrics(self, positions: List[Dict[str, Any]],
                                   historical_returns: List[float] = None) -> Dict[str, Any]:
        """
        Calculate portfolio performance metrics
        
        Args:
            positions: Current positions
            historical_returns: Historical return data
            
        Returns:
            Portfolio metrics
        """
        if not positions:
            return {
                'total_value': 0.0,
                'total_pnl': 0.0,
                'total_pnl_percent': 0.0,
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0
            }
        
        # Calculate current metrics
        total_invested = sum(p.get('invested', 0) for p in positions)
        total_current = sum(
            p.get('current_price', 0) * p.get('amount', 0)
            for p in positions
        )
        total_pnl = total_current - total_invested
        total_pnl_percent = (total_pnl / total_invested * 100) if total_invested > 0 else 0
        
        # Calculate risk metrics if historical data available
        sharpe_ratio = 0.0
        max_drawdown = 0.0
        
        if historical_returns and len(historical_returns) > 0:
            try:
                import numpy as np
                returns_array = np.array(historical_returns)
                avg_return = np.mean(returns_array)
                std_return = np.std(returns_array)
                
                # Sharpe ratio (simplified, assuming risk-free rate = 0)
                if std_return > 0:
                    sharpe_ratio = avg_return / std_return
                
                # Max drawdown
                cumulative = np.cumprod(1 + returns_array)
                running_max = np.maximum.accumulate(cumulative)
                drawdown = (cumulative - running_max) / running_max
                max_drawdown = np.min(drawdown)
            except ImportError:
                logger.warning("NumPy not available for advanced metrics")
        
        return {
            'total_value': total_current,
            'total_invested': total_invested,
            'total_pnl': total_pnl,
            'total_pnl_percent': total_pnl_percent,
            'sharpe_ratio': float(sharpe_ratio),
            'max_drawdown': float(max_drawdown),
            'num_positions': len(positions)
        }
