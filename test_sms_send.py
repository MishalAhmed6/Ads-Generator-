"""Test SMS sending with Twilio."""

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
print("Testing SMS Sending with Twilio")
print("=" * 60)

try:
    from notification_layer import NotificationLayer
    from notification_layer.models.notification_types import NotificationType
    
    print("\n1. Initializing NotificationLayer...")
    notification_layer = NotificationLayer()
    print("   ✓ NotificationLayer initialized")
    
    print("\n2. Checking Twilio provider...")
    if NotificationType.SMS not in notification_layer.providers:
        print("   ✗ Twilio SMS provider not available!")
        print("   Check your TWILIO credentials in .env file")
        sys.exit(1)
    
    print("   ✓ Twilio SMS provider is available")
    
    # Get configuration
    twilio_config = notification_layer.config.get_twilio_config()
    print(f"   ✓ Twilio phone number: {twilio_config.get('phone_number')}")
    
    print("\n3. Preparing test SMS...")
    test_message = "🎯 Test SMS from AdsCompetitor\n\nThis is a test message to verify SMS sending is working correctly!"
    
    # Get phone number from command line or ask for it
    import sys
    phone_number = None
    
    if len(sys.argv) > 1:
        phone_number = sys.argv[1].strip()
    else:
        # Try to get from environment or ask
        try:
            print("\n" + "=" * 60)
            print("Enter phone number to test (E.164 format):")
            print("Example: +1234567890 (US)")
            print("Example: +447123456789 (UK)")
            print("=" * 60)
            phone_number = input("\nPhone number (or press Enter to skip): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n⚠ No phone number provided. Skipping actual SMS send.")
            print("   Usage: python test_sms_send.py +1234567890")
            print("   Or test from the web app.")
            sys.exit(0)
    
    if not phone_number:
        print("\n⚠ Skipping actual SMS send. SMS provider is configured correctly!")
        print("   Usage: python test_sms_send.py +1234567890")
        print("   Or test it from the web app now.")
        sys.exit(0)
    
    # Validate phone number format (basic check)
    if not phone_number.startswith('+'):
        print(f"\n⚠ Warning: Phone number should start with '+' (E.164 format)")
        print(f"   You entered: {phone_number}")
        confirm = input("   Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            print("   Cancelled.")
            sys.exit(0)
    
    print(f"\n4. Sending test SMS to {phone_number}...")
    print(f"   Message: {test_message[:50]}...")
    
    result = notification_layer.send_sms(
        to_phone=phone_number,
        message=test_message
    )
    
    print("\n" + "=" * 60)
    print("SMS Send Result")
    print("=" * 60)
    
    if result.success:
        print("\n✅ SUCCESS! SMS sent successfully!")
        print(f"   Message ID: {result.message_id}")
        print(f"   Status: {result.status.value}")
        if result.delivery_time:
            print(f"   Delivery time: {result.delivery_time}")
        print(f"\n   📱 Check your phone ({phone_number}) for the message!")
    else:
        print("\n❌ FAILED to send SMS")
        print(f"   Error: {result.error_message}")
        print(f"   Status: {result.status.value}")
        if result.provider_response:
            print(f"   Provider response: {result.provider_response}")
    
    print("\n" + "=" * 60)
    
except KeyboardInterrupt:
    print("\n\n⚠ Cancelled by user")
    sys.exit(0)
except Exception as e:
    import traceback
    print(f"\n✗ ERROR: {str(e)}")
    print("\nFull traceback:")
    print(traceback.format_exc())
    print("\n" + "=" * 60)
    sys.exit(1)

