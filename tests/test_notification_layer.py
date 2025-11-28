"""
Tests for the Notification Layer.
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from notification_layer import NotificationLayer
from notification_layer.config import NotificationConfig
from notification_layer.models.message_models import SMSMessage, EmailMessage, NotificationResult
from notification_layer.models.notification_types import NotificationType, NotificationStatus
from notification_layer.exceptions import NotificationError, ConfigurationError, ValidationError


class TestNotificationConfig:
    """Test the NotificationConfig class."""
    
    def test_load_from_environment(self):
        """Test loading configuration from environment variables."""
        with patch.dict(os.environ, {
            'TWILIO_ACCOUNT_SID': 'test_sid',
            'TWILIO_AUTH_TOKEN': 'test_token',
            'TWILIO_PHONE_NUMBER': '+1234567890',
            'SENDGRID_API_KEY': 'test_api_key',
            'SENDGRID_FROM_EMAIL': 'test@example.com',
            'NOTIFICATION_ENABLED': 'true'
        }):
            config = NotificationConfig()
            assert config.is_twilio_enabled()
            assert config.is_sendgrid_enabled()
    
    def test_missing_twilio_config(self):
        """Test error when Twilio config is missing but enabled."""
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'true',
            'SENDGRID_ENABLED': 'false',
            'NOTIFICATION_ENABLED': 'true'
        }, clear=True):
            with pytest.raises(ConfigurationError):
                NotificationConfig()
    
    def test_missing_sendgrid_config(self):
        """Test error when SendGrid config is missing but enabled."""
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'false',
            'SENDGRID_ENABLED': 'true',
            'NOTIFICATION_ENABLED': 'true'
        }, clear=True):
            with pytest.raises(ConfigurationError):
                NotificationConfig()
    
    def test_notifications_disabled(self):
        """Test when notifications are disabled."""
        with patch.dict(os.environ, {
            'NOTIFICATION_ENABLED': 'false'
        }, clear=True):
            config = NotificationConfig()
            assert not config.is_twilio_enabled()
            assert not config.is_sendgrid_enabled()


class TestSMSMessage:
    """Test the SMSMessage model."""
    
    def test_valid_sms_message(self):
        """Test creating a valid SMS message."""
        sms = SMSMessage(
            to_phone="+1234567890",
            message="Test message"
        )
        sms.validate()  # Should not raise an exception
    
    def test_invalid_phone_number(self):
        """Test SMS message with invalid phone number."""
        sms = SMSMessage(
            to_phone="invalid-phone",
            message="Test message"
        )
        with pytest.raises(ValidationError):
            sms.validate()
    
    def test_empty_message(self):
        """Test SMS message with empty message."""
        sms = SMSMessage(
            to_phone="+1234567890",
            message=""
        )
        with pytest.raises(ValidationError):
            sms.validate()
    
    def test_message_too_long(self):
        """Test SMS message that's too long."""
        long_message = "x" * 1601
        sms = SMSMessage(
            to_phone="+1234567890",
            message=long_message
        )
        with pytest.raises(ValidationError):
            sms.validate()


class TestEmailMessage:
    """Test the EmailMessage model."""
    
    def test_valid_email_message(self):
        """Test creating a valid email message."""
        email = EmailMessage(
            to_email="test@example.com",
            subject="Test Subject",
            content="Test content"
        )
        email.validate()  # Should not raise an exception
    
    def test_invalid_email_address(self):
        """Test email message with invalid email address."""
        email = EmailMessage(
            to_email="invalid-email",
            subject="Test Subject",
            content="Test content"
        )
        with pytest.raises(ValidationError):
            email.validate()
    
    def test_empty_subject(self):
        """Test email message with empty subject."""
        email = EmailMessage(
            to_email="test@example.com",
            subject="",
            content="Test content"
        )
        with pytest.raises(ValidationError):
            email.validate()
    
    def test_no_content(self):
        """Test email message with no content."""
        email = EmailMessage(
            to_email="test@example.com",
            subject="Test Subject",
            content=""
        )
        with pytest.raises(ValidationError):
            email.validate()


