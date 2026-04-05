"""Utility functions for SolMintApp - Multi-chain DeFi Monitor."""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from functools import wraps
import requests
from requests.exceptions import RequestException, Timeout, ConnectionError


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class APIError(Exception):
    """Custom exception for API errors."""
    pass


def validate_api_response(response: Dict[str, Any]) -> bool:
    """Validate API response structure and content.

    Args:
        response: API response dictionary

    Returns:
        True if response is valid

    Raises:
        ValidationError: If response is invalid
    """
    if not isinstance(response, dict):
        raise ValidationError("Response must be a dictionary")
    if "status" not in response:
        raise ValidationError("Response missing status field")
    return True


def validate_token_address(address: str, chain: str) -> bool:
    """Validate token address format for specific chain.

    Args:
        address: Token address
        chain: Blockchain network name

    Returns:
        True if address is valid

    Raises:
        ValidationError: If address format is invalid
    """
    if not address or not isinstance(address, str):
        raise ValidationError("Address must be a non-empty string")
    
    if chain.lower() in ["ethereum", "polygon", "arbitrum"]:
        if not address.startswith("0x") or len(address) != 42:
            raise ValidationError(f"Invalid EVM address format: {address}")
    elif chain.lower() == "solana":
        if len(address) < 32 or len(address) > 44:
            raise ValidationError(f"Invalid Solana address format: {address}")
    
    return True


def format_table_output(data: List[Dict[str, Any]], headers: List[str]) -> str:
    """Format data as readable table string.

    Args:
        data: List of dictionaries containing row data
        headers: List of header names

    Returns:
        Formatted table as string
    """
    if not data:
        return "No data available"
    
    from tabulate import tabulate
    return tabulate(data, headers=headers, tablefmt="grid", showindex=True)


def format_timestamp(timestamp: int) -> str:
    """Convert Unix timestamp to readable format.

    Args:
        timestamp: Unix timestamp in seconds

    Returns:
        Formatted datetime string
    """
    try:
        return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, OSError) as e:
        return f"Invalid timestamp: {e}"


def safe_api_call(func):
    """Decorator for safe API calls with error handling.

    Args:
        func: Function to decorate

    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Timeout:
            raise APIError(f"Request timeout in {func.__name__}")
        except ConnectionError:
            raise APIError(f"Connection error in {func.__name__}")
        except RequestException as e:
            raise APIError(f"Request failed in {func.__name__}: {str(e)}")
        except Exception as e:
            raise APIError(f"Unexpected error in {func.__name__}: {str(e)}")
    return wrapper


def parse_price_data(raw_data: Dict[str, Any]) -> Optional[Dict[str, float]]:
    """Parse price data from API response.

    Args:
        raw_data: Raw API response data

    Returns:
        Dictionary with parsed price data or None
    """
    try:
        if "data" not in raw_data:
            return None
        
        data = raw_data["data"]
        return {
            "price": float(data.get("price", 0)),
            "market_cap": float(data.get("market_cap", 0)),
            "volume_24h": float(data.get("volume_24h", 0)),
            "change_24h": float(data.get("change_24h", 0)),
        }
    except (KeyError, ValueError, TypeError):
        return None


def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values.

    Args:
        old_value: Previous value
        new_value: Current value

    Returns:
        Percentage change
    """
    if old_value == 0:
        return 0.0
    return ((new_value - old_value) / old_value) * 100


def format_currency(amount: float, decimals: int = 2) -> str:
    """Format amount as currency string.

    Args:
        amount: Amount to format
        decimals: Number of decimal places

    Returns:
        Formatted currency string
    """
    if amount >= 1_000_000:
        return f"${amount/1_000_000:.{decimals}f}M"
    elif amount >= 1_000:
        return f"${amount/1_000:.{decimals}f}K"
    return f"${amount:.{decimals}f}"


def ensure_directory_exists(path: str) -> None:
    """Ensure directory exists, create if necessary.

    Args:
        path: Directory path
    """
    os.makedirs(path, exist_ok=True)


def save_json_file(data: Dict[str, Any], filepath: str) -> bool:
    """Save data to JSON file safely.

    Args:
        data: Data to save
        filepath: File path

    Returns:
        True if successful
    """
    try:
        ensure_directory_exists(os.path.dirname(filepath))
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return True
    except IOError as e:
        print(f"Error saving file {filepath}: {e}")
        return False
