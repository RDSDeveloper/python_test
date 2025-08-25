"""
AWS role assumption service for SP-API.
Handles role assumption if ROLE_ARN is provided in configuration.
"""
from typing import Optional, Dict, Any
from structlog import get_logger

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from src.config.settings import settings

logger = get_logger(__name__)


class RoleService:
    """Service for AWS role assumption."""
    
    def __init__(self):
        self.role_arn = settings.role_arn
        self.assumed_credentials: Optional[Dict[str, Any]] = None
        self.credentials_expiry: Optional[str] = None
        
    def assume_role(self) -> Optional[Dict[str, Any]]:
        """
        Assume the configured AWS role if ROLE_ARN is provided.
        
        Returns:
            Dict with assumed credentials or None if no role configured
            
        Raises:
            Exception: If role assumption fails
        """
        if not self.role_arn:
            logger.debug("No ROLE_ARN configured, skipping role assumption")
            return None
            
        try:
            logger.info("Assuming AWS role", role_arn=self.role_arn)
            
            # Create STS client
            sts_client = boto3.client(
                'sts',
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=settings.sp_api_region
            )
            
            # Assume role
            response = sts_client.assume_role(
                RoleArn=self.role_arn,
                RoleSessionName='SP-API-ETL-Session',
                DurationSeconds=3600  # 1 hour
            )
            
            # Extract credentials
            credentials = response['Credentials']
            self.assumed_credentials = {
                'access_key_id': credentials['AccessKeyId'],
                'secret_access_key': credentials['SecretAccessKey'],
                'session_token': credentials['SessionToken'],
                'expiry': credentials['Expiration'].isoformat()
            }
            self.credentials_expiry = credentials['Expiration'].isoformat()
            
            logger.info(
                "Successfully assumed AWS role",
                role_arn=self.role_arn,
                expiry=self.credentials_expiry
            )
            
            return self.assumed_credentials
            
        except NoCredentialsError as e:
            logger.error("No AWS credentials found for role assumption", error=str(e))
            raise Exception("No AWS credentials available for role assumption")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(
                "Failed to assume AWS role",
                error_code=error_code,
                error_message=error_message,
                role_arn=self.role_arn
            )
            raise Exception(f"Role assumption failed: {error_code} - {error_message}")
        except Exception as e:
            logger.error("Unexpected error during role assumption", error=str(e))
            raise Exception(f"Role assumption failed: {e}")
    
    def get_current_credentials(self) -> Dict[str, str]:
        """
        Get current AWS credentials (either assumed or original).
        
        Returns:
            Dict with current credentials
        """
        if self.assumed_credentials and self._are_credentials_valid():
            return {
                'access_key_id': self.assumed_credentials['access_key_id'],
                'secret_access_key': self.assumed_credentials['secret_access_key'],
                'session_token': self.assumed_credentials['session_token']
            }
        else:
            # Return original credentials
            return {
                'access_key_id': settings.aws_access_key_id,
                'secret_access_key': settings.aws_secret_access_key
            }
    
    def _are_credentials_valid(self) -> bool:
        """
        Check if assumed credentials are still valid.
        
        Returns:
            True if credentials are valid, False otherwise
        """
        if not self.assumed_credentials or not self.credentials_expiry:
            return False
            
        try:
            from datetime import datetime, timezone
            expiry = datetime.fromisoformat(self.credentials_expiry.replace('Z', '+00:00'))
            current_time = datetime.now(timezone.utc)
            
            # Consider credentials valid if they expire in more than 5 minutes
            return (expiry - current_time).total_seconds() > 300
            
        except Exception as e:
            logger.warning("Error checking credentials expiry", error=str(e))
            return False
    
    def refresh_credentials_if_needed(self) -> None:
        """
        Refresh assumed credentials if they're about to expire.
        """
        if self.role_arn and not self._are_credentials_valid():
            logger.info("Assumed credentials expired or expiring soon, refreshing...")
            self.assume_role()
    
    def get_role_info(self) -> Dict[str, Any]:
        """
        Get information about the configured role (for debugging).
        
        Returns:
            Dict with role information
        """
        info = {
            'role_arn': self.role_arn,
            'has_assumed_credentials': self.assumed_credentials is not None,
            'credentials_expiry': self.credentials_expiry,
            'credentials_valid': self._are_credentials_valid()
        }
        
        if self.assumed_credentials:
            info['assumed_access_key_id'] = self.assumed_credentials['access_key_id']
            
        return info


role_service = RoleService()
