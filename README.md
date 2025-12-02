# Memeai - AI Meme Coin Trading Bot

An intelligent AI-powered bot that tracks new meme coin launches, analyzes social trends, monitors liquidity, and automates trading decisions to profit from early opportunities.

## 🚀 Two Modes of Operation

### 1. **On-Chain Only Bot (Recommended for No Social APIs)**
Pure blockchain analysis with Telegram alerts - **No social media APIs required!**

- ✅ Scans new token launches on DEXes
- ✅ Checks liquidity and liquidity locks
- ✅ Detects honeypots and scams
- ✅ Analyzes contract safety
- ✅ Evaluates ownership status
- ✅ Applies preset buy/sell rules
- ✅ Sends Telegram alerts for every opportunity
- ✅ Automated trading based on on-chain data only

**Run with:** `python run_onchain_bot.py --mode continuous`

### 2. **Full-Featured Bot (Requires Social APIs)**
Comprehensive analysis including social media sentiment and trends.

## Features

### 🔍 Blockchain Monitoring
- **DEX Tracking**: Monitors Uniswap, PancakeSwap, and other DEXes for new token launches
- **Liquidity Analysis**: Tracks liquidity pools and trading volumes in real-time
- **Token Metrics**: Analyzes holder distribution, contract age, and on-chain activity

### 📱 Social Media Analysis
- **Twitter Monitoring**: Tracks trending hashtags and influencer mentions
- **Reddit Scanning**: Monitors crypto subreddits for emerging trends
- **Telegram Integration**: Analyzes signals from trading channels
- **Sentiment Analysis**: AI-powered sentiment scoring of social content

### 🤖 Machine Learning & Analysis
- **Hype Detection**: ML algorithms identify early hype signals before market reaction
- **Pattern Recognition**: Recognizes profitable trading patterns and market manipulation
- **Opportunity Scoring**: Comprehensive scoring system ranks tokens by potential

### 💰 Automated Trading
- **Smart Execution**: Automated buy/sell decisions based on data-driven insights
- **Gas Optimization**: Intelligent gas price management
- **Slippage Control**: Configurable slippage tolerance

### 🛡️ Risk Management
- **Position Sizing**: Automated calculation based on risk parameters
- **Stop-Loss/Take-Profit**: Automatic exit at configured levels
- **Portfolio Management**: Diversification and allocation optimization
- **Maximum Position Limits**: Prevents overexposure

### 🚨 Scam Detection
- **Honeypot Detection**: Identifies tokens that prevent selling
- **Rug Pull Analysis**: Assesses liquidity lock, ownership, and holder concentration
- **Contract Analysis**: Scans smart contracts for malicious code
- **Safety Scoring**: Comprehensive risk assessment before trading

## Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/berndmarcel860-byte/Memeai.git
cd Memeai
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys and wallet details
```

5. **Configure bot settings**
```bash
# Edit config/config.yaml to customize bot behavior
```

## Configuration

### Essential Settings

**Trading Wallet** (via .env file):
```bash
WALLET_ADDRESS=your_wallet_address
PRIVATE_KEY=your_private_key  # KEEP SECURE!
```

**Risk Parameters** (config/config.yaml):
```yaml
risk_management:
  max_portfolio_risk: 0.2
  stop_loss_percentage: 0.3
  take_profit_percentage: 2.0
  max_concurrent_positions: 5
```

**Social Media APIs** (optional, .env file):
```bash
TWITTER_API_KEY=your_key
REDDIT_CLIENT_ID=your_id
TELEGRAM_BOT_TOKEN=your_token
```

## Usage

### On-Chain Only Bot (No Social APIs)

**Single Scan**
```bash
python run_onchain_bot.py --mode scan --network ethereum
```

**Monitor Positions**
```bash
python run_onchain_bot.py --mode monitor
```

**Continuous Operation (Recommended)**
```bash
python run_onchain_bot.py --mode continuous --network bsc --interval 5
```

This will:
- Scan for new tokens every 5 minutes
- Analyze liquidity, honeypot risks, contract safety
- Send Telegram alert for every opportunity found
- Auto-execute trades based on preset rules
- Monitor positions with stop-loss/take-profit

### Full-Featured Bot (With Social APIs)

**Single Scan**
```bash
python -m src.memeai --mode scan --network ethereum
```

**Continuous Operation**
```bash
python -m src.memeai --mode continuous --network bsc
```

### Python API

**On-Chain Only Bot:**
```python
from src.memeai.onchain_bot import OnChainMemeBot

