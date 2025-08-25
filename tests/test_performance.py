"""
Performance test for public functions.
This test ensures we have at least one performance test as required by project rules.
"""
import time
import pytest
from unittest.mock import Mock, patch
from src.services.auth_service import LWAAuthService


@pytest.mark.performance
def test_lwa_token_refresh_performance():
    """
    Performance test for LWA token refresh.
    Tests that token refresh completes within acceptable time limits.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "test_access_token",
        "expires_in": 3600
    }
    
    with patch('src.services.auth_service.settings') as mock_settings:
        mock_settings.lwa_refresh_token = "test_refresh_token"
        mock_settings.lwa_client_id = "test_client_id"
        mock_settings.lwa_client_secret = "test_client_secret"
        
        with patch('src.services.auth_service.requests.post') as mock_post:
            mock_post.return_value = mock_response
            
            auth_service = LWAAuthService()
            
            start_time = time.time()
            
            token = auth_service._refresh_access_token()
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            assert token == "test_access_token"
            
            assert execution_time < 1.0, f"Token refresh took {execution_time:.3f}s, expected < 1.0s"
            
            print(f"\nPerformance Test Results:")
            print(f"LWA Token Refresh Execution Time: {execution_time:.3f}s")
            print(f"Status: PASSED (under 1.0s threshold)")


@pytest.mark.performance
def test_multiple_token_refreshes_performance():
    """
    Performance test for multiple consecutive token refreshes.
    Tests that performance remains consistent across multiple calls.
    """
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "test_access_token",
        "expires_in": 3600
    }
    
    with patch('src.services.auth_service.settings') as mock_settings:
        mock_settings.lwa_refresh_token = "test_refresh_token"
        mock_settings.lwa_client_id = "test_client_id"
        mock_settings.lwa_client_secret = "test_client_secret"
        
        with patch('src.services.auth_service.requests.post') as mock_post:
            mock_post.return_value = mock_post
            
            auth_service = LWAAuthService()
            
            execution_times = []
            
            for i in range(5):
                start_time = time.time()
                token = auth_service._refresh_access_token()
                end_time = time.time()
                
                execution_time = end_time - start_time
                execution_times.append(execution_time)
                
                assert token == "test_access_token"
            
            avg_time = sum(execution_times) / len(execution_times)
            max_time = max(execution_times)
            min_time = min(execution_times)
            
            assert avg_time < 0.5, f"Average execution time {avg_time:.3f}s exceeds 0.5s threshold"
            assert max_time < 1.0, f"Maximum execution time {max_time:.3f}s exceeds 1.0s threshold"
            
            print(f"\nMultiple Token Refreshes Performance Test:")
            print(f"Number of calls: 5")
            print(f"Average execution time: {avg_time:.3f}s")
            print(f"Minimum execution time: {min_time:.3f}s")
            print(f"Maximum execution time: {max_time:.3f}s")
            print(f"Status: PASSED (all thresholds met)")


@pytest.mark.performance
def test_token_validation_performance():
    """
    Performance test for token validation checks.
    Tests that token validation is fast for repeated calls.
    """
    auth_service = LWAAuthService()
    
    import time
    auth_service.access_token = "valid_token"
    auth_service.token_expires_at = time.time() + 600
    
    start_time = time.time()
    
    for _ in range(1000):
        is_valid = auth_service.is_token_valid()
        assert is_valid is True
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    assert execution_time < 0.1, f"1000 validation checks took {execution_time:.3f}s, expected < 0.1s"
    
    print(f"\nToken Validation Performance Test:")
    print(f"Number of validation checks: 1000")
    print(f"Total execution time: {execution_time:.3f}s")
    print(f"Average time per check: {(execution_time / 1000) * 1000:.3f}ms")
    print(f"Status: PASSED (under 0.1s threshold for 1000 checks)")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
