"""Test NotificationLayer initialization."""

import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# Load .env file
try:
    from dotenv import load_dotenv
    env_path = Path('.env')
    if env_path.exists():
        load_dotenv(env_path)
        print("✓ Loaded .env file\n")
    else:
        print("✗ .env file not found\n")
except ImportError:
    print("⚠ python-dotenv not installed\n")

print("=" * 60)
print("Testing NotificationLayer Initialization")
print("=" * 60)

try:
    from notification_layer import NotificationLayer
    from notification_layer.models.notification_types import NotificationType
    
    print("\n1. Importing NotificationLayer...")
    print("   ✓ Successfully imported")
    
    print("\n2. Initializing NotificationLayer...")
    notification_layer = NotificationLayer()
    print("   ✓ Successfully initialized")
    
    print("\n3. Checking available providers...")
    providers = list(notification_layer.providers.keys())
    if providers:
        print(f"   ✓ Available providers: {[p.value for p in providers]}")
    else:
        print("   ⚠ No providers available")
    
    print("\n4. Testing Twilio SMS provider...")
    if NotificationType.SMS in notification_layer.providers:
        print("   ✓ Twilio SMS provider is available")
        
        # Test configuration
        twilio_config = notification_layer.config.get_twilio_config()
        if twilio_config.get('enabled'):
            print(f"   ✓ Twilio is enabled")
            print(f"   ✓ Phone number: {twilio_config.get('phone_number', 'N/A')}")
            print(f"   ✓ Account SID: {twilio_config.get('account_sid', 'N/A')[:10]}...")
        else:
            print("   ✗ Twilio is disabled")
    else:
        print("   ✗ Twilio SMS provider is NOT available")
        print("   Check if TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER are set")
    
    print("\n5. Testing SendGrid Email provider...")
    if NotificationType.EMAIL in notification_layer.providers:
        print("   ✓ SendGrid Email provider is available")
        
        sendgrid_config = notification_layer.config.get_sendgrid_config()
        if sendgrid_config.get('enabled'):
            print(f"   ✓ SendGrid is enabled")
            print(f"   ✓ From email: {sendgrid_config.get('from_email', 'N/A')}")
        else:
            print("   ✗ SendGrid is disabled")
    else:
        print("   ⚠ SendGrid Email provider is NOT available")
        print("   (This is OK if you only need SMS)")
    
    print("\n" + "=" * 60)
    print("✅ NotificationLayer is working correctly!")
    print("=" * 60)
    
    if NotificationType.SMS in notification_layer.providers:
        print("\nYou can now send SMS messages using Twilio!")
    else:
        print("\n⚠ SMS is not available. Check your Twilio credentials in .env")
    
except Exception as e:
    import traceback
    print(f"\n✗ ERROR: {str(e)}")
    print("\nFull traceback:")
    print(traceback.format_exc())
    print("\n" + "=" * 60)
    sys.exit(1)

