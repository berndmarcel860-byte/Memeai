"""
Logging configuration
"""

import sys
from loguru import logger
from typing import Dict, Any


def setup_logger(config: Dict[str, Any]) -> None:
    """
    Setup logging configuration
    
    Args:
        config: Logging configuration
    """
    # Remove default handler
    logger.remove()
    
    # Get config
    log_config = config.get('logging', {})
    level = log_config.get('level', 'INFO')
    log_format = log_config.get('format', 
        '<green>{time:YYYY-MM-DD HH:mm:ss}</green> | '
        '<level>{level: <8}</level> | '
        '<cyan>{name}</cyan>:<cyan>{function}</cyan> - '
        '<level>{message}</level>'
    )
    
    # Add console handler
    logger.add(
        sys.stderr,
        format=log_format,
        level=level,
        colorize=True
    )
    
    # Add file handler
    logger.add(
        'logs/memeai_{time:YYYY-MM-DD}.log',
        format=log_format,
        level=level,
        rotation='1 day',
        retention='7 days',
        compression='zip'
    )
    
    logger.info("Logger initialized")
