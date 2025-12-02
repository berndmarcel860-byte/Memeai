"""
Configuration management for the Memeai bot
"""

import os
import yaml
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration management"""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path or "config/config.yaml"
        self.config_data = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f) or {}
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
        return {
            'blockchain': {
                'networks': ['ethereum', 'bsc', 'base'],
                'rpc_endpoints': {
                    'ethereum': os.getenv('ETHEREUM_RPC_URL', 'https://eth.llamarpc.com'),
                    'bsc': os.getenv('BSC_RPC_URL', 'https://bsc-dataseed.binance.org/'),
                    'base': os.getenv('BASE_RPC_URL', 'https://mainnet.base.org'),
                },
                'dex_routers': {
                    'uniswap_v2': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
                    'uniswap_v3': '0xE592427A0AEce92De3Edee1F18E0157C05861564',
                    'pancakeswap': '0x10ED43C718714eb63d5aA57B78B54704E256024E',
                },
            },
            'social': {
                'twitter': {
                    'enabled': True,
                    'api_key': os.getenv('TWITTER_API_KEY'),
                    'api_secret': os.getenv('TWITTER_API_SECRET'),
                    'keywords': ['#memecoin', '#altcoin', '#crypto', '#DeFi'],
                },
                'reddit': {
                    'enabled': True,
                    'client_id': os.getenv('REDDIT_CLIENT_ID'),
                    'client_secret': os.getenv('REDDIT_CLIENT_SECRET'),
                    'subreddits': ['CryptoMoonShots', 'SatoshiStreetBets', 'CryptoCurrency'],
                },
                'telegram': {
                    'enabled': True,
                    'bot_token': os.getenv('TELEGRAM_BOT_TOKEN'),
                    'channels': [],
                },
            },
            'trading': {
                'wallet_address': os.getenv('WALLET_ADDRESS'),
                'private_key': os.getenv('PRIVATE_KEY'),
                'max_position_size': 0.1,  # ETH or BNB
                'min_liquidity': 10,  # in ETH/BNB
                'slippage_tolerance': 0.05,
                'gas_price_multiplier': 1.2,
            },
            'risk_management': {
                'max_portfolio_risk': 0.2,
                'stop_loss_percentage': 0.3,
                'take_profit_percentage': 2.0,
                'max_concurrent_positions': 5,
                'min_profit_threshold': 0.1,
            },
            'scam_detection': {
                'min_contract_age': 3600,  # seconds
                'max_holder_concentration': 0.5,
                'min_holder_count': 50,
                'check_honeypot': True,
                'check_source_code': True,
            },
            'ml_models': {
                'hype_detection_threshold': 0.7,
                'sentiment_threshold': 0.6,
                'model_paths': {
                    'sentiment': 'models/sentiment_model.pkl',
                    'hype': 'models/hype_model.pkl',
                },
            },
            'logging': {
                'level': 'INFO',
                'format': '<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>',
            },
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot notation key"""
        keys = key.split('.')
        value = self.config_data
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def save(self, path: str = None):
        """Save current configuration to file"""
        save_path = path or self.config_path
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, 'w') as f:
            yaml.dump(self.config_data, f, default_flow_style=False)
