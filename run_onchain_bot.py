#!/usr/bin/env python3
"""
On-Chain Only Meme Coin Bot
Focuses on blockchain data, liquidity locks, honeypot detection, and Telegram alerts
No social media APIs required
"""

import argparse
import sys
import time
import schedule
from loguru import logger

sys.path.insert(0, 'src')

from memeai.onchain_bot import OnChainMemeBot


def main():
    """Main entry point for on-chain bot"""
    parser = argparse.ArgumentParser(
        description='Memeai On-Chain Bot - Profit from new meme coins using on-chain data only'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config/config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--network',
        type=str,
        default='ethereum',
        choices=['ethereum', 'bsc', 'base'],
        help='Network to monitor'
    )
    parser.add_argument(
        '--mode',
        type=str,
        default='scan',
        choices=['scan', 'monitor', 'continuous'],
        help='Operation mode'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=5,
        help='Scan interval in minutes (continuous mode only)'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        print("\n" + "="*60)
        print("  MEMEAI ON-CHAIN BOT - MEME COIN PROFIT MAXIMIZER")
        print("="*60)
        print("\nInitializing bot...")
        
        bot = OnChainMemeBot(config_path=args.config)
        
        print("✅ Bot initialized successfully")
        print(f"📡 Network: {args.network.upper()}")
        print(f"🔧 Mode: {args.mode.upper()}\n")
        
        if args.mode == 'scan':
            # Single scan cycle
            print("🔍 Running single scan cycle...\n")
            results = bot.run_scan_and_trade_cycle(network=args.network)
            
            print("\n" + "="*60)
            print("  SCAN RESULTS")
            print("="*60)
            print(f"🎯 Opportunities Found: {results['opportunities_found']}")
            print(f"✅ Viable Opportunities: {results['viable_opportunities']}")
            print(f"💰 Trades Executed: {results['trades_executed']}")
            print(f"📊 Position Actions: {len(results['position_actions'])}")
            print(f"\n💼 Portfolio P&L: {results['portfolio']['total_pnl_percent']:.2f}%")
            print("="*60 + "\n")
            
        elif args.mode == 'monitor':
            # Monitor existing positions only
            print("👀 Monitoring positions...\n")
            actions = bot.monitor_and_exit_positions()
            
            print("\n" + "="*60)
            print("  POSITION MONITORING")
            print("="*60)
            print(f"📊 Actions Taken: {len(actions)}")
            
            for action in actions:
                emoji = '🟢' if action['pnl'] > 0 else '🔴'
                print(f"{emoji} {action['action'].upper()} {action['token'][:10]}... "
                      f"(Reason: {action['reason']}, P&L: {action['pnl']:.2f}%)")
            
            status = bot.order_manager.get_portfolio_value()
            print(f"\n💼 Portfolio Value: {status['total_current_value']:.4f} ETH")
            print(f"📈 Total P&L: {status['total_pnl_percent']:.2f}%")
            print("="*60 + "\n")
            
        elif args.mode == 'continuous':
            # Continuous operation
            print("🔄 Starting continuous operation...")
            print(f"⏱️  Scan interval: {args.interval} minutes")
            print("📱 Telegram alerts: ENABLED for every opportunity")
            print("❌ Press Ctrl+C to stop\n")
            print("="*60 + "\n")
            
            def job():
                """Scheduled scan job"""
                timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
                print(f"\n[{timestamp}] 🔍 Running scheduled scan...")
                
                try:
                    results = bot.run_scan_and_trade_cycle(network=args.network)
                    
                    print(f"  ✅ Found {results['viable_opportunities']} viable opportunities")
                    print(f"  💰 Executed {results['trades_executed']} trades")
                    print(f"  📊 Portfolio P&L: {results['portfolio']['total_pnl_percent']:.2f}%")
                    
                except Exception as e:
                    print(f"  ❌ Error during scan: {e}")
                    logger.error(f"Scan error: {e}")
            
            # Schedule scans
            schedule.every(args.interval).minutes.do(job)
            
            # Run immediately
            job()
            
            # Continuous loop
            while True:
                schedule.run_pending()
                time.sleep(1)
        
        print("\n✅ Operation complete")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Shutting down gracefully...")
        logger.info("Bot stopped by user")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
