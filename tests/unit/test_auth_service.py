"""
Unit tests for LWA authentication service.
"""
import pytest
from unittest.mock import Mock, patch
from src.services.auth_service import LWAAuthService


class TestLWAAuthService:
    """Test cases for LWAAuthService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.auth_service = LWAAuthService()
        self.auth_service.access_token = None
        self.auth_service.token_expires_at = None
    
    @patch('src.services.auth_service.requests.post')
    def test_successful_token_refresh(self, mock_post):
        """Test successful LWA token refresh."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "access_token": "test_access_token",
            "expires_in": 3600
        }
        mock_post.return_value = mock_response
        
        with patch('src.services.auth_service.settings') as mock_settings:
            mock_settings.lwa_refresh_token = "test_refresh_token"
            mock_settings.lwa_client_id = "test_client_id"
            mock_settings.lwa_client_secret = "test_client_secret"
            
            token = self.auth_service._refresh_access_token()
            
            assert token == "test_access_token"
            assert self.auth_service.access_token == "test_access_token"
            assert self.auth_service.token_expires_at is not None
            
            mock_post.assert_called_once()
            call_args = mock_post.call_args
            assert call_args[1]['timeout'] == 30
    
    @patch('src.services.auth_service.requests.post')
    def test_failed_token_refresh(self, mock_post):
        """Test failed LWA token refresh."""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request"
        mock_post.return_value = mock_response
        
        with patch('src.services.auth_service.settings') as mock_settings:
            mock_settings.lwa_refresh_token = "test_refresh_token"
            mock_settings.lwa_client_id = "test_client_id"
            mock_settings.lwa_client_secret = "test_client_secret"
            
            with pytest.raises(Exception, match="LWA token refresh failed: 400"):
                self.auth_service._refresh_access_token()
    
    @patch('src.services.auth_service.settings')
    def test_network_error_during_refresh(self, mock_post):
        """Test network error during token refresh."""
        mock_post.side_effect = Exception("Network error")
        
        with patch('src.services.auth_service.settings') as mock_settings:
            mock_settings.lwa_refresh_token = "test_refresh_token"
            mock_settings.lwa_client_id = "test_client_id"
            mock_settings.lwa_client_secret = "test_client_secret"
            
            with pytest.raises(Exception, match="Network error during LWA token refresh"):
                self.auth_service._refresh_access_token()
    
    def test_token_validation_with_valid_token(self):
        """Test token validation with valid token."""
        import time
        self.auth_service.access_token = "valid_token"
        self.auth_service.token_expires_at = time.time() + 600
        
        assert self.auth_service.is_token_valid() is True
    
    def test_token_validation_with_expired_token(self):
        """Test token validation with expired token."""
        import time
        self.auth_service.access_token = "expired_token"
        self.auth_service.token_expires_at = time.time() - 600
        
        assert self.auth_service.is_token_valid() is False
    
    def test_token_validation_with_no_token(self):
        """Test token validation with no token."""
        assert self.auth_service.is_token_valid() is False
    
    def test_clear_token(self):
        """Test clearing token."""
        self.auth_service.access_token = "test_token"
        self.auth_service.token_expires_at = 1234567890
        
        self.auth_service.clear_token()
        
        assert self.auth_service.access_token is None
        assert self.auth_service.token_expires_at is None
    
    @patch('src.services.auth_service.time.time')
    def test_get_access_token_with_valid_token(self, mock_time):
        """Test getting access token when current token is valid."""
        mock_time.return_value = 1000
        
        self.auth_service.access_token = "valid_token"
        self.auth_service.token_expires_at = 1300
        
        token = self.auth_service.get_access_token()
        
        assert token == "valid_token"
    
    @patch('src.services.auth_service.time.time')
    @patch.object(LWAAuthService, '_refresh_access_token')
    def test_get_access_token_with_expired_token(self, mock_refresh, mock_time):
        """Test getting access token when current token is expired."""
        mock_time.return_value = 1000
        
        self.auth_service.access_token = "expired_token"
        self.auth_service.token_expires_at = 1200
        
        mock_refresh.return_value = "new_token"
        
        token = self.auth_service.get_access_token()
        
        assert token == "new_token"
        mock_refresh.assert_called_once()
