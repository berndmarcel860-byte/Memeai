"""
Telegram notification system for opportunity alerts
"""

from typing import Dict, Any
from loguru import logger
import requests


class TelegramNotifier:
    """Send Telegram notifications for trading opportunities and actions"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get('notifications', {}).get('telegram', {})
        self.bot_token = self.config.get('bot_token')
        self.chat_id = self.config.get('chat_id')
        self.enabled = self.config.get('enabled', False) and self.bot_token and self.chat_id
        
        if self.enabled:
            logger.info("Telegram notifier initialized")
        else:
            logger.warning("Telegram notifier disabled (missing bot_token or chat_id)")
    
    def send_message(self, message: str, parse_mode: str = 'HTML') -> bool:
        """
        Send a message to Telegram
        
        Args:
            message: Message text
            parse_mode: Parse mode (HTML or Markdown)
            
        Returns:
            Success status
        """
        if not self.enabled:
            logger.debug(f"Telegram disabled, would send: {message[:100]}...")
            return False
        
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': parse_mode
            }
            
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                logger.debug("Telegram message sent successfully")
                return True
            else:
                logger.error(f"Telegram API error: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    def notify_new_opportunity(self, opportunity: Dict[str, Any]) -> bool:
        """
        Send notification about a new opportunity
        
        Args:
            opportunity: Opportunity data
            
        Returns:
            Success status
        """
        token_info = opportunity.get('token_info', {})
        score = opportunity.get('opportunity_score', {})
        risk = opportunity.get('risk_assessment', {})
        scam = opportunity.get('scam_detection', {})
        blockchain = opportunity.get('blockchain', {})
        
        name = token_info.get('name', 'Unknown')
        symbol = token_info.get('symbol', 'N/A')
        address = opportunity.get('token_address', 'N/A')
        network = opportunity.get('network', 'unknown')
        
        # Format message
        message = f"""
🚀 <b>New Opportunity Detected!</b>

<b>Token:</b> {name} ({symbol})
<b>Network:</b> {network.upper()}
<b>Contract:</b> <code>{address}</code>

📊 <b>Score:</b> {score.get('total_score', 0):.2f}/1.0
<b>Rating:</b> {score.get('rating', 'unknown').upper()}
<b>Recommendation:</b> {score.get('recommendation', 'unknown').replace('_', ' ').upper()}

⚠️ <b>Risk Assessment:</b>
<b>Risk Level:</b> {risk.get('risk_level', 'unknown').upper()}
<b>Risk Score:</b> {risk.get('risk_score', 0):.2f}/1.0

🔒 <b>Safety Checks:</b>
<b>Honeypot:</b> {'❌ YES' if scam.get('is_honeypot') else '✅ NO'}
<b>Liquidity Locked:</b> {'✅ YES' if blockchain.get('liquidity_locked') else '❌ NO'}
<b>Ownership Renounced:</b> {'✅ YES' if blockchain.get('ownership_renounced') else '❌ NO'}
<b>Safe to Trade:</b> {'✅ YES' if opportunity.get('safe_to_trade') else '❌ NO'}

💰 <b>On-Chain Metrics:</b>
<b>Liquidity:</b> {blockchain.get('liquidity', 0):.2f} ETH
<b>Holders:</b> {blockchain.get('holder_count', 0)}
<b>Contract Age:</b> {blockchain.get('contract_age_hours', 0):.1f}h
"""
        
        return self.send_message(message)
    
    def notify_trade_execution(self, trade: Dict[str, Any]) -> bool:
        """
        Send notification about trade execution
        
        Args:
            trade: Trade data
            
        Returns:
            Success status
        """
        trade_type = trade.get('type', 'unknown').upper()
        token = trade.get('token', 'N/A')
        amount = trade.get('amount', 0)
        success = trade.get('success', False)
        
        emoji = '✅' if success else '❌'
        status = 'EXECUTED' if success else 'FAILED'
        
        message = f"""
{emoji} <b>Trade {status}</b>

<b>Type:</b> {trade_type}
<b>Token:</b> <code>{token}</code>
<b>Amount:</b> {amount:.4f} ETH
<b>Status:</b> {trade.get('status', 'unknown').upper()}
"""
        
        if trade.get('tx_hash'):
            message += f"\n<b>TX Hash:</b> <code>{trade['tx_hash']}</code>"
        
        return self.send_message(message)
    
    def notify_position_exit(self, position: Dict[str, Any], reason: str) -> bool:
        """
        Send notification about position exit
        
        Args:
            position: Position data
            reason: Exit reason
            
        Returns:
            Success status
        """
        token = position.get('token', 'N/A')
        pnl = position.get('final_pnl_percent', position.get('pnl_percent', 0))
        
        emoji = '🟢' if pnl > 0 else '🔴'
        
        message = f"""
{emoji} <b>Position Closed</b>

<b>Token:</b> <code>{token}</code>
<b>Reason:</b> {reason.replace('_', ' ').upper()}

<b>Entry:</b> {position.get('entry_price', 0):.8f} ETH
<b>Exit:</b> {position.get('exit_price', position.get('current_price', 0)):.8f} ETH
<b>P&L:</b> {pnl:.2f}%
<b>Amount:</b> {position.get('amount', 0):.4f} tokens
"""
        
        return self.send_message(message)
    
    def notify_risk_alert(self, alert: Dict[str, Any]) -> bool:
        """
        Send risk alert notification
        
        Args:
            alert: Alert data
            
        Returns:
            Success status
        """
        message = f"""
⚠️ <b>Risk Alert</b>

<b>Type:</b> {alert.get('type', 'unknown').upper()}
<b>Severity:</b> {alert.get('severity', 'unknown').upper()}

<b>Message:</b>
{alert.get('message', 'No details provided')}
"""
        
        return self.send_message(message)
    
    def notify_portfolio_status(self, status: Dict[str, Any]) -> bool:
        """
        Send portfolio status notification
        
        Args:
            status: Portfolio status
            
        Returns:
            Success status
        """
        portfolio = status.get('portfolio', {})
        metrics = status.get('metrics', {})
        
        total_pnl = portfolio.get('total_pnl_percent', 0)
        emoji = '🟢' if total_pnl > 0 else '🔴' if total_pnl < 0 else '⚪'
        
        message = f"""
📊 <b>Portfolio Status</b>

<b>Active Positions:</b> {status.get('active_positions', 0)}
<b>Total Value:</b> {portfolio.get('total_current_value', 0):.4f} ETH
<b>Total Invested:</b> {portfolio.get('total_invested', 0):.4f} ETH

{emoji} <b>Total P&L:</b> {total_pnl:.2f}%

<b>Sharpe Ratio:</b> {metrics.get('sharpe_ratio', 0):.2f}
<b>Max Drawdown:</b> {metrics.get('max_drawdown', 0):.2f}%
"""
        
        return self.send_message(message)
    
    def notify_scan_complete(self, results: Dict[str, Any]) -> bool:
        """
        Send scan completion notification
        
        Args:
            results: Scan results
            
        Returns:
            Success status
        """
        message = f"""
🔍 <b>Scan Complete</b>

<b>Opportunities Found:</b> {results.get('opportunities_found', 0)}
<b>Trades Executed:</b> {results.get('trades_executed', 0)}
<b>Position Actions:</b> {len(results.get('position_actions', []))}

<b>Portfolio P&L:</b> {results.get('portfolio', {}).get('portfolio', {}).get('total_pnl_percent', 0):.2f}%
"""
        
        return self.send_message(message)