class TestNotificationLayer:
    """Test the main NotificationLayer class."""
    
    @patch('notification_layer.core.notification_layer.TwilioSMSProvider')
    @patch('notification_layer.core.notification_layer.SendGridEmailProvider')
    def test_initialization_with_providers(self, mock_sendgrid, mock_twilio):
        """Test initialization with both providers."""
        mock_twilio.return_value = Mock()
        mock_sendgrid.return_value = Mock()
        
        with patch.dict(os.environ, {
            'TWILIO_ACCOUNT_SID': 'test_sid',
            'TWILIO_AUTH_TOKEN': 'test_token',
            'TWILIO_PHONE_NUMBER': '+1234567890',
            'SENDGRID_API_KEY': 'test_api_key',
            'SENDGRID_FROM_EMAIL': 'test@example.com',
            'NOTIFICATION_ENABLED': 'true'
        }):
            layer = NotificationLayer()
            assert NotificationType.SMS in layer.providers
            assert NotificationType.EMAIL in layer.providers
    
    def test_initialization_no_providers(self):
        """Test initialization with no providers enabled."""
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'false',
            'SENDGRID_ENABLED': 'false',
            'NOTIFICATION_ENABLED': 'false'
        }, clear=True):
            layer = NotificationLayer()
            assert len(layer.providers) == 0
    
    @patch('notification_layer.core.notification_layer.TwilioSMSProvider')
    def test_send_sms_success(self, mock_twilio_provider):
        """Test successful SMS sending."""
        mock_provider = Mock()
        mock_provider.send_notification.return_value = NotificationResult(
            success=True,
            message_id="test_msg_123",
            status=NotificationStatus.SENT,
            delivery_time=datetime.now()
        )
        mock_twilio_provider.return_value = mock_provider
        
        with patch.dict(os.environ, {
            'TWILIO_ACCOUNT_SID': 'test_sid',
            'TWILIO_AUTH_TOKEN': 'test_token',
            'TWILIO_PHONE_NUMBER': '+1234567890',
            'SENDGRID_ENABLED': 'false',
            'NOTIFICATION_ENABLED': 'true'
        }):
            layer = NotificationLayer()
            result = layer.send_sms("+1234567890", "Test message")
            
            assert result.success
            assert result.message_id == "test_msg_123"
            assert result.status == NotificationStatus.SENT
    
    @patch('notification_layer.core.notification_layer.SendGridEmailProvider')
    def test_send_email_success(self, mock_sendgrid_provider):
        """Test successful email sending."""
        mock_provider = Mock()
        mock_provider.send_notification.return_value = NotificationResult(
            success=True,
            message_id="test_email_123",
            status=NotificationStatus.SENT,
            delivery_time=datetime.now()
        )
        mock_sendgrid_provider.return_value = mock_provider
        
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'false',
            'SENDGRID_API_KEY': 'test_api_key',
            'SENDGRID_FROM_EMAIL': 'test@example.com',
            'NOTIFICATION_ENABLED': 'true'
        }):
            layer = NotificationLayer()
            result = layer.send_email("test@example.com", "Test Subject", "Test content")
            
            assert result.success
            assert result.message_id == "test_email_123"
            assert result.status == NotificationStatus.SENT
    
    def test_send_sms_no_provider(self):
        """Test sending SMS when no SMS provider is available."""
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'false',
            'SENDGRID_ENABLED': 'false',
            'NOTIFICATION_ENABLED': 'true'
        }, clear=True):
            layer = NotificationLayer()
            
            with pytest.raises(NotificationError, match="SMS provider not available"):
                layer.send_sms("+1234567890", "Test message")
    
    def test_send_email_no_provider(self):
        """Test sending email when no email provider is available."""
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'false',
            'SENDGRID_ENABLED': 'false',
            'NOTIFICATION_ENABLED': 'true'
        }, clear=True):
            layer = NotificationLayer()
            
            with pytest.raises(NotificationError, match="Email provider not available"):
                layer.send_email("test@example.com", "Test Subject", "Test content")
    
    @patch('notification_layer.core.notification_layer.TwilioSMSProvider')
    def test_send_to_user_list_sms(self, mock_twilio_provider):
        """Test sending to user list via SMS."""
        mock_provider = Mock()
        mock_provider.send_notification.return_value = NotificationResult(
            success=True,
            message_id="test_msg_123",
            status=NotificationStatus.SENT,
            delivery_time=datetime.now()
        )
        mock_twilio_provider.return_value = mock_provider
        
        user_list = [
            {"phone": "+1234567890", "name": "John"},
            {"phone": "+1234567891", "name": "Jane"}
        ]
        
        with patch.dict(os.environ, {
            'TWILIO_ACCOUNT_SID': 'test_sid',
            'TWILIO_AUTH_TOKEN': 'test_token',
            'TWILIO_PHONE_NUMBER': '+1234567890',
            'SENDGRID_ENABLED': 'false',
            'NOTIFICATION_ENABLED': 'true'
        }):
            layer = NotificationLayer()
            results = layer.send_to_user_list(
                user_list=user_list,
                message_content="Test message",
                notification_type=NotificationType.SMS
            )
            
            assert len(results) == 2
            assert all(result.success for result in results)
    
    @patch('notification_layer.core.notification_layer.SendGridEmailProvider')
    def test_send_to_user_list_email(self, mock_sendgrid_provider):
        """Test sending to user list via email."""
        mock_provider = Mock()
        mock_provider.send_notification.return_value = NotificationResult(
            success=True,
            message_id="test_email_123",
            status=NotificationStatus.SENT,
            delivery_time=datetime.now()
        )
        mock_sendgrid_provider.return_value = mock_provider
        
        user_list = [
            {"email": "john@example.com", "name": "John"},
            {"email": "jane@example.com", "name": "Jane"}
        ]
        
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'false',
            'SENDGRID_API_KEY': 'test_api_key',
            'SENDGRID_FROM_EMAIL': 'test@example.com',
            'NOTIFICATION_ENABLED': 'true'
        }):
            layer = NotificationLayer()
            results = layer.send_to_user_list(
                user_list=user_list,
                message_content="Test content",
                notification_type=NotificationType.EMAIL,
                subject="Test Subject"
            )
            
            assert len(results) == 2
            assert all(result.success for result in results)
    
    def test_get_provider_status(self):
        """Test getting provider status."""
        with patch.dict(os.environ, {
            'TWILIO_ENABLED': 'false',
            'SENDGRID_ENABLED': 'false',
            'NOTIFICATION_ENABLED': 'false'
        }, clear=True):
            layer = NotificationLayer()
            status = layer.get_provider_status()
            
            assert 'providers' in status
            assert 'overall_enabled' in status
            assert status['overall_enabled'] is False


