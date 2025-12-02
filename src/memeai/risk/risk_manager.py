"""
Risk management and position sizing
"""

from typing import Dict, Any, Optional
from loguru import logger


class RiskManager:
    """Manage trading risks and position sizing"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get('risk_management', {})
        self.max_portfolio_risk = self.config.get('max_portfolio_risk', 0.2)
        self.max_position_size = config.get('trading', {}).get('max_position_size', 0.1)
        self.stop_loss_percent = self.config.get('stop_loss_percentage', 0.3)
    
    def calculate_position_size(self, account_balance: float, 
                               risk_per_trade: float = 0.02) -> float:
        """
        Calculate appropriate position size
        
        Args:
            account_balance: Total account balance
            risk_per_trade: Risk percentage per trade
            
        Returns:
            Position size in base currency
        """
        # Calculate max position based on risk
        max_risk_amount = account_balance * risk_per_trade
        
        # Calculate position size considering stop-loss
        position_size = max_risk_amount / self.stop_loss_percent
        
        # Cap at max position size
        max_size = account_balance * self.max_position_size
        position_size = min(position_size, max_size)
        
        logger.info(f"Calculated position size: {position_size}")
        return position_size
    
    def check_risk_limits(self, current_positions: list, 
                         new_trade_size: float) -> Dict[str, Any]:
        """
        Check if new trade exceeds risk limits
        
        Args:
            current_positions: List of current positions
            new_trade_size: Size of proposed new trade
            
        Returns:
            Risk check results
        """
        # Calculate current total exposure
        total_exposure = sum(
            pos.get('invested', 0) 
            for pos in current_positions
        )
        
        # Add new trade
        proposed_exposure = total_exposure + new_trade_size
        
        # Check against limits
        max_concurrent = self.config.get('max_concurrent_positions', 5)
        
        checks = {
            'within_limits': True,
            'current_positions': len(current_positions),
            'max_positions': max_concurrent,
            'total_exposure': proposed_exposure,
            'warnings': []
        }
        
        # Check position count
        if len(current_positions) >= max_concurrent:
            checks['within_limits'] = False
            checks['warnings'].append('max_positions_reached')
        
        # Check exposure
        # Would need account balance to calculate properly
        
        return checks
    
    def calculate_stop_loss(self, entry_price: float, 
                           custom_percent: Optional[float] = None) -> float:
        """
        Calculate stop-loss price
        
        Args:
            entry_price: Entry price
            custom_percent: Custom stop-loss percentage (optional)
            
        Returns:
            Stop-loss price
        """
        percent = custom_percent or self.stop_loss_percent
        stop_loss = entry_price * (1 - percent)
        
        logger.info(f"Stop-loss: {stop_loss} ({percent*100}% below entry)")
        return stop_loss
    
    def calculate_take_profit(self, entry_price: float,
                             custom_percent: Optional[float] = None) -> float:
        """
        Calculate take-profit price
        
        Args:
            entry_price: Entry price
            custom_percent: Custom take-profit percentage (optional)
            
        Returns:
            Take-profit price
        """
        percent = custom_percent or self.config.get('take_profit_percentage', 2.0)
        take_profit = entry_price * (1 + percent)
        
        logger.info(f"Take-profit: {take_profit} ({percent*100}% above entry)")
        return take_profit
    
    def assess_trade_risk(self, token_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess risk level of a potential trade
        
        Args:
            token_data: Token information
            
        Returns:
            Risk assessment
        """
        risk_factors = []
        risk_score = 0.0
        
        # Check liquidity
        liquidity = token_data.get('blockchain', {}).get('liquidity', 0)
        if liquidity < 10:
            risk_factors.append('low_liquidity')
            risk_score += 0.3
        
        # Check contract safety
        scam_check = token_data.get('scam_detection', {})
        if scam_check.get('is_honeypot'):
            risk_factors.append('honeypot_detected')
            risk_score += 0.5
        
        # Check holder concentration
        concentration = token_data.get('blockchain', {}).get('top_holder_concentration', 0)
        if concentration > 0.5:
            risk_factors.append('high_holder_concentration')
            risk_score += 0.2
        
        # Check contract age
        contract_age = token_data.get('blockchain', {}).get('contract_age', 0)
        if contract_age < 3600:  # Less than 1 hour
            risk_factors.append('new_contract')
            risk_score += 0.15
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = 'very_high'
            recommendation = 'avoid'
        elif risk_score >= 0.5:
            risk_level = 'high'
            recommendation = 'caution'
        elif risk_score >= 0.3:
            risk_level = 'medium'
            recommendation = 'proceed_with_care'
        else:
            risk_level = 'low'
            recommendation = 'acceptable'
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'risk_factors': risk_factors,
            'recommendation': recommendation
        }
    
    def should_take_profit(self, position: Dict[str, Any],
                          target_multiplier: float = 2.0) -> bool:
        """
        Determine if profit should be taken
        
        Args:
            position: Position data
            target_multiplier: Target profit multiplier
            
        Returns:
            True if should take profit
        """
        pnl_percent = position.get('pnl_percent', 0)
        target_percent = (target_multiplier - 1) * 100
        
        return pnl_percent >= target_percent
    
    def should_cut_loss(self, position: Dict[str, Any]) -> bool:
        """
        Determine if loss should be cut
        
        Args:
            position: Position data
            
        Returns:
            True if should cut loss
        """
        pnl_percent = position.get('pnl_percent', 0)
        stop_loss_percent = self.stop_loss_percent * 100
        
        return pnl_percent <= -stop_loss_percent
