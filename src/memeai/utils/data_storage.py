"""
Data storage and persistence
"""

import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger


class DataStorage:
    """Handle data persistence for bot operations"""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def save_token_data(self, token_address: str, data: Dict[str, Any]) -> bool:
        """
        Save token analysis data
        
        Args:
            token_address: Token address
            data: Token data to save
            
        Returns:
            Success status
        """
        try:
            filename = f"{self.data_dir}/token_{token_address}.json"
            
            # Add timestamp
            data['saved_at'] = datetime.now().isoformat()
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.debug(f"Saved token data: {token_address}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving token data: {e}")
            return False
    
    def load_token_data(self, token_address: str) -> Optional[Dict[str, Any]]:
        """
        Load token analysis data
        
        Args:
            token_address: Token address
            
        Returns:
            Token data or None
        """
        try:
            filename = f"{self.data_dir}/token_{token_address}.json"
            
            if not os.path.exists(filename):
                return None
            
            with open(filename, 'r') as f:
                data = json.load(f)
            
            return data
            
        except Exception as e:
            logger.error(f"Error loading token data: {e}")
            return None
    
    def save_trade_history(self, trades: List[Dict[str, Any]]) -> bool:
        """
        Save trade history
        
        Args:
            trades: List of trade records
            
        Returns:
            Success status
        """
        try:
            filename = f"{self.data_dir}/trade_history.json"
            
            with open(filename, 'w') as f:
                json.dump(trades, f, indent=2)
            
            logger.info(f"Saved {len(trades)} trades")
            return True
            
        except Exception as e:
            logger.error(f"Error saving trade history: {e}")
            return False
    
    def load_trade_history(self) -> List[Dict[str, Any]]:
        """
        Load trade history
        
        Returns:
            List of trade records
        """
        try:
            filename = f"{self.data_dir}/trade_history.json"
            
            if not os.path.exists(filename):
                return []
            
            with open(filename, 'r') as f:
                trades = json.load(f)
            
            return trades
            
        except Exception as e:
            logger.error(f"Error loading trade history: {e}")
            return []
    
    def save_opportunity_scan(self, scan_results: List[Dict[str, Any]]) -> bool:
        """
        Save opportunity scan results
        
        Args:
            scan_results: Scan results
            
        Returns:
            Success status
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{self.data_dir}/scan_{timestamp}.json"
            
            with open(filename, 'w') as f:
                json.dump(scan_results, f, indent=2)
            
            logger.info(f"Saved scan results: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving scan results: {e}")
            return False
    
    def cleanup_old_data(self, days: int = 7) -> None:
        """
        Clean up old data files
        
        Args:
            days: Number of days to keep
        """
        try:
            cutoff_time = datetime.now().timestamp() - (days * 86400)
            
            for filename in os.listdir(self.data_dir):
                filepath = os.path.join(self.data_dir, filename)
                
                if os.path.isfile(filepath):
                    file_time = os.path.getmtime(filepath)
                    
                    if file_time < cutoff_time:
                        os.remove(filepath)
                        logger.debug(f"Removed old file: {filename}")
            
        except Exception as e:
            logger.error(f"Error cleaning up data: {e}")
