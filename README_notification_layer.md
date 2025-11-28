# Notification Layer

The Notification Layer provides SMS and email notification capabilities for the AdsCompetitor system, enabling automatic delivery of generated ads to user lists via Twilio and SendGrid.

## Features

- **SMS Notifications**: Send SMS messages via Twilio
- **Email Notifications**: Send HTML and plain text emails via SendGrid
- **Bulk Operations**: Send notifications to multiple recipients concurrently
- **Error Handling**: Comprehensive error handling with retry logic
- **Status Tracking**: Track delivery status and provider responses
- **Configuration Management**: Environment-based configuration with validation

## Installation

1. Install the required dependencies:

```bash
pip install twilio>=8.0.0 sendgrid>=6.10.0 python-dotenv>=1.0.0
```

2. Set up environment variables (see [Environment Variables](#environment-variables))

## Quick Start

```python
from notification_layer import NotificationLayer
from notification_layer.models.notification_types import NotificationType

# Initialize the notification layer
notification_layer = NotificationLayer()

# Send an SMS
result = notification_layer.send_sms(
    to_phone="+1234567890",
    message="🚀 Your ad campaign is ready!"
)

# Send an email
result = notification_layer.send_email(
    to_email="customer@example.com",
    subject="New Ad Campaign",
    content="Your personalized ad campaign is now live!"
)

# Send to multiple users
user_list = [
    {"phone": "+1234567890", "name": "John Doe"},
    {"email": "jane@example.com", "name": "Jane Smith"}
]

# Send SMS to all users with phone numbers
sms_results = notification_layer.send_to_user_list(
    user_list=user_list,
    message_content="New campaign launched!",
    notification_type=NotificationType.SMS
)
```

## Environment Variables

Create a `.env` file with the following variables:

```bash
# Twilio SMS Configuration
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE_NUMBER=your_twilio_phone_number_here

# SendGrid Email Configuration
SENDGRID_API_KEY=your_sendgrid_api_key_here
SENDGRID_FROM_EMAIL=your_sendgrid_from_email_here
SENDGRID_FROM_NAME=AdsCompetitor

# Optional Settings
NOTIFICATION_ENABLED=true
NOTIFICATION_RETRY_ATTEMPTS=3
NOTIFICATION_TIMEOUT=30.0
NOTIFICATION_BATCH_SIZE=100
NOTIFICATION_RATE_LIMIT=60
NOTIFICATION_LOG_LEVEL=INFO
```

## API Reference

### NotificationLayer

Main class for sending notifications.

#### Methods

##### `send_sms(to_phone, message, **kwargs)`

Send an SMS notification.

**Parameters:**
- `to_phone` (str): Recipient phone number in E.164 format
- `message` (str): SMS message content (max 1600 characters)
- `**kwargs`: Additional SMS parameters (from_phone, media_urls, etc.)

**Returns:** `NotificationResult`

##### `send_email(to_email, subject, content, **kwargs)`

Send an email notification.

**Parameters:**
- `to_email` (str): Recipient email address
- `subject` (str): Email subject line
- `content` (str): Plain text email content
- `**kwargs`: Additional email parameters (html_content, cc_emails, attachments, etc.)

**Returns:** `NotificationResult`

##### `send_to_user_list(user_list, message_content, notification_type, **kwargs)`

Send notifications to a list of users.

**Parameters:**
- `user_list` (List[Dict]): List of user dictionaries with contact information
- `message_content` (str): Content to send
- `notification_type` (NotificationType): SMS or EMAIL
- `**kwargs`: Additional message parameters

**Returns:** `List[NotificationResult]`

##### `send_bulk_sms(messages, max_workers=4)`

Send multiple SMS messages concurrently.

**Parameters:**
- `messages` (List[Dict]): List of SMS message dictionaries
- `max_workers` (int): Maximum number of concurrent workers

**Returns:** `List[NotificationResult]`

##### `send_bulk_email(messages, max_workers=4)`

Send multiple email messages concurrently.

**Parameters:**
- `messages` (List[Dict]): List of email message dictionaries
- `max_workers` (int): Maximum number of concurrent workers

**Returns:** `List[NotificationResult]`

##### `get_provider_status()`

Get status information for all providers.

**Returns:** `Dict` with provider status information

### Models

#### SMSMessage

```python
SMSMessage(
    to_phone="+1234567890",
    message="Your message here",
    from_phone="+1987654321",  # Optional, uses Twilio number if not provided
    media_urls=["https://example.com/image.jpg"],  # Optional
    priority=Priority.NORMAL
)
```

#### EmailMessage

```python
EmailMessage(
    to_email="customer@example.com",
    subject="Your Subject",
    content="Plain text content",
    html_content="<h1>HTML Content</h1>",  # Optional
    cc_emails=["cc@example.com"],  # Optional
    bcc_emails=["bcc@example.com"],  # Optional
    attachments=[{"content": "base64data", "filename": "file.pdf"}],  # Optional
    priority=Priority.NORMAL
)
```

#### NotificationResult

```python
NotificationResult(
    success=True,
    message_id="msg_123",
    status=NotificationStatus.SENT,
    delivery_time=datetime.now(),
    provider_response={"twilio_sid": "SM123..."}
)
```

## Error Handling

The notification layer provides comprehensive error handling:

### Exception Types

- `NotificationError`: Base exception for all notification errors
- `ConfigurationError`: Configuration validation errors
- `ValidationError`: Input validation errors
- `SMSDeliveryError`: SMS-specific delivery errors
- `EmailDeliveryError`: Email-specific delivery errors
- `RateLimitError`: Rate limit exceeded errors
- `AuthenticationError`: Authentication failures

### Error Handling Example

```python
from notification_layer.exceptions import NotificationError, SMSDeliveryError

try:
    result = notification_layer.send_sms("+1234567890", "Test message")
    if not result.success:
        print(f"Delivery failed: {result.error_message}")
except SMSDeliveryError as e:
    print(f"SMS delivery error: {e}")
except NotificationError as e:
    print(f"General notification error: {e}")
```

## Configuration

### NotificationConfig

The `NotificationConfig` class manages all configuration settings:

```python
from notification_layer.config import NotificationConfig

config = NotificationConfig()
print(f"Twilio enabled: {config.is_twilio_enabled()}")
print(f"SendGrid enabled: {config.is_sendgrid_enabled()}")
```

### Provider Configuration

#### Twilio Configuration

```python
twilio_config = {
    "account_sid": "AC123...",
    "auth_token": "your_auth_token",
    "phone_number": "+1234567890",
    "enabled": True
}
```

#### SendGrid Configuration

```python
sendgrid_config = {
    "api_key": "SG.your_api_key",
    "from_email": "noreply@yourapp.com",
    "from_name": "Your App",
    "enabled": True
}
```

## Examples

### Sending Ads to User Lists

```python
# Generate ads using AI Generation Layer
from ai_generation_layer import AIGenerationLayer

ai_layer = AIGenerationLayer()
ads = ai_layer.generate_ads(
    competitor_data="competitor info",
    hashtags=["#marketing", "#ads"],
    zipcode="12345"
)

# Send ads to user list
user_list = [
    {"phone": "+1234567890", "name": "John", "business": "Restaurant"},
    {"email": "jane@example.com", "name": "Jane", "business": "Retail"}
]

notification_layer = NotificationLayer()

# Send SMS to phone users
sms_users = [u for u in user_list if "phone" in u]
if sms_users:
    for ad in ads:
        sms_message = f"🎯 New ad for {ad.headline}: {ad.ad_text}"
        results = notification_layer.send_to_user_list(
            user_list=sms_users,
            message_content=sms_message,
            notification_type=NotificationType.SMS
        )

# Send emails to email users
email_users = [u for u in user_list if "email" in u]
if email_users:
    for ad in ads:
        email_content = f"""
        <h2>{ad.headline}</h2>
        <p>{ad.ad_text}</p>
        <p>Hashtags: {', '.join(ad.hashtags)}</p>
        <p>CTA: {ad.cta}</p>
        """
        results = notification_layer.send_to_user_list(
            user_list=email_users,
            message_content=email_content,
            notification_type=NotificationType.EMAIL,
            subject=f"New Ad Campaign: {ad.headline}"
        )
```

### Bulk Operations

```python
# Prepare bulk SMS messages
sms_messages = [
    {"to_phone": "+1234567890", "message": "Ad 1 content"},
    {"to_phone": "+1234567891", "message": "Ad 2 content"},
    {"to_phone": "+1234567892", "message": "Ad 3 content"}
]

# Send all SMS messages concurrently
results = notification_layer.send_bulk_sms(sms_messages, max_workers=3)

# Check results
successful = [r for r in results if r.success]
failed = [r for r in results if not r.success]

print(f"Sent: {len(successful)}, Failed: {len(failed)}")
```

## Testing

Run the example to test the notification layer:

```bash
python examples/notification_example.py
```

Make sure to set up your environment variables before running the example.

## Troubleshooting

### Common Issues

1. **Authentication Errors**: Verify your API keys and credentials
2. **Rate Limiting**: Reduce concurrent workers or implement delays
3. **Invalid Phone Numbers**: Ensure phone numbers are in E.164 format
4. **Invalid Email Addresses**: Check email format validation

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Provider Status Check

```python
status = notification_layer.get_provider_status()
print(f"Providers available: {list(status['providers'].keys())}")
```

## Security Considerations

1. **API Keys**: Store API keys securely using environment variables
2. **Phone Numbers**: Validate phone numbers before sending
3. **Email Addresses**: Validate email addresses and implement opt-out mechanisms
4. **Rate Limiting**: Respect provider rate limits to avoid account suspension
5. **Content Filtering**: Implement content filtering for compliance

## Contributing

When contributing to the notification layer:

1. Follow the existing code structure
2. Add comprehensive error handling
3. Include unit tests for new features
4. Update documentation
5. Validate all inputs
6. Handle edge cases gracefully
