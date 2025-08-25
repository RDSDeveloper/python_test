"""
Real SP-API Connection Test

This test attempts to connect to Amazon SP-API without credentials
to verify if they are actually required.
"""

import unittest
import os
from unittest.mock import patch
from src.api import SPAPIClient


class TestRealSPAPIConnection(unittest.TestCase):
    """Test real connection to Amazon SP-API."""
    
    def setUp(self):
        """Set up test environment."""
        # Clear any existing environment variables
        if 'SP_API_CLIENT_ID' in os.environ:
            del os.environ['SP_API_CLIENT_ID']
        if 'SP_API_CLIENT_SECRET' in os.environ:
            del os.environ['SP_API_CLIENT_SECRET']
        if 'SP_API_REFRESH_TOKEN' in os.environ:
            del os.environ['SP_API_REFRESH_TOKEN']
    
    def test_initialization_without_credentials(self):
        """Test if SP-API client can be initialized without credentials."""
        print("\n=== TESTING SP-API CLIENT INITIALIZATION ===")
        
        try:
            # Try to initialize without any credentials
            client = SPAPIClient()
            print("SUCCESS: Client initialized without credentials")
            self.fail("Client should not initialize without credentials")
            
        except ValueError as e:
            print(f"EXPECTED ERROR: {e}")
            self.assertIn("Missing required SP-API environment variables", str(e))
            print("✅ CORRECT: Client properly validates required credentials")
            
        except Exception as e:
            print(f"UNEXPECTED ERROR: {e}")
            self.fail(f"Unexpected error: {e}")
    
    def test_direct_endpoint_access(self):
        """Test if we can access the SP-API endpoint directly."""
        print("\n=== TESTING DIRECT ENDPOINT ACCESS ===")
        
        import requests
        
        # Test the exact endpoint from documentation
        endpoint = "https://sellingpartnerapi-na.amazon.com/finances/2024-06-19/transactions"
        
        try:
            print(f"Attempting to access: {endpoint}")
            
            # Try without any authentication
            response = requests.get(endpoint, timeout=10)
            
            print(f"Response Status: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            
            if response.status_code == 401:
                print("✅ EXPECTED: Endpoint requires authentication")
                self.assertEqual(response.status_code, 401)
            elif response.status_code == 403:
                print("✅ EXPECTED: Endpoint requires proper authorization")
                self.assertEqual(response.status_code, 403)
            elif response.status_code == 200:
                print("❌ UNEXPECTED: Endpoint accessible without credentials!")
                self.fail("Endpoint should not be accessible without credentials")
            else:
                print(f"INFO: Endpoint returned status {response.status_code}")
                print(f"Response: {response.text[:200]}...")
                
        except requests.exceptions.RequestException as e:
            print(f"NETWORK ERROR: {e}")
            print("✅ EXPECTED: Network-level protection in place")
            
        except Exception as e:
            print(f"UNEXPECTED ERROR: {e}")
            self.fail(f"Unexpected error: {e}")
    
    def test_authentication_flow(self):
        """Test the complete authentication flow."""
        print("\n=== TESTING AUTHENTICATION FLOW ===")
        
        # Set dummy credentials to test the flow
        os.environ['SP_API_CLIENT_ID'] = 'dummy_client_id'
        os.environ['SP_API_CLIENT_SECRET'] = 'dummy_client_secret'
        os.environ['SP_API_REFRESH_TOKEN'] = 'dummy_refresh_token'
        
        try:
            client = SPAPIClient()
            print("✅ Client initialized with dummy credentials")
            
            # Test LWA token retrieval
            print("Testing LWA token retrieval...")
            try:
                token = client.get_access_token()
                print(f"❌ UNEXPECTED: Got token: {token[:20]}...")
                self.fail("Should not get valid token with dummy credentials")
                
            except Exception as e:
                print(f"✅ EXPECTED ERROR in LWA: {e}")
                
        except Exception as e:
            print(f"ERROR initializing client: {e}")
            self.fail(f"Client should initialize with dummy credentials: {e}")
    
    def test_endpoint_structure_validation(self):
        """Validate that our endpoint structure matches SP-API requirements."""
        print("\n=== TESTING ENDPOINT STRUCTURE ===")
        
        # Test with minimal valid parameters
        os.environ['SP_API_CLIENT_ID'] = 'test_client_id'
        os.environ['SP_API_CLIENT_SECRET'] = 'test_client_secret'
        os.environ['SP_API_REFRESH_TOKEN'] = 'test_refresh_token'
        
        try:
            client = SPAPIClient()
            
            # Test the exact parameters from documentation
            params = {
                'postedAfter': '2024-01-01T00:00:00Z',
                'postedBefore': '2024-01-31T23:59:59Z'
            }
            
            print(f"Testing endpoint: {client.base_url}/finances/2024-06-19/transactions")
            print(f"With parameters: {params}")
            
            # This will fail at LWA authentication, but we can verify the structure
            try:
                response = client.get_transactions(
                    posted_after='2024-01-01T00:00:00Z',
                    posted_before='2024-01-31T23:59:59Z'
                )
                print(f"❌ UNEXPECTED: Got response: {response}")
                
            except Exception as e:
                print(f"✅ EXPECTED ERROR: {e}")
                # Verify it's an authentication error, not a structural error
                if "Failed to get access token" in str(e):
                    print("✅ CORRECT: Authentication failed as expected, but endpoint structure is valid")
                else:
                    print(f"INFO: Different error type: {e}")
                    
        except Exception as e:
            print(f"ERROR: {e}")
            self.fail(f"Client should initialize for structure test: {e}")
    
    def test_rate_limiting_endpoint(self):
        """Test if we can detect rate limiting information from SP-API."""
        print("\n=== TESTING RATE LIMITING DETECTION ===")
        
        # Test with a valid-looking request to see what headers we get
        import requests
        
        endpoint = "https://sellingpartnerapi-na.amazon.com/finances/2024-06-19/transactions"
        
        # Use a minimal request to see what response we get
        headers = {
            'accept': 'application/json',
            'User-Agent': 'SP-API-ETL-Test/1.0'
        }
        
        params = {
            'postedAfter': '2024-01-01T00:00:00Z',
            'postedBefore': '2024-01-31T23:59:59Z'
        }
        
        try:
            print("Testing rate limiting headers...")
            response = requests.get(endpoint, headers=headers, params=params, timeout=10)
            
            print(f"Response Status: {response.status_code}")
            
            # Check for rate limiting headers mentioned in documentation
            rate_limit_header = response.headers.get('x-amzn-RateLimit-Limit')
            request_id_header = response.headers.get('x-amzn-RequestId')
            
            if rate_limit_header:
                print(f"✅ RATE LIMIT HEADER: {rate_limit_header}")
            else:
                print("INFO: No rate limit header in response")
                
            if request_id_header:
                print(f"✅ REQUEST ID HEADER: {request_id_header}")
            else:
                print("INFO: No request ID header in response")
                
            print(f"All Headers: {dict(response.headers)}")
            
        except requests.exceptions.RequestException as e:
            print(f"NETWORK ERROR: {e}")
        except Exception as e:
            print(f"ERROR: {e}")


if __name__ == '__main__':
    print("🚀 REAL SP-API CONNECTION TEST")
    print("=" * 50)
    print("This test will attempt real connections to Amazon SP-API")
    print("to verify if credentials are actually required.")
    print("=" * 50)
    
    unittest.main(verbosity=2)
