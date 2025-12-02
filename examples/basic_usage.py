"""
Basic usage example for Memeai bot
"""

import sys
sys.path.insert(0, 'src')

from memeai import MemeaiBot


def main():
    print("=== Memeai Bot - Basic Usage Example ===\n")
    
    # Initialize the bot
    print("1. Initializing bot...")
    bot = MemeaiBot()
    
    # Scan for opportunities
    print("\n2. Scanning for opportunities on Ethereum...")
    opportunities = bot.scan_for_opportunities(network='ethereum')
    
    print(f"\nFound {len(opportunities)} opportunities")
    
    # Display top 3 opportunities
    if opportunities:
        print("\n=== Top 3 Opportunities ===")
        for i, opp in enumerate(opportunities[:3], 1):
            score = opp.get('opportunity_score', {})
            token_info = opp.get('token_info', {})
            
            print(f"\n{i}. {token_info.get('name', 'Unknown')} ({token_info.get('symbol', 'N/A')})")
            print(f"   Address: {opp.get('token_address', 'N/A')}")
            print(f"   Score: {score.get('total_score', 0):.2f}")
            print(f"   Rating: {score.get('rating', 'unknown')}")
            print(f"   Recommendation: {score.get('recommendation', 'unknown')}")
            print(f"   Safe to Trade: {opp.get('safe_to_trade', False)}")
    
    # Example: Analyze a specific token (mock address)
    print("\n3. Analyzing specific token...")
    token_address = "0x1234567890123456789012345678901234567890"
    analysis = bot.analyze_token('ethereum', token_address)
    
    print(f"\nToken Analysis:")
    print(f"   Hype Score: {analysis.get('hype', {}).get('hype_score', 0):.2f}")
    print(f"   Risk Level: {analysis.get('risk_assessment', {}).get('risk_level', 'unknown')}")
    print(f"   Safe to Trade: {analysis.get('safe_to_trade', False)}")
    
    # Get portfolio status
    print("\n4. Checking portfolio status...")
    status = bot.get_portfolio_status()
    
    print(f"\nPortfolio Status:")
    print(f"   Active Positions: {status.get('active_positions', 0)}")
    print(f"   Total Value: {status.get('portfolio', {}).get('total_current_value', 0):.4f} ETH")
    print(f"   Total P&L: {status.get('portfolio', {}).get('total_pnl_percent', 0):.2f}%")
    
    print("\n=== Example Complete ===")


if __name__ == '__main__':
    main()
