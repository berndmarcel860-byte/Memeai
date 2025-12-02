"""
Smart contract security analysis
"""

from typing import Dict, Any, List
from web3 import Web3
from loguru import logger


class ContractAnalyzer:
    """Analyze smart contracts for security issues"""
    
    DANGEROUS_FUNCTIONS = [
        'selfdestruct',
        'delegatecall',
        'suicide',
        'mint',
        'burn',
        'blacklist',
        'pause'
    ]
    
    def __init__(self, web3_connections: Dict[str, Web3], config: Dict[str, Any]):
        self.web3_connections = web3_connections
        self.config = config.get('scam_detection', {})
    
    def analyze_contract(self, network: str, contract_address: str) -> Dict[str, Any]:
        """
        Perform comprehensive contract analysis
        
        Args:
            network: Network name
            contract_address: Contract address
            
        Returns:
            Analysis results
        """
        w3 = self.web3_connections.get(network)
        if not w3:
            return {'error': 'network_not_available'}
        
        try:
            address = Web3.to_checksum_address(contract_address)
            
            # Get contract bytecode
            code = w3.eth.get_code(address)
            
            if code == b'' or code == '0x':
                return {
                    'is_valid': False,
                    'error': 'no_contract_code'
                }
            
            # Analyze bytecode
            bytecode_analysis = self._analyze_bytecode(code)
            
            # Check if verified
            is_verified = self.config.get('check_source_code', False)
            
            # Calculate safety score
            safety_score = self._calculate_safety_score(bytecode_analysis)
            
            return {
                'is_valid': True,
                'has_code': True,
                'bytecode_size': len(code),
                'is_verified': is_verified,  # Would need API integration
                'safety_score': safety_score,
                'red_flags': bytecode_analysis.get('red_flags', []),
                'analysis': bytecode_analysis
            }
            
        except Exception as e:
            logger.error(f"Error analyzing contract: {e}")
            return {'error': str(e)}
    
    def _analyze_bytecode(self, bytecode: bytes) -> Dict[str, Any]:
        """Analyze contract bytecode for patterns"""
        code_hex = bytecode.hex() if isinstance(bytecode, bytes) else bytecode
        
        red_flags = []
        features = {
            'has_selfdestruct': False,
            'has_delegatecall': False,
            'complex_logic': len(code_hex) > 10000,
            'suspicious_opcodes': []
        }
        
        # Check for self-destruct (opcode: ff)
        if 'ff' in code_hex:
            features['has_selfdestruct'] = True
            red_flags.append('contains_selfdestruct')
        
        # Check for delegate call (opcode: f4)
        if 'f4' in code_hex:
            features['has_delegatecall'] = True
            red_flags.append('contains_delegatecall')
        
        return {
            'features': features,
            'red_flags': red_flags,
            'complexity': 'high' if features['complex_logic'] else 'normal'
        }
    
    def _calculate_safety_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate safety score from analysis"""
        score = 1.0
        
        red_flags = analysis.get('red_flags', [])
        
        # Deduct points for each red flag
        score -= len(red_flags) * 0.2
        
        # Deduct for complexity
        if analysis.get('complexity') == 'high':
            score -= 0.1
        
        return max(0.0, score)
    
    def check_proxy_pattern(self, network: str, contract_address: str) -> Dict[str, Any]:
        """
        Check if contract uses proxy pattern
        
        Args:
            network: Network name
            contract_address: Contract address
            
        Returns:
            Proxy detection results
        """
        # Proxy contracts can be upgraded, which is a risk
        return {
            'is_proxy': False,
            'implementation_address': None,
            'is_upgradeable': False,
            'note': 'Proxy detection requires storage slot analysis'
        }
    
    def check_hidden_mints(self, network: str, contract_address: str) -> Dict[str, Any]:
        """
        Check for hidden mint functions
        
        Args:
            network: Network name
            contract_address: Contract address
            
        Returns:
            Mint function analysis
        """
        return {
            'has_mint_function': False,
            'is_public': False,
            'access_control': None,
            'note': 'Requires ABI or source code analysis'
        }
    
    def verify_token_standards(self, network: str, 
                              token_address: str) -> Dict[str, Any]:
        """
        Verify token follows ERC-20/BEP-20 standards
        
        Args:
            network: Network name
            token_address: Token address
            
        Returns:
            Standard compliance results
        """
        w3 = self.web3_connections.get(network)
        if not w3:
            return {'compliant': False, 'error': 'network_not_available'}
        
        # Would check for required ERC-20 functions
        required_functions = [
            'totalSupply()',
            'balanceOf(address)',
            'transfer(address,uint256)',
            'approve(address,uint256)',
            'allowance(address,address)',
            'transferFrom(address,address,uint256)'
        ]
        
        return {
            'standard': 'ERC-20',
            'compliant': None,
            'missing_functions': [],
            'note': 'Requires ABI inspection'
        }
    
    def detect_malicious_code(self, source_code: str) -> Dict[str, Any]:
        """
        Analyze source code for malicious patterns
        
        Args:
            source_code: Contract source code
            
        Returns:
            Malicious code detection results
        """
        if not source_code:
            return {
                'has_malicious_code': None,
                'patterns': [],
                'note': 'No source code provided'
            }
        
        malicious_patterns = []
        
        # Check for dangerous functions
        for func in self.DANGEROUS_FUNCTIONS:
            if func in source_code.lower():
                malicious_patterns.append(f'contains_{func}')
        
        # Check for hardcoded addresses
        if '0x' in source_code:
            # Simple check - would be more sophisticated in production
            pass
        
        return {
            'has_malicious_code': len(malicious_patterns) > 0,
            'patterns': malicious_patterns,
            'risk_level': 'high' if len(malicious_patterns) > 2 else 'medium'
        }
