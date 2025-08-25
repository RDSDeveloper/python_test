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
    
    @patch('requests.get')
    @patch.object(SPAPIClient, 'get_access_token', return_value='test_token')
    def test_get_transactions_correct_endpoint_and_headers(self, mock_token, mock_get):
        """Test that we call the exact endpoint and headers from official documentation."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'payload': {'transactions': []}}
        mock_get.return_value = mock_response
        
        # Call the method
        self.client.get_transactions('2024-01-01T00:00:00Z', '2024-01-31T23:59:59Z')
        
        # Verify the exact endpoint from documentation
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        
        # Check URL contains correct endpoint
        self.assertIn('/finances/2024-06-19/transactions', call_args[0][0])
        
        # Check headers match documentation exactly
        headers = call_args[1]['headers']
        self.assertIn('Authorization', headers)
        self.assertIn('accept', headers)
        self.assertEqual(headers['accept'], 'application/json')
        
        # Check parameters are correctly named
        params = call_args[1]['params']
        self.assertIn('postedAfter', params)
        self.assertIn('postedBefore', params)
    
    @patch('requests.get')
    @patch.object(SPAPIClient, 'get_access_token', return_value='test_token')
    def test_get_transactions_with_optional_parameters(self, mock_token, mock_get):
        """Test that optional parameters are correctly passed."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'payload': {'transactions': []}}
        mock_get.return_value = mock_response
        
        # Call with all optional parameters
        self.client.get_transactions(
            '2024-01-01T00:00:00Z', 
            '2024-01-31T23:59:59Z',
            marketplace_id='ATVPDKIKX0DER',
            transaction_status='RELEASED',
            next_token='test_next_token'
        )
        
        # Verify parameters are correctly named
        call_args = mock_get.call_args
        params = call_args[1]['params']
        
        self.assertEqual(params['marketplaceId'], 'ATVPDKIKX0DER')
        self.assertEqual(params['transactionStatus'], 'RELEASED')
        self.assertEqual(params['nextToken'], 'test_next_token')
    
    @patch('requests.get')
    @patch.object(SPAPIClient, 'get_access_token', return_value='test_token')
    def test_rate_limiting_handling(self, mock_token, mock_get):
        """Test that rate limiting (429) is handled correctly."""
        # First call returns 429, second call succeeds
        mock_response_429 = Mock()
        mock_response_429.status_code = 429
        
        mock_response_200 = Mock()
        mock_response_200.status_code = 200
        mock_response_200.json.return_value = {'payload': {'transactions': []}}
        
        mock_get.side_effect = [mock_response_429, mock_response_200]
        
        with patch('time.sleep') as mock_sleep:
            result = self.client.get_transactions('2024-01-01T00:00:00Z', '2024-01-31T23:59:59Z')
            
            # Verify sleep was called for rate limiting
            mock_sleep.assert_called_with(2)
            # Verify we got successful result
            self.assertIsNotNone(result)
    
    @patch('requests.get')
    @patch.object(SPAPIClient, 'get_access_token', return_value='test_bearer_token')
    def test_authorization_bearer_header_sent(self, mock_token, mock_get):
        """Test that Authorization Bearer header is correctly sent."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'payload': {'transactions': []}}
        mock_get.return_value = mock_response
        
        # Call the method
        self.client.get_transactions('2024-01-01T00:00:00Z', '2024-01-31T23:59:59Z')
        
        # Verify Authorization header is sent with Bearer token
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        headers = call_args[1]['headers']
        
        # Check Authorization header exists and has correct format
        self.assertIn('Authorization', headers)
        self.assertEqual(headers['Authorization'], 'Bearer test_bearer_token')
        
        # Verify the token was retrieved
        mock_token.assert_called_once()


if __name__ == '__main__':
    unittest.main()
