"""
Simplified on-chain only bot for meme coin trading
Focuses on blockchain data, liquidity locks, honeypot detection, and Telegram alerts
"""

from typing import Dict, Any, List
from loguru import logger

from .config import Config
from .blockchain import DexMonitor, LiquidityTracker, TokenAnalyzer
from .trading import TradeExecutor, OrderManager
from .risk import RiskManager
from .scam_detection import HoneypotDetector, RugPullDetector, ContractAnalyzer
from .notifications import TelegramNotifier
from .utils import setup_logger, DataStorage


class OnChainMemeBot:
    """
    Simplified bot that operates purely on on-chain data
    No social media APIs - focuses on liquidity, honeypot, contract safety
    """
    
    def __init__(self, config_path: str = None):
        """Initialize the on-chain only bot"""
        # Load configuration
        self.config = Config(config_path)
        
        # Setup logging
        setup_logger(self.config.config_data)
        logger.info("Initializing On-Chain Meme Bot...")
        
        # Initialize blockchain components
        self.dex_monitor = DexMonitor(self.config.config_data)
        self.liquidity_tracker = LiquidityTracker(self.dex_monitor.web3_connections)
        self.token_analyzer = TokenAnalyzer(self.dex_monitor.web3_connections)
        
        # Initialize scam detection (critical for on-chain safety)
        self.honeypot_detector = HoneypotDetector(self.dex_monitor.web3_connections)
        self.rug_pull_detector = RugPullDetector(self.config.config_data)
        self.contract_analyzer = ContractAnalyzer(
            self.dex_monitor.web3_connections,
            self.config.config_data
        )
        
        # Initialize trading components
        self.trade_executor = TradeExecutor(
            self.config.config_data,
            self.dex_monitor.web3_connections
        )
        self.order_manager = OrderManager(self.config.config_data)
        
        # Initialize risk management
        self.risk_manager = RiskManager(self.config.config_data)
        
        # Initialize Telegram notifications
        self.telegram = TelegramNotifier(self.config.config_data)
        
        # Initialize data storage
        self.data_storage = DataStorage()
        
        # Load trading rules from config
        self.trading_rules = self.config.get('trading_rules', {})
        
        logger.info("On-Chain Meme Bot initialized successfully")
    
    def scan_new_tokens(self, network: str = 'ethereum') -> List[Dict[str, Any]]:
        """
        Scan for newly launched tokens
        
        Args:
            network: Network to scan
            
        Returns:
            List of new tokens with analysis
        """
        logger.info(f"Scanning for new tokens on {network}...")
        
        # Monitor DEX for new pairs
        new_pairs = self.dex_monitor.monitor_new_pairs(network)
        logger.info(f"Found {len(new_pairs)} new pairs")
        
        analyzed_tokens = []
        
        for pair in new_pairs:
            try:
                # Analyze each token
                analysis = self.analyze_token_onchain(network, pair['token0'], pair)
                
                if analysis:
                    analyzed_tokens.append(analysis)
                    
                    # Send Telegram alert for every opportunity
                    if analysis.get('passes_basic_checks'):
                        self.telegram.notify_new_opportunity(analysis)
                    
            except Exception as e:
                logger.error(f"Error analyzing token {pair.get('token0')}: {e}")
        
        return analyzed_tokens
    
    def analyze_token_onchain(self, network: str, token_address: str,
                              pair_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform on-chain only analysis of a token
        
        Args:
            network: Network name
            token_address: Token contract address
            pair_info: Optional pair information
            
        Returns:
            Complete on-chain analysis
        """
        logger.info(f"Analyzing token on-chain: {token_address}")
        
        analysis = {
            'network': network,
            'token_address': token_address,
            'pair_info': pair_info
        }
        
        # 1. Get token info
        token_info = self.token_analyzer.get_token_info(network, token_address)
        analysis['token_info'] = token_info
        
        if not token_info:
            logger.warning(f"Could not get token info for {token_address}")
            analysis['passes_basic_checks'] = False
            return analysis
        
        # 2. Check honeypot (CRITICAL)
        honeypot_check = self.honeypot_detector.check_honeypot(network, token_address)
        analysis['honeypot_check'] = honeypot_check
        
        if honeypot_check.get('is_honeypot'):
            logger.warning(f"Token {token_address} is a HONEYPOT - rejecting")
            analysis['passes_basic_checks'] = False
            analysis['rejection_reason'] = 'honeypot_detected'
            return analysis
        
        # 3. Check contract safety
        contract_analysis = self.contract_analyzer.analyze_contract(network, token_address)
        analysis['contract_analysis'] = contract_analysis
        
        if contract_analysis.get('safety_score', 0) < 0.5:
            logger.warning(f"Token {token_address} has low safety score")
            analysis['passes_basic_checks'] = False
            analysis['rejection_reason'] = 'low_safety_score'
            return analysis
        
        # 4. Check liquidity
        if pair_info:
            pair_address = pair_info.get('pair_address')
            liquidity_info = self.liquidity_tracker.get_token_liquidity(
                network, token_address, pair_address
            )
            analysis['liquidity'] = liquidity_info
            
            # Check if liquidity meets minimum
            min_liquidity = self.config.get('trading.min_liquidity', 10)
            liquidity_eth = liquidity_info.get('liquidity_formatted', 0) if liquidity_info else 0
            
            if liquidity_eth < min_liquidity:
                logger.warning(f"Liquidity too low: {liquidity_eth} ETH")
                analysis['passes_basic_checks'] = False
                analysis['rejection_reason'] = 'insufficient_liquidity'
                return analysis
            
            # Check liquidity lock status
            lock_status = self.liquidity_tracker.check_liquidity_locked(network, pair_address)
            analysis['liquidity_locked'] = lock_status.get('is_locked', False)
        
        # 5. Check ownership and rug pull risk
        rug_pull_risk = self.rug_pull_detector.assess_rug_pull_risk({
            'liquidity': {'is_locked': analysis.get('liquidity_locked', False)},
            'ownership': {'renounced': False},  # Would check on-chain
            'holder_count': token_info.get('holder_count', 0),
            'holder_distribution': {'top_10_percent': 0.5},
            'contract_age': 0,
            'project': {'has_website': False, 'has_social': False}
        })
        analysis['rug_pull_risk'] = rug_pull_risk
        
        # 6. Calculate on-chain score
        onchain_score = self.calculate_onchain_score(analysis)
        analysis['onchain_score'] = onchain_score
        
        # 7. Apply trading rules
        decision = self.apply_trading_rules(analysis)
        analysis['trading_decision'] = decision
        
        # Determine if passes basic checks
        analysis['passes_basic_checks'] = (
            not honeypot_check.get('is_honeypot', True) and
            contract_analysis.get('safety_score', 0) >= 0.5 and
            rug_pull_risk.get('risk_score', 1.0) < 0.7 and
            onchain_score.get('score', 0) >= 0.5
        )
        
        # Save analysis
        self.data_storage.save_token_data(token_address, analysis)
        
        return analysis
    
    def calculate_onchain_score(self, analysis: Dict[str, Any]) -> Dict[str, float]:
        """
        Calculate score based purely on on-chain metrics
        
        Args:
            analysis: Token analysis data
            
        Returns:
            Scoring results
        """
        scores = {
            'liquidity': 0.0,
            'safety': 0.0,
            'contract': 0.0,
            'risk': 0.0
        }
        
        # Score liquidity (0-1)
        liquidity_eth = analysis.get('liquidity', {}).get('liquidity_formatted', 0)
        if liquidity_eth >= 50:
            scores['liquidity'] = 1.0
        elif liquidity_eth >= 20:
            scores['liquidity'] = 0.8
        elif liquidity_eth >= 10:
            scores['liquidity'] = 0.6
        else:
            scores['liquidity'] = 0.3
        
        # Bonus for liquidity lock
        if analysis.get('liquidity_locked'):
            scores['liquidity'] = min(1.0, scores['liquidity'] * 1.2)
        
        # Score safety (honeypot check)
        if not analysis.get('honeypot_check', {}).get('is_honeypot', True):
            scores['safety'] = 1.0
        else:
            scores['safety'] = 0.0
        
        # Score contract
        contract_safety = analysis.get('contract_analysis', {}).get('safety_score', 0)
        scores['contract'] = contract_safety
        
        # Score rug pull risk (inverse)
        rug_risk = analysis.get('rug_pull_risk', {}).get('risk_score', 1.0)
        scores['risk'] = 1.0 - rug_risk
        
        # Calculate weighted total
        weights = {
            'liquidity': 0.25,
            'safety': 0.35,
            'contract': 0.25,
            'risk': 0.15
        }
        
        total_score = sum(scores[k] * weights[k] for k in weights)
        
        return {
            'score': total_score,
            'component_scores': scores,
            'rating': 'excellent' if total_score >= 0.8 else
                     'good' if total_score >= 0.6 else
                     'fair' if total_score >= 0.4 else 'poor'
        }
    
    def apply_trading_rules(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply preset trading rules based on configuration
        
        Args:
            analysis: Token analysis
            
        Returns:
            Trading decision
        """
        rules = self.trading_rules
        score = analysis.get('onchain_score', {}).get('score', 0)
        
        # Rule 1: Minimum score threshold
        min_score = rules.get('min_score_to_buy', 0.6)
        if score < min_score:
            return {
                'action': 'skip',
                'reason': f'score_below_threshold_{min_score}'
            }
        
        # Rule 2: No honeypots
        if analysis.get('honeypot_check', {}).get('is_honeypot'):
            return {
                'action': 'reject',
                'reason': 'honeypot_detected'
            }
        
        # Rule 3: Minimum liquidity
        liquidity = analysis.get('liquidity', {}).get('liquidity_formatted', 0)
        min_liq = rules.get('min_liquidity', 10)
        if liquidity < min_liq:
            return {
                'action': 'skip',
                'reason': 'insufficient_liquidity'
            }
        
        # Rule 4: Require liquidity lock (if configured)
        if rules.get('require_liquidity_lock', False):
            if not analysis.get('liquidity_locked'):
                return {
                    'action': 'skip',
                    'reason': 'liquidity_not_locked'
                }
        
        # Rule 5: Maximum rug pull risk
        max_rug_risk = rules.get('max_rug_pull_risk', 0.7)
        rug_risk = analysis.get('rug_pull_risk', {}).get('risk_score', 1.0)
        if rug_risk >= max_rug_risk:
            return {
                'action': 'reject',
                'reason': 'high_rug_pull_risk'
            }
        
        # Passed all rules - buy signal
        return {
            'action': 'buy',
            'reason': 'passed_all_rules',
            'confidence': score
        }
    
    def execute_if_profitable(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute trade if opportunity meets criteria
        
        Args:
            analysis: Token analysis
            
        Returns:
            Execution result
        """
        decision = analysis.get('trading_decision', {})
        
        if decision.get('action') != 'buy':
            logger.info(f"Skipping trade: {decision.get('reason')}")
            return {'executed': False, 'reason': decision.get('reason')}
        
        token_address = analysis.get('token_address')
        network = analysis.get('network')
        
        # Calculate position size
        account_balance = 1.0  # Would get from wallet
        position_size = self.risk_manager.calculate_position_size(account_balance)
        
        # Check risk limits
        active_positions = self.order_manager.get_active_positions()
        risk_check = self.risk_manager.check_risk_limits(active_positions, position_size)
        
        if not risk_check.get('within_limits'):
            logger.warning("Trade exceeds risk limits")
            return {'executed': False, 'reason': 'risk_limits_exceeded'}
        
        # Execute buy
        logger.info(f"Executing buy for {token_address}")
        trade_result = self.trade_executor.execute_buy(network, token_address, position_size)
        
        # Send Telegram notification
        self.telegram.notify_trade_execution(trade_result)
        
        if trade_result.get('success'):
            # Open position
            entry_price = 0.001  # Would get from trade
            self.order_manager.open_position(token_address, entry_price, position_size, network)
        
        return {'executed': trade_result.get('success'), 'trade': trade_result}
    
    def monitor_and_exit_positions(self) -> List[Dict[str, Any]]:
        """
        Monitor positions and exit based on preset rules
        
        Returns:
            List of actions taken
        """
        actions = []
        active_positions = self.order_manager.get_active_positions()
        
        logger.info(f"Monitoring {len(active_positions)} positions")
        
        for position in active_positions:
            token = position.get('token')
            network = position.get('network', 'ethereum')
            
            # Update current price (would get from DEX)
            current_price = position.get('entry_price', 0) * 1.1  # Mock
            self.order_manager.update_position(token, current_price)
            
            # Check exit conditions
            exit_check = self.order_manager.check_exit_conditions(token)
            
            if exit_check.get('should_exit'):
                reason = exit_check.get('reason')
                logger.info(f"Exiting position {token}: {reason}")
                
                # Execute sell
                amount = position.get('amount', 0)
                sell_result = self.trade_executor.execute_sell(network, token, amount)
                
                if sell_result.get('success'):
                    # Close position
                    closed = self.order_manager.close_position(token, current_price)
                    
                    # Send Telegram notification
                    self.telegram.notify_position_exit(closed['position'], reason)
                    
                    actions.append({
                        'action': 'sell',
                        'token': token,
                        'reason': reason,
                        'pnl': exit_check.get('pnl_percent')
                    })
        
        return actions
    
    def run_scan_and_trade_cycle(self, network: str = 'ethereum') -> Dict[str, Any]:
        """
        Run complete scan and trade cycle
        
        Args:
            network: Network to scan
            
        Returns:
            Cycle results
        """
        logger.info("Starting on-chain scan and trade cycle...")
        
        # 1. Scan for new tokens
        new_tokens = self.scan_new_tokens(network)
        
        # 2. Execute trades on viable opportunities
        trades_executed = []
        for token in new_tokens:
            if token.get('passes_basic_checks'):
                result = self.execute_if_profitable(token)
                if result.get('executed'):
                    trades_executed.append(result)
        
        # 3. Monitor and exit positions
        position_actions = self.monitor_and_exit_positions()
        
        # 4. Get portfolio status
        portfolio_status = self.order_manager.get_portfolio_value()
        
        results = {
            'opportunities_found': len(new_tokens),
            'viable_opportunities': len([t for t in new_tokens if t.get('passes_basic_checks')]),
            'trades_executed': len(trades_executed),
            'position_actions': position_actions,
            'portfolio': portfolio_status
        }
        
        # Send completion notification
        self.telegram.notify_scan_complete(results)
        
        logger.info("Scan and trade cycle complete")
        
        return results
