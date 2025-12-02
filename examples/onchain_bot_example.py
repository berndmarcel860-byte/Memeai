"""
Example: Using the On-Chain Only Bot
Demonstrates pure on-chain analysis without social media APIs
"""

import sys
sys.path.insert(0, 'src')

from memeai.onchain_bot import OnChainMemeBot


def main():
    print("=== On-Chain Only Bot Example ===\n")
    
    # Initialize the on-chain bot
    print("1. Initializing on-chain bot...")
    bot = OnChainMemeBot()
    print("   ✅ Bot initialized (no social APIs required)\n")
    
    # Example token address (mock)
    token_address = "0x1234567890123456789012345678901234567890"
    network = "ethereum"
    
    # Perform on-chain analysis
    print(f"2. Analyzing token on-chain: {token_address[:10]}...")
    analysis = bot.analyze_token_onchain(network, token_address)
    
    print("\n=== On-Chain Analysis Results ===")
    
    # Token info
    token_info = analysis.get('token_info') or {}
    print(f"\n📋 Token Info:")
    print(f"   Name: {token_info.get('name', 'Unknown')}")
    print(f"   Symbol: {token_info.get('symbol', 'N/A')}")
    print(f"   Total Supply: {token_info.get('total_supply_formatted', 0):,.0f}")
    
    # Safety checks
    print(f"\n🔒 Safety Checks:")
    honeypot = analysis.get('honeypot_check') or {}
    print(f"   Honeypot: {'❌ DETECTED' if honeypot.get('is_honeypot') else '✅ SAFE'}")
    
    contract = analysis.get('contract_analysis') or {}
    print(f"   Contract Safety: {contract.get('safety_score', 0):.2f}/1.0")
    
    rug_risk = analysis.get('rug_pull_risk') or {}
    print(f"   Rug Pull Risk: {rug_risk.get('risk_level', 'unknown').upper()}")
    
    # Liquidity
    liquidity = analysis.get('liquidity') or {}
    print(f"\n💰 Liquidity:")
    print(f"   Pool Balance: {liquidity.get('liquidity_formatted', 0):.2f} tokens")
    print(f"   Locked: {'✅ YES' if analysis.get('liquidity_locked') else '❌ NO'}")
    
    # On-chain score
    score = analysis.get('onchain_score') or {}
    print(f"\n📊 On-Chain Score:")
    print(f"   Overall Score: {score.get('score', 0):.2f}/1.0")
    print(f"   Rating: {score.get('rating', 'unknown').upper()}")
    
    # Trading decision
    decision = analysis.get('trading_decision') or {}
    print(f"\n🎯 Trading Decision:")
    print(f"   Action: {decision.get('action', 'unknown').upper()}")
    print(f"   Reason: {decision.get('reason', 'N/A')}")
    print(f"   Confidence: {decision.get('confidence', 0):.2f}")
    
    # Overall verdict
    print(f"\n✅ Passes Basic Checks: {'YES' if analysis.get('passes_basic_checks') else 'NO'}")
    
    # Example 2: Calculate on-chain score
    print("\n\n3. On-Chain Scoring Example")
    print("   Components:")
    components = score.get('component_scores') or {}
    for name, value in components.items():
        print(f"   - {name.capitalize()}: {value:.2f}")
    
    # Example 3: Apply trading rules
    print("\n\n4. Trading Rules Application")
    print("   Preset rules evaluate:")
    print("   - ✓ Minimum score threshold")
    print("   - ✓ Honeypot check")
    print("   - ✓ Liquidity requirements")
    print("   - ✓ Liquidity lock status")
    print("   - ✓ Rug pull risk assessment")
    
    if decision.get('action') == 'buy':
        print("\n   🟢 RESULT: Token meets all criteria for purchase")
    else:
        print(f"\n   🔴 RESULT: Token rejected - {decision.get('reason')}")
    
    print("\n=== Example Complete ===")
    print("\nKey Features:")
    print("✅ No social media APIs required")
    print("✅ Pure on-chain analysis")
    print("✅ Honeypot detection")
    print("✅ Liquidity lock checking")
    print("✅ Contract safety analysis")
    print("✅ Automated buy/sell rules")
    print("✅ Telegram alerts for opportunities")


if __name__ == '__main__':
    main()
