"""
Order management and position tracking
"""

from typing import Dict, Any, List, Optional
from loguru import logger
from datetime import datetime
import json


class OrderManager:
    """Manage trading orders and positions"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.active_positions = {}
        self.order_history = []
        self.max_positions = config.get('risk_management', {}).get('max_concurrent_positions', 5)
    
    def create_order(self, order_type: str, token: str, amount: float,
                     price: Optional[float] = None) -> Dict[str, Any]:
        """
        Create a new order
        
        Args:
            order_type: 'buy' or 'sell'
            token: Token address
            amount: Amount to trade
            price: Target price (None for market order)
            
        Returns:
            Order details
        """
        if order_type == 'buy' and len(self.active_positions) >= self.max_positions:
            logger.warning(f"Maximum positions ({self.max_positions}) reached")
            return {'success': False, 'error': 'max_positions_reached'}
        
        order = {
            'id': f"order_{len(self.order_history)}",
            'type': order_type,
            'token': token,
            'amount': amount,
            'price': price,
            'status': 'pending',
            'created_at': datetime.now().isoformat(),
            'filled_at': None
        }
        
        self.order_history.append(order)
        logger.info(f"Created {order_type} order: {order['id']}")
        
        return {'success': True, 'order': order}
    
    def open_position(self, token: str, entry_price: float, amount: float,
                     network: str = 'ethereum') -> Dict[str, Any]:
        """
        Open a new position
        
        Args:
            token: Token address
            entry_price: Entry price
            amount: Position size
            network: Network name
            
        Returns:
            Position details
        """
        if len(self.active_positions) >= self.max_positions:
            return {'success': False, 'error': 'max_positions_reached'}
        
        position = {
            'token': token,
            'network': network,
            'entry_price': entry_price,
            'current_price': entry_price,
            'amount': amount,
            'invested': entry_price * amount,
            'opened_at': datetime.now().isoformat(),
            'pnl': 0.0,
            'pnl_percent': 0.0,
            'stop_loss': self._calculate_stop_loss(entry_price),
            'take_profit': self._calculate_take_profit(entry_price)
        }
        
        self.active_positions[token] = position
        logger.info(f"Opened position in {token} at {entry_price}")
        
        return {'success': True, 'position': position}
    
    def close_position(self, token: str, exit_price: float) -> Dict[str, Any]:
        """
        Close an existing position
        
        Args:
            token: Token address
            exit_price: Exit price
            
        Returns:
            Closed position details
        """
        if token not in self.active_positions:
            return {'success': False, 'error': 'position_not_found'}
        
        position = self.active_positions[token]
        
        # Calculate final PnL
        invested = position['invested']
        current_value = exit_price * position['amount']
        pnl = current_value - invested
        pnl_percent = (pnl / invested) * 100 if invested > 0 else 0
        
        closed_position = {
            **position,
            'exit_price': exit_price,
            'closed_at': datetime.now().isoformat(),
            'final_pnl': pnl,
            'final_pnl_percent': pnl_percent
        }
        
        # Remove from active positions
        del self.active_positions[token]
        
        logger.info(f"Closed position in {token}: PnL = {pnl_percent:.2f}%")
        
        return {'success': True, 'position': closed_position}
    
    def update_position(self, token: str, current_price: float) -> Dict[str, Any]:
        """
        Update position with current price
        
        Args:
            token: Token address
            current_price: Current market price
            
        Returns:
            Updated position
        """
        if token not in self.active_positions:
            return {'success': False, 'error': 'position_not_found'}
        
        position = self.active_positions[token]
        position['current_price'] = current_price
        
        # Update PnL
        invested = position['invested']
        current_value = current_price * position['amount']
        position['pnl'] = current_value - invested
        position['pnl_percent'] = (position['pnl'] / invested) * 100 if invested > 0 else 0
        
        return {'success': True, 'position': position}
    
    def check_exit_conditions(self, token: str) -> Dict[str, Any]:
        """
        Check if position should be exited (stop-loss or take-profit)
        
        Args:
            token: Token address
            
        Returns:
            Exit recommendation
        """
        if token not in self.active_positions:
            return {'should_exit': False, 'reason': None}
        
        position = self.active_positions[token]
        current_price = position['current_price']
        
        # Check stop-loss
        if current_price <= position['stop_loss']:
            return {
                'should_exit': True,
                'reason': 'stop_loss',
                'price': current_price,
                'pnl_percent': position['pnl_percent']
            }
        
        # Check take-profit
        if current_price >= position['take_profit']:
            return {
                'should_exit': True,
                'reason': 'take_profit',
                'price': current_price,
                'pnl_percent': position['pnl_percent']
            }
        
        return {'should_exit': False, 'reason': None}
    
    def _calculate_stop_loss(self, entry_price: float) -> float:
        """Calculate stop-loss price"""
        stop_loss_percent = self.config.get('risk_management', {}).get('stop_loss_percentage', 0.3)
        return entry_price * (1 - stop_loss_percent)
    
    def _calculate_take_profit(self, entry_price: float) -> float:
        """Calculate take-profit price"""
        take_profit_percent = self.config.get('risk_management', {}).get('take_profit_percentage', 2.0)
        return entry_price * (1 + take_profit_percent)
    
    def get_active_positions(self) -> List[Dict[str, Any]]:
        """Get all active positions"""
        return list(self.active_positions.values())
    
    def get_portfolio_value(self) -> Dict[str, Any]:
        """Calculate total portfolio value and metrics"""
        total_invested = sum(p['invested'] for p in self.active_positions.values())
        total_current = sum(
            p['current_price'] * p['amount']
            for p in self.active_positions.values()
        )
        total_pnl = total_current - total_invested
        total_pnl_percent = (total_pnl / total_invested * 100) if total_invested > 0 else 0
        
        return {
            'total_invested': total_invested,
            'total_current_value': total_current,
            'total_pnl': total_pnl,
            'total_pnl_percent': total_pnl_percent,
            'active_positions': len(self.active_positions)
        }
    
    def save_state(self, filepath: str = 'data/positions.json'):
        """Save current state to file"""
        import os
        
        state = {
            'active_positions': self.active_positions,
            'order_history': self.order_history
        }
        
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w') as f:
                json.dump(state, f, indent=2)
            logger.info(f"State saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving state: {e}")
    
    def load_state(self, filepath: str = 'data/positions.json'):
        """Load state from file"""
        try:
            with open(filepath, 'r') as f:
                state = json.load(f)
            
            self.active_positions = state.get('active_positions', {})
            self.order_history = state.get('order_history', [])
            logger.info(f"State loaded from {filepath}")
        except FileNotFoundError:
            logger.info("No saved state found")
        except Exception as e:
            logger.error(f"Error loading state: {e}")
