"""
Example demonstrating risk management features
"""

import sys
sys.path.insert(0, 'src')

from memeai.risk import RiskManager, PortfolioManager
from memeai.config import Config


def main():
    print("=== Risk Management Example ===\n")
    
    # Initialize components
    config = Config()
    risk_manager = RiskManager(config.config_data)
    portfolio_manager = PortfolioManager(config.config_data)
    
    # Example 1: Calculate position size
    print("1. Position Sizing")
    account_balance = 1.0  # 1 ETH
    position_size = risk_manager.calculate_position_size(account_balance, risk_per_trade=0.02)
    print(f"   Account Balance: {account_balance} ETH")
    print(f"   Recommended Position Size: {position_size:.4f} ETH")
    
    # Example 2: Calculate stop-loss and take-profit
    print("\n2. Stop-Loss & Take-Profit")
    entry_price = 0.001  # ETH
    stop_loss = risk_manager.calculate_stop_loss(entry_price)
    take_profit = risk_manager.calculate_take_profit(entry_price)
    print(f"   Entry Price: {entry_price} ETH")
    print(f"   Stop-Loss: {stop_loss:.6f} ETH (-30%)")
    print(f"   Take-Profit: {take_profit:.6f} ETH (+200%)")
    
    # Example 3: Risk assessment
    print("\n3. Trade Risk Assessment")
    token_data = {
        'blockchain': {
            'liquidity': 5,  # Low liquidity
            'top_holder_concentration': 0.6,  # High concentration
            'contract_age': 1800  # 30 minutes old
        },
        'scam_detection': {
            'is_honeypot': False
        }
    }
    risk_assessment = risk_manager.assess_trade_risk(token_data)
    print(f"   Risk Score: {risk_assessment['risk_score']:.2f}")
    print(f"   Risk Level: {risk_assessment['risk_level']}")
    print(f"   Recommendation: {risk_assessment['recommendation']}")
    print(f"   Risk Factors: {', '.join(risk_assessment['risk_factors'])}")
    
    # Example 4: Portfolio diversification
    print("\n4. Portfolio Diversification Check")
    mock_positions = [
        {'token': '0xAAA...', 'invested': 0.5},
        {'token': '0xBBB...', 'invested': 0.3},
        {'token': '0xCCC...', 'invested': 0.2}
    ]
    diversification = portfolio_manager.check_diversification(mock_positions)
    print(f"   Diversification Score: {diversification['diversification_score']:.2f}")
    print(f"   Concentration Risk: {diversification['concentration_risk']:.2f}")
    print(f"   Max Position: {diversification['max_position_percent']:.1f}%")
    if diversification['recommendations']:
        print("   Recommendations:")
        for rec in diversification['recommendations']:
            print(f"     - {rec}")
    
    print("\n=== Example Complete ===")


if __name__ == '__main__':
    main()
