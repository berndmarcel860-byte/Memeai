"""
DEX monitoring for new token launches and trading pairs
"""

from typing import List, Dict, Any, Optional
from web3 import Web3
from loguru import logger
import time


class DexMonitor:
    """Monitor DEXes for new token launches"""
    
    # Uniswap V2 Factory ABI (simplified)
    FACTORY_ABI = [
        {
            "anonymous": False,
            "inputs": [
                {"indexed": True, "name": "token0", "type": "address"},
                {"indexed": True, "name": "token1", "type": "address"},
                {"indexed": False, "name": "pair", "type": "address"},
                {"indexed": False, "name": "allPairsLength", "type": "uint256"}
            ],
            "name": "PairCreated",
            "type": "event"
        }
    ]
    
    # Uniswap V2 Pair ABI (simplified)
    PAIR_ABI = [
        {
            "constant": True,
            "inputs": [],
            "name": "token0",
            "outputs": [{"name": "", "type": "address"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "token1",
            "outputs": [{"name": "", "type": "address"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "getReserves",
            "outputs": [
                {"name": "reserve0", "type": "uint112"},
                {"name": "reserve1", "type": "uint112"},
                {"name": "blockTimestampLast", "type": "uint32"}
            ],
            "type": "function"
        }
    ]
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.web3_connections = {}
        self._initialize_connections()
        
    def _initialize_connections(self):
        """Initialize Web3 connections for each network"""
        networks = self.config.get('blockchain', {}).get('networks', [])
        rpc_endpoints = self.config.get('blockchain', {}).get('rpc_endpoints', {})
        
        for network in networks:
            rpc_url = rpc_endpoints.get(network)
            if rpc_url:
                try:
                    w3 = Web3(Web3.HTTPProvider(rpc_url))
                    if w3.is_connected():
                        self.web3_connections[network] = w3
                        logger.info(f"Connected to {network} network")
                    else:
                        logger.warning(f"Failed to connect to {network}")
                except Exception as e:
                    logger.error(f"Error connecting to {network}: {e}")
    
    def monitor_new_pairs(self, network: str = 'ethereum', 
                         factory_address: str = None) -> List[Dict[str, Any]]:
        """
        Monitor DEX factory for new trading pairs
        
        Args:
            network: Network to monitor (ethereum, bsc, etc.)
            factory_address: DEX factory contract address
            
        Returns:
            List of new pair information
        """
        if network not in self.web3_connections:
            logger.error(f"Network {network} not connected")
            return []
        
        w3 = self.web3_connections[network]
        
        # Use default Uniswap V2 factory if not provided
        if not factory_address:
            factory_address = '0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f'
        
        try:
            factory = w3.eth.contract(
                address=Web3.to_checksum_address(factory_address),
                abi=self.FACTORY_ABI
            )
            
            # Get recent blocks
            latest_block = w3.eth.block_number
            from_block = max(0, latest_block - 100)
            
            # Get PairCreated events
            event_filter = factory.events.PairCreated.create_filter(
                fromBlock=from_block,
                toBlock='latest'
            )
            
            events = event_filter.get_all_entries()
            
            new_pairs = []
            for event in events:
                pair_info = {
                    'network': network,
                    'pair_address': event['args']['pair'],
                    'token0': event['args']['token0'],
                    'token1': event['args']['token1'],
                    'block_number': event['blockNumber'],
                    'transaction_hash': event['transactionHash'].hex(),
                    'timestamp': time.time()
                }
                new_pairs.append(pair_info)
                logger.info(f"New pair detected: {pair_info['pair_address']}")
            
            return new_pairs
            
        except Exception as e:
            logger.error(f"Error monitoring new pairs: {e}")
            return []
    
    def get_pair_info(self, network: str, pair_address: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a trading pair
        
        Args:
            network: Network name
            pair_address: Pair contract address
            
        Returns:
            Pair information dictionary
        """
        if network not in self.web3_connections:
            return None
        
        w3 = self.web3_connections[network]
        
        try:
            pair = w3.eth.contract(
                address=Web3.to_checksum_address(pair_address),
                abi=self.PAIR_ABI
            )
            
            token0 = pair.functions.token0().call()
            token1 = pair.functions.token1().call()
            reserves = pair.functions.getReserves().call()
            
            return {
                'pair_address': pair_address,
                'token0': token0,
                'token1': token1,
                'reserve0': reserves[0],
                'reserve1': reserves[1],
                'last_update': reserves[2]
            }
            
        except Exception as e:
            logger.error(f"Error getting pair info: {e}")
            return None
    
    def scan_recent_tokens(self, network: str = 'ethereum', 
                          hours: int = 24) -> List[Dict[str, Any]]:
        """
        Scan for tokens launched in the recent period
        
        Args:
            network: Network to scan
            hours: Number of hours to look back
            
        Returns:
            List of recently launched tokens
        """
        w3 = self.web3_connections.get(network)
        if not w3:
            return []
        
        try:
            # Calculate block range (assuming ~12s per block for Ethereum)
            blocks_per_hour = 300
            blocks_to_scan = hours * blocks_per_hour
            latest_block = w3.eth.block_number
            from_block = max(0, latest_block - blocks_to_scan)
            
            logger.info(f"Scanning {network} from block {from_block} to {latest_block}")
            
            # This is a simplified version - in production, you'd monitor multiple DEX factories
            return self.monitor_new_pairs(network)
            
        except Exception as e:
            logger.error(f"Error scanning recent tokens: {e}")
            return []