# Initialize bot (no social APIs needed)
bot = OnChainMemeBot(config_path='config/config.yaml')

# Scan for new tokens with on-chain analysis
new_tokens = bot.scan_new_tokens(network='ethereum')

# Analyze specific token (on-chain only)
analysis = bot.analyze_token_onchain('ethereum', '0x...')

# Check if passes all safety checks
if analysis['passes_basic_checks']:
    # Execute if profitable
    result = bot.execute_if_profitable(analysis)

# Monitor and auto-exit positions
actions = bot.monitor_and_exit_positions()

# Run complete cycle
results = bot.run_scan_and_trade_cycle(network='ethereum')
```

**Full-Featured Bot:**
```python
from src.memeai import MemeaiBot

# Initialize bot (requires social APIs)
bot = MemeaiBot(config_path='config/config.yaml')

# Scan for opportunities (includes social analysis)
opportunities = bot.scan_for_opportunities(network='ethereum')

# Analyze specific token (full analysis)
analysis = bot.analyze_token('ethereum', '0x...')

# Execute trade
if analysis['safe_to_trade']:
    result = bot.execute_trade_decision(analysis)
```

## Architecture

```
src/memeai/
├── blockchain/          # DEX monitoring and blockchain interaction
│   ├── dex_monitor.py
│   ├── liquidity_tracker.py
│   └── token_analyzer.py
├── social/             # Social media monitoring
│   ├── twitter_monitor.py
│   ├── reddit_monitor.py
│   ├── telegram_monitor.py
│   └── sentiment_analyzer.py
├── analysis/           # ML and pattern analysis
│   ├── hype_detector.py
│   ├── pattern_analyzer.py
│   └── opportunity_scorer.py
├── trading/            # Trade execution
│   ├── trade_executor.py
│   └── order_manager.py
├── risk/              # Risk management
│   ├── risk_manager.py
│   └── portfolio_manager.py
├── scam_detection/    # Security analysis
│   ├── honeypot_detector.py
│   ├── rug_pull_detector.py
│   └── contract_analyzer.py
└── utils/             # Utilities
    ├── logger.py
    └── data_storage.py
```

## How It Works

1. **Discovery**: Monitors DEXes for new token launches and trading pairs
2. **Analysis**: 
   - Gathers social media mentions and sentiment
   - Checks contract for security issues
   - Analyzes liquidity and holder distribution
   - Detects early hype signals using ML
3. **Scoring**: Ranks opportunities based on multiple factors
4. **Risk Assessment**: Evaluates risk vs. reward
5. **Execution**: Automatically executes trades on high-scoring opportunities
6. **Monitoring**: Tracks positions and executes stop-loss/take-profit
7. **Management**: Manages portfolio allocation and diversification

## Safety & Security

⚠️ **IMPORTANT WARNINGS**:

- **High Risk**: Meme coin trading is extremely risky. Only invest what you can afford to lose.
- **Private Keys**: Never share your private keys. Store them securely in .env file (not in git).
- **Test First**: Always test with small amounts on testnets before live trading.
- **Scam Awareness**: Even with detection, some scams may bypass filters.
- **No Guarantees**: This bot does not guarantee profits. Past performance doesn't predict future results.

### Security Best Practices

1. Use a dedicated wallet with limited funds
2. Keep private keys in .env file (already in .gitignore)
3. Enable all scam detection features
4. Set conservative risk limits
5. Monitor bot activity regularly
6. Review all transactions
7. Keep software updated

## Supported Networks

- Ethereum (Uniswap V2/V3)
- Binance Smart Chain (PancakeSwap)
- Base (Uniswap V2)

Additional networks can be added by configuring RPC endpoints and DEX router addresses.

## Roadmap

- [ ] Advanced ML models for better hype prediction
- [ ] Integration with more social platforms (Discord, etc.)
- [ ] Multi-DEX aggregation
- [ ] MEV protection
- [ ] Web dashboard for monitoring
- [ ] Mobile notifications
- [ ] Backtesting framework
- [ ] Copy trading features

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Disclaimer

This software is provided "as is" without warranty of any kind. The authors are not responsible for any losses incurred through the use of this bot. Cryptocurrency trading carries substantial risk. Always do your own research and trade responsibly.

## License

MIT License - see LICENSE file for details

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check existing documentation
- Review configuration examples

---

**Remember**: Never risk more than you can afford to lose. This bot is a tool to assist with trading decisions, not a guarantee of profits.