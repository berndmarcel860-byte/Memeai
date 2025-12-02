"""
Main entry point for the Memeai bot
"""

import argparse
import sys
from loguru import logger

from .bot import MemeaiBot


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Memeai - AI Meme Coin Trading Bot')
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
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        logger.info("Starting Memeai Bot...")
        bot = MemeaiBot(config_path=args.config)
        
        if args.mode == 'scan':
            # Single scan cycle
            logger.info("Running single scan cycle...")
            results = bot.run_scan_cycle(network=args.network)
            
            print("\n=== Scan Results ===")
            print(f"Opportunities found: {results['opportunities_found']}")
            print(f"Trades executed: {results['trades_executed']}")
            print(f"Position actions: {len(results['position_actions'])}")
            print("\nPortfolio Status:")
            print(f"  Active positions: {results['portfolio']['active_positions']}")
            print(f"  Total P&L: {results['portfolio']['portfolio']['total_pnl_percent']:.2f}%")
            
        elif args.mode == 'monitor':
            # Monitor existing positions
            logger.info("Monitoring positions...")
            actions = bot.monitor_positions()
            
            print(f"\n=== Position Monitoring ===")
            print(f"Actions taken: {len(actions)}")
            for action in actions:
                print(f"  {action['action']} {action['token']}: {action['reason']}")
            
            status = bot.get_portfolio_status()
            print(f"\nPortfolio value: {status['portfolio']['total_current_value']:.4f} ETH")
            print(f"Total P&L: {status['portfolio']['total_pnl_percent']:.2f}%")
            
        elif args.mode == 'continuous':
            # Continuous operation
            logger.info("Starting continuous operation...")
            print("\n=== Continuous Mode ===")
            print("Press Ctrl+C to stop")
            
            import time
            import schedule
            
            def job():
                logger.info("Running scheduled scan...")
                bot.run_scan_cycle(network=args.network)
            
            # Schedule scans every 5 minutes
            schedule.every(5).minutes.do(job)
            
            # Run immediately
            job()
            
            # Continuous loop
            while True:
                schedule.run_pending()
                time.sleep(1)
        
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
