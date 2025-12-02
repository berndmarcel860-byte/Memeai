# Quick Start Guide - On-Chain Only Bot

Get started with the Memeai bot in minutes using only on-chain data (no social media APIs required).

## Prerequisites

- Python 3.9 or higher
- Telegram account (for alerts)

## Step-by-Step Setup

### 1. Install Dependencies

```bash
# Clone repository
git clone https://github.com/berndmarcel860-byte/Memeai.git
cd Memeai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Setup Telegram Notifications

1. **Create Telegram Bot:**
   - Open Telegram and search for @BotFather
   - Send `/newbot` and follow instructions
   - Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

2. **Get Your Chat ID:**
   - Send a message to your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Find your chat ID in the JSON response

3. **Configure Environment:**
```bash
cp .env.example .env
# Edit .env and add:
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### 3. Configure Trading Settings

Edit `config/config.yaml`:

```yaml
notifications:
  telegram:
    enabled: true  # Enable Telegram alerts

trading_rules:
  min_score_to_buy: 0.6  # Minimum score (0-1)
  min_liquidity: 10  # Minimum liquidity in ETH
  require_liquidity_lock: false  # Set true to only buy locked liquidity
  max_rug_pull_risk: 0.7  # Maximum rug pull risk
  auto_execute_trades: false  # Set true for automatic trading

risk_management:
  stop_loss_percentage: 0.3  # Exit at -30%
  take_profit_percentage: 2.0  # Exit at +200%
  max_concurrent_positions: 5
```

### 4. Run the Bot

**Test Mode (Safe - No Real Trades):**
```bash
python run_onchain_bot.py --mode scan --network ethereum
```

**Continuous Monitoring (Recommended):**
```bash
python run_onchain_bot.py --mode continuous --network ethereum --interval 5
```

This will:
- ✅ Scan every 5 minutes for new tokens
- ✅ Check honeypot, liquidity, contract safety
- ✅ Send Telegram alert for every opportunity
- ✅ Execute trades if auto_execute_trades=true
- ✅ Monitor positions with auto stop-loss/take-profit

### 5. Add Wallet for Live Trading

⚠️ **Only after testing!**

Edit `.env`:
```bash
WALLET_ADDRESS=your_wallet_address
PRIVATE_KEY=your_private_key  # KEEP THIS SECURE!
```

Then in `config/config.yaml`:
```yaml
trading_rules:
  auto_execute_trades: true  # Enable automatic trading
```

## What the Bot Does

### 1. Token Discovery
- Monitors DEX factories (Uniswap, PancakeSwap, etc.)
- Detects new trading pairs as they're created
- Analyzes each token automatically

### 2. On-Chain Analysis
For each token, checks:
- ✅ **Honeypot Detection** - Can you sell it?
- ✅ **Contract Safety** - Any malicious code?
- ✅ **Liquidity Amount** - Enough to trade?
- ✅ **Liquidity Lock** - Is it locked?
- ✅ **Ownership Status** - Is ownership renounced?
- ✅ **Rug Pull Risk** - Combined risk score

### 3. Telegram Alerts
Sends alert with:
- Token name, symbol, contract address
- On-chain score and rating
- Safety check results
- Trading recommendation

### 4. Automated Trading (Optional)
When enabled:
- Buys tokens that pass all checks
- Sets automatic stop-loss (-30% default)
- Sets automatic take-profit (+200% default)
- Monitors positions continuously
- Exits when conditions met

## Example Alert

```
🚀 New Opportunity Detected!

Token: SafeMoonV2 (SAFEV2)
Network: BSC
Contract: 0x1234...

📊 Score: 0.75/1.0
Rating: GOOD
Recommendation: BUY

⚠️ Risk Assessment:
Risk Level: LOW
Risk Score: 0.25/1.0

🔒 Safety Checks:
Honeypot: ✅ NO
Liquidity Locked: ✅ YES
Ownership Renounced: ✅ YES
Safe to Trade: ✅ YES

💰 On-Chain Metrics:
Liquidity: 25.50 ETH
Holders: 150
Contract Age: 2.5h
```

## Safety Tips

1. **Start Small**: Test with minimal funds first
2. **Monitor Alerts**: Check Telegram notifications regularly
3. **Review Positions**: Use `--mode monitor` to check active trades
4. **Set Limits**: Keep max_concurrent_positions low (3-5)
5. **Adjust Rules**: Fine-tune min_score_to_buy based on results

## Troubleshooting

**No Telegram alerts?**
- Check bot token and chat ID in .env
- Ensure notifications.telegram.enabled: true in config
- Send a message to your bot first

**No opportunities found?**
- Try different networks (BSC often has more new tokens)
- Lower min_score_to_buy threshold
- Increase scan interval

**Bot crashes?**
- Check RPC endpoints are responding
- Ensure Python 3.9+ is installed
- Check logs/ directory for error details

## Next Steps

- Review `examples/onchain_bot_example.py` for API usage
- Adjust trading rules based on your risk tolerance
- Enable auto_execute_trades after testing
- Monitor performance and refine parameters

## Support

- Check logs in `logs/` directory
- Review saved analysis in `data/` directory
- Open an issue on GitHub for help

---

**Remember**: Only risk what you can afford to lose. Cryptocurrency trading is highly risky!