class TestNotificationResult:
    """Test the NotificationResult model."""
    
    def test_success_result(self):
        """Test creating a successful result."""
        result = NotificationResult(
            success=True,
            message_id="test_123",
            status=NotificationStatus.SENT,
            delivery_time=datetime.now()
        )
        
        assert result.success
        assert result.message_id == "test_123"
        assert result.status == NotificationStatus.SENT
        assert result.error_message is None
    
    def test_failure_result(self):
        """Test creating a failed result."""
        result = NotificationResult(
            success=False,
            status=NotificationStatus.FAILED,
            error_message="Test error"
        )
        
        assert not result.success
        assert result.status == NotificationStatus.FAILED
        assert result.error_message == "Test error"
        assert result.message_id is None
    
    def test_to_dict(self):
        """Test converting result to dictionary."""
        result = NotificationResult(
            success=True,
            message_id="test_123",
            status=NotificationStatus.SENT,
            delivery_time=datetime(2023, 1, 1, 12, 0, 0)
        )
        
        result_dict = result.to_dict()
        
        assert result_dict['success'] is True
        assert result_dict['message_id'] == "test_123"
        assert result_dict['status'] == "sent"
        assert result_dict['delivery_time'] == "2023-01-01T12:00:00"


if __name__ == "__main__":
    pytest.main([__file__])
