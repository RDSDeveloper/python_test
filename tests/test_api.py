"""
Unit tests for SP-API client functionality.

Tests authentication, API calls, and error handling.
"""

import unittest
from unittest.mock import Mock, patch
from src.api import SPAPIClient


class TestSPAPIClient(unittest.TestCase):
    """Test cases for SP-API client."""
    
    def setUp(self):
        """Set up test environment."""
        with patch.dict('os.environ', {
            'SP_API_CLIENT_ID': 'test_client_id',
            'SP_API_CLIENT_SECRET': 'test_client_secret',
            'SP_API_REFRESH_TOKEN': 'test_refresh_token'
        }):
            self.client = SPAPIClient()
    
    def test_initialization(self):
        """Test client initialization."""
        self.assertEqual(self.client.client_id, 'test_client_id')
        self.assertEqual(self.client.client_secret, 'test_client_secret')
        self.assertEqual(self.client.refresh_token, 'test_refresh_token')
        self.assertEqual(self.client.base_url, 'https://sellingpartnerapi-na.amazon.com')
    
    def test_missing_environment_variables(self):
        """Test initialization with missing environment variables."""
        with patch.dict('os.environ', {}, clear=True):
            with self.assertRaises(ValueError):
                SPAPIClient()
    
    @patch('requests.post')
    def test_get_access_token_success(self, mock_post):
        """Test successful access token retrieval."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'access_token': 'test_token'}
        mock_post.return_value = mock_response
        
        token = self.client.get_access_token()
        self.assertEqual(token, 'test_token')
    
    @patch('requests.post')
    def test_get_access_token_failure(self, mock_post):
        """Test failed access token retrieval."""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_post.return_value = mock_response
        
        with self.assertRaises(Exception):
            self.client.get_access_token()


if __name__ == '__main__':
    unittest.main()
