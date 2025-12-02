"""
Main bot orchestrator that coordinates all modules
"""

from typing import Dict, Any, List
from loguru import logger

from .config import Config
from .blockchain import DexMonitor, LiquidityTracker, TokenAnalyzer
from .social import TwitterMonitor, RedditMonitor, TelegramMonitor, SentimentAnalyzer
from .analysis import HypeDetector, PatternAnalyzer, OpportunityScorer
from .trading import TradeExecutor, OrderManager
from .risk import RiskManager, PortfolioManager
from .scam_detection import HoneypotDetector, RugPullDetector, ContractAnalyzer
from .utils import setup_logger, DataStorage


class MemeaiBot:
    """Main AI bot for meme coin trading"""
    
    def __init__(self, config_path: str = None):
        """Initialize the bot with all components"""
        # Load configuration
        self.config = Config(config_path)
        
        # Setup logging
        setup_logger(self.config.config_data)
        logger.info("Initializing Memeai Bot...")
        
        # Initialize blockchain components
        self.dex_monitor = DexMonitor(self.config.config_data)
        self.liquidity_tracker = LiquidityTracker(self.dex_monitor.web3_connections)
        self.token_analyzer = TokenAnalyzer(self.dex_monitor.web3_connections)
        
        # Initialize social media monitors
        self.twitter_monitor = TwitterMonitor(self.config.config_data)
        self.reddit_monitor = RedditMonitor(self.config.config_data)
        self.telegram_monitor = TelegramMonitor(self.config.config_data)
        self.sentiment_analyzer = SentimentAnalyzer(self.config.config_data)
        
        # Initialize analysis components
        self.hype_detector = HypeDetector(self.config.config_data)
        self.pattern_analyzer = PatternAnalyzer(self.config.config_data)
        self.opportunity_scorer = OpportunityScorer(self.config.config_data)
        
        # Initialize trading components
        self.trade_executor = TradeExecutor(
            self.config.config_data,
            self.dex_monitor.web3_connections
        )
        self.order_manager = OrderManager(self.config.config_data)
        
        # Initialize risk management
        self.risk_manager = RiskManager(self.config.config_data)
        self.portfolio_manager = PortfolioManager(self.config.config_data)
        
        # Initialize scam detection
        self.honeypot_detector = HoneypotDetector(self.dex_monitor.web3_connections)
        self.rug_pull_detector = RugPullDetector(self.config.config_data)
        self.contract_analyzer = ContractAnalyzer(
            self.dex_monitor.web3_connections,
            self.config.config_data
        )
        
        # Initialize data storage
        self.data_storage = DataStorage()
        
        logger.info("Memeai Bot initialized successfully")
    
    def scan_for_opportunities(self, network: str = 'ethereum') -> List[Dict[str, Any]]:
        """
        Scan for new meme coin opportunities
        
        Args:
            network: Network to scan
            
        Returns:
            List of opportunities with scores
        """
        logger.info(f"Scanning for opportunities on {network}...")
        
        # 1. Monitor DEX for new pairs
        new_pairs = self.dex_monitor.monitor_new_pairs(network)
        logger.info(f"Found {len(new_pairs)} new pairs")
        
        opportunities = []
        
        for pair in new_pairs:
            try:
                # Analyze the token
                token_analysis = self.analyze_token(network, pair['token0'])
                
                if token_analysis and token_analysis.get('safe_to_trade'):
                    opportunities.append(token_analysis)
                    
            except Exception as e:
                logger.error(f"Error analyzing token: {e}")
        
        # Sort by score
        opportunities.sort(
            key=lambda x: x.get('opportunity_score', {}).get('total_score', 0),
            reverse=True
        )
        
        # Save scan results
        self.data_storage.save_opportunity_scan(opportunities)
        
        logger.info(f"Found {len(opportunities)} viable opportunities")
        return opportunities
    
    def analyze_token(self, network: str, token_address: str) -> Dict[str, Any]:
        """
        Perform comprehensive token analysis
        
        Args:
            network: Network name
            token_address: Token address
            
        Returns:
            Complete analysis results
        """
        logger.info(f"Analyzing token: {token_address}")
        
        analysis = {
            'network': network,
            'token_address': token_address
        }
        
        # 1. Get basic token info
        token_info = self.token_analyzer.get_token_info(network, token_address)
        analysis['token_info'] = token_info
        
        # 2. Check for scams
        honeypot_check = self.honeypot_detector.check_honeypot(network, token_address)
        analysis['honeypot_check'] = honeypot_check
        
        if honeypot_check.get('is_honeypot'):
            logger.warning(f"Token {token_address} is a honeypot")
            analysis['safe_to_trade'] = False
            return analysis
        
        rug_pull_risk = self.rug_pull_detector.assess_rug_pull_risk({
            'contract_age': 0,  # Would get from blockchain
            'holder_count': 100,
            'liquidity': {'is_locked': False},
            'ownership': {'renounced': False}
        })
        analysis['rug_pull_risk'] = rug_pull_risk
        
        # 3. Analyze social sentiment
        social_data = self.gather_social_data(token_info.get('symbol', ''))
        analysis['social'] = social_data
        
        # 4. Detect hype
        hype_analysis = self.hype_detector.detect_hype({
            'social': social_data,
            'blockchain': {'liquidity_change': 0, 'holder_change': 0, 'volume_ratio': 1.0}
        })
        analysis['hype'] = hype_analysis
        
        # 5. Score opportunity
        opportunity_score = self.opportunity_scorer.score_opportunity({
            'analysis': hype_analysis,
            'social': social_data,
            'blockchain': {'liquidity': 10, 'holder_count': 100, 'volume_24h': 50000},
            'scam_detection': {
                'is_honeypot': honeypot_check.get('is_honeypot', False),
                'verified': False,
                'high_risk': rug_pull_risk.get('risk_level') == 'critical'
            }
        })
        analysis['opportunity_score'] = opportunity_score
        
        # 6. Risk assessment
        risk_assessment = self.risk_manager.assess_trade_risk(analysis)
        analysis['risk_assessment'] = risk_assessment
        
        # Determine if safe to trade
        analysis['safe_to_trade'] = (
            not honeypot_check.get('is_honeypot', True) and
            rug_pull_risk.get('risk_score', 1.0) < 0.7 and
            risk_assessment.get('risk_score', 1.0) < 0.7
        )
        
        # Save analysis
        self.data_storage.save_token_data(token_address, analysis)
        
        return analysis
    
    def gather_social_data(self, token_symbol: str) -> Dict[str, Any]:
        """
        Gather social media data for a token
        
        Args:
            token_symbol: Token symbol
            
        Returns:
            Aggregated social data
        """
        social_data = {
            'mention_count': 0,
            'sentiment': 0.5,
            'engagement': 0
        }
        
        try:
            # Twitter data
            tweets = self.twitter_monitor.search_tweets(token_symbol, limit=50)
            social_data['twitter_mentions'] = len(tweets)
            
            # Reddit data
            reddit_posts = self.reddit_monitor.search_mentions(token_symbol)
            social_data['reddit_mentions'] = len(reddit_posts)
            
            # Analyze sentiment
            all_texts = [t.get('text', '') for t in tweets]
            all_texts.extend([p.get('title', '') for p in reddit_posts])
            
            if all_texts:
                sentiment_results = self.sentiment_analyzer.analyze_batch(all_texts)
                sentiment_agg = self.sentiment_analyzer.aggregate_sentiment(sentiment_results)
                social_data['sentiment'] = sentiment_agg.get('average_sentiment', 0.5)
            
            social_data['mention_count'] = len(tweets) + len(reddit_posts)
            social_data['engagement'] = sum(t.get('like_count', 0) for t in tweets)
            
        except Exception as e:
            logger.error(f"Error gathering social data: {e}")
        
        return social_data
    
    def execute_trade_decision(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make and execute trading decision
        
        Args:
            opportunity: Analyzed opportunity
            
        Returns:
            Trade execution result
        """
        token_address = opportunity.get('token_address')
        network = opportunity.get('network', 'ethereum')
        
        # Check if should trade
        score = opportunity.get('opportunity_score', {}).get('total_score', 0)
        recommendation = opportunity.get('opportunity_score', {}).get('recommendation', 'avoid')
        
        if recommendation in ['avoid', 'avoid_high_risk', 'avoid_low_liquidity']:
            logger.info(f"Skipping trade: {recommendation}")
            return {'success': False, 'reason': recommendation}
        
        if score < 0.6:
            logger.info(f"Score too low: {score}")
            return {'success': False, 'reason': 'low_score'}
        
        # Calculate position size
        account_balance = 1.0  # Would get from wallet
        position_size = self.risk_manager.calculate_position_size(account_balance)
        
        # Check risk limits
        active_positions = self.order_manager.get_active_positions()
        risk_check = self.risk_manager.check_risk_limits(active_positions, position_size)
        
        if not risk_check.get('within_limits'):
            logger.warning("Trade exceeds risk limits")
            return {'success': False, 'reason': 'risk_limits_exceeded'}
        
        # Execute buy order
        logger.info(f"Executing buy for {token_address}")
        trade_result = self.trade_executor.execute_buy(
            network,
            token_address,
            position_size
        )
        
        if trade_result.get('success'):
            # Open position
            entry_price = 0.001  # Would get from trade result
            self.order_manager.open_position(
                token_address,
                entry_price,
                position_size,
                network
            )
        
        return trade_result
    
    def monitor_positions(self) -> List[Dict[str, Any]]:
        """
        Monitor active positions and check exit conditions
        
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
                sell_result = self.trade_executor.execute_sell(
                    network,
                    token,
                    amount
                )
                
                if sell_result.get('success'):
                    # Close position
                    self.order_manager.close_position(token, current_price)
                    actions.append({
                        'action': 'sell',
                        'token': token,
                        'reason': reason,
                        'pnl': exit_check.get('pnl_percent')
                    })
        
        return actions
    
    def get_portfolio_status(self) -> Dict[str, Any]:
        """
        Get current portfolio status
        
        Returns:
            Portfolio metrics
        """
        portfolio = self.order_manager.get_portfolio_value()
        active_positions = self.order_manager.get_active_positions()
        
        # Calculate metrics
        metrics = self.portfolio_manager.calculate_portfolio_metrics(active_positions)
        diversification = self.portfolio_manager.check_diversification(active_positions)
        
        return {
            'portfolio': portfolio,
            'metrics': metrics,
            'diversification': diversification,
            'active_positions': len(active_positions)
        }
    
    def run_scan_cycle(self, network: str = 'ethereum') -> Dict[str, Any]:
        """
        Run a complete scan and trade cycle
        
        Args:
            network: Network to scan
            
        Returns:
            Cycle results
        """
        logger.info("Starting scan cycle...")
        
        # 1. Scan for opportunities
        opportunities = self.scan_for_opportunities(network)
        
        # 2. Execute trades on top opportunities
        trades_executed = []
        for opp in opportunities[:3]:  # Top 3
            if opp.get('opportunity_score', {}).get('total_score', 0) >= 0.7:
                result = self.execute_trade_decision(opp)
                if result.get('success'):
                    trades_executed.append(result)
        
        # 3. Monitor existing positions
        position_actions = self.monitor_positions()
        
        # 4. Get portfolio status
        portfolio_status = self.get_portfolio_status()
        
        logger.info("Scan cycle complete")
        
        return {
            'opportunities_found': len(opportunities),
            'trades_executed': len(trades_executed),
            'position_actions': position_actions,
            'portfolio': portfolio_status
        }
