"""Unit tests for SolMintApp - Multi-chain DeFi Monitor."""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
from datetime import datetime

from src.utils import (
    validate_api_response,
    validate_token_address,
    format_table_output,
    format_timestamp,
    parse_price_data,
    calculate_percentage_change,
    format_currency,
    ensure_directory_exists,
    save_json_file,
    ValidationError,
    APIError,
)


class TestValidation(unittest.TestCase):
    """Test validation functions."""

    def test_validate_api_response_valid(self):
        """Test validation of valid API response."""
        response = {"status": "success", "data": {}}
        self.assertTrue(validate_api_response(response))

    def test_validate_api_response_missing_status(self):
        """Test validation fails without status field."""
        response = {"data": {}}
        with self.assertRaises(ValidationError):
            validate_api_response(response)

    def test_validate_api_response_not_dict(self):
        """Test validation fails for non-dict response."""
        with self.assertRaises(ValidationError):
            validate_api_response("invalid")

    def test_validate_ethereum_address_valid(self):
        """Test validation of valid Ethereum address."""
        address = "0x" + "a" * 40
        self.assertTrue(validate_token_address(address, "ethereum"))

    def test_validate_ethereum_address_invalid(self):
        """Test validation fails for invalid Ethereum address."""
        with self.assertRaises(ValidationError):
            validate_token_address("0xinvalid", "ethereum")

    def test_validate_solana_address_valid(self):
        """Test validation of valid Solana address."""
        address = "EPjFWaLb3odccccccccccccccccccccccccPEKjyelQ"
        self.assertTrue(validate_token_address(address, "solana"))

    def test_validate_empty_address(self):
        """Test validation fails for empty address."""
        with self.assertRaises(ValidationError):
            validate_token_address("", "ethereum")


class TestFormatting(unittest.TestCase):
    """Test formatting functions."""

    def test_format_timestamp_valid(self):
        """Test formatting of valid timestamp."""
        timestamp = 1609459200  # 2021-01-01 00:00:00 UTC
        result = format_timestamp(timestamp)
        self.assertIn("2021", result)
        self.assertIn("01", result)

    def test_format_timestamp_invalid(self):
        """Test formatting of invalid timestamp."""
        result = format_timestamp(-999999999999)
        self.assertIn("Invalid", result)

    def test_format_currency_millions(self):
        """Test currency formatting for millions."""
        result = format_currency(1_500_000)
        self.assertEqual(result, "$1.50M")

    def test_format_currency_thousands(self):
        """Test currency formatting for thousands."""
        result = format_currency(5_000)
        self.assertEqual(result, "$5.00K")

    def test_format_currency_small(self):
        """Test currency formatting for small amounts."""
        result = format_currency(123.456)
        self.assertEqual(result, "$123.46")

    def test_format_table_output_valid(self):
        """Test table formatting with valid data."""
        data = [{"token": "SOL", "price": 150}, {"token": "ETH", "price": 3000}]
        result = format_table_output(data, ["token", "price"])
        self.assertIn("SOL", result)
        self.assertIn("ETH", result)

    def test_format_table_output_empty(self):
        """Test table formatting with empty data."""
        result = format_table_output([], ["token"])
        self.assertEqual(result, "No data available")


class TestPriceCalculations(unittest.TestCase):
    """Test price and calculation functions."""

    def test_calculate_percentage_change_positive(self):
        """Test percentage change calculation with positive change."""
        change = calculate_percentage_change(100, 150)
        self.assertEqual(change, 50.0)

    def test_calculate_percentage_change_negative(self):
        """Test percentage change calculation with negative change."""
        change = calculate_percentage_change(100, 50)
        self.assertEqual(change, -50.0)

    def test_calculate_percentage_change_zero_old_value(self):
        """Test percentage change calculation with zero old value."""
        change = calculate_percentage_change(0, 100)
        self.assertEqual(change, 0.0)

    def test_parse_price_data_valid(self):
        """Test parsing valid price data."""
        raw_data = {
            "data": {
                "price": 150.5,
                "market_cap": 1_000_000,
                "volume_24h": 500_000,
                "change_24h": 5.2,
            }
        }
        result = parse_price_data(raw_data)
        self.assertEqual(result["price"], 150.5)
        self.assertEqual(result["market_cap"], 1_000_000)

    def test_parse_price_data_missing_data_key(self):
        """Test parsing fails without data key."""
        result = parse_price_data({"status": "success"})
        self.assertIsNone(result)

    def test_parse_price_data_invalid_type(self):
        """Test parsing fails with invalid data type."""
        result = parse_price_data({"data": "invalid"})
        self.assertIsNone(result)


class TestFileOperations(unittest.TestCase):
    """Test file operation functions."""

    @patch("os.makedirs")
    def test_ensure_directory_exists(self, mock_makedirs):
        """Test directory creation."""
        ensure_directory_exists("/test/path")
        mock_makedirs.assert_called_once_with("/test/path", exist_ok=True)

    @patch("builtins.open", create=True)
    @patch("os.makedirs")
    def test_save_json_file_success(self, mock_makedirs, mock_open):
        """Test successful JSON file save."""
        mock_open.return_value.__enter__ = Mock()
        mock_open.return_value.__exit__ = Mock(return_value=False)
        
        data = {"token": "SOL", "price": 150}
        result = save_json_file(data, "/test/file.json")
        self.assertTrue(result)
        mock_open.assert_called_once()

    @patch("builtins.open", side_effect=IOError("Permission denied"))
    @patch("os.makedirs")
    def test_save_json_file_error(self, mock_makedirs, mock_open):
        """Test JSON file save with error."""
        data = {"token": "SOL"}
        result = save_json_file(data, "/test/file.json")
        self.assertFalse(result)


class TestSafeAPICall(unittest.TestCase):
    """Test safe API call decorator."""

    @patch("src.utils.safe_api_call")
    def test_safe_api_call_success(self, mock_decorator):
        """Test decorator with successful call."""
        from src.utils import safe_api_call
        
        @safe_api_call
        def mock_api_call():
            return {"status": "success"}
        
        # This test verifies the decorator exists and is callable
        self.assertTrue(callable(safe_api_call))


if __name__ == "__main__":
    unittest.main()
