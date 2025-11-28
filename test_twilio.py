"""
Test script for Twilio SMS integration.
Run this to test your Twilio configuration and SMS sending.
"""

import os
import sys
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent))

from notification_layer import NotificationLayer
from notification_layer.exceptions import NotificationError, AuthenticationError, SMSDeliveryError


def test_twilio_configuration():
    """Test Twilio configuration and connection."""
    print("🔧 Testing Twilio Configuration")
    print("=" * 40)
    
    # Check environment variables
    required_vars = [
        "TWILIO_ACCOUNT_SID",
        "TWILIO_AUTH_TOKEN", 
        "TWILIO_PHONE_NUMBER"
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
        else:
            # Mask sensitive values
            if "TOKEN" in var:
                masked_value = value[:8] + "*" * (len(value) - 8)
            else:
                masked_value = value
            print(f"✓ {var}: {masked_value}")
    
    if missing_vars:
        print(f"\n❌ Missing environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print(f"\n💡 Set these variables in your .env file or environment")
        return False
    
    print(f"\n✅ All required environment variables are set!")
    return True


def test_twilio_connection():
    """Test connection to Twilio API."""
    print("\n🔌 Testing Twilio API Connection")
    print("=" * 40)
    
    try:
        # Initialize notification layer
        notification_layer = NotificationLayer()
        
        # Check provider status
        status = notification_layer.get_provider_status()
        
        if "sms" in status["providers"]:
            sms_provider = status["providers"]["sms"]
            print(f"✓ SMS Provider: {sms_provider['name']}")
            print(f"✓ Provider enabled: {sms_provider['enabled']}")
            
            if "balance" in sms_provider and sms_provider["balance"] is not None:
                print(f"✓ Account balance: ${sms_provider['balance']:.2f}")
            else:
                print("⚠️  Could not retrieve account balance")
                
            return True
        else:
            print("❌ SMS provider not available")
            return False
            
    except AuthenticationError as e:
        print(f"❌ Authentication failed: {e}")
        print("💡 Check your TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False


def test_sms_sending():
    """Test sending an SMS message."""
    print("\n📱 Testing SMS Sending")
    print("=" * 40)
    
    # Get test phone number from user
    test_phone = input("Enter test phone number (with country code, e.g., +1234567890): ").strip()
    
    if not test_phone:
        print("❌ No phone number provided")
        return False
    
    test_message = "🧪 Test message from AdsCompetitor Notification Layer! This is a test SMS."
    
    try:
        notification_layer = NotificationLayer()
        
        print(f"📤 Sending SMS to: {test_phone}")
        print(f"📝 Message: {test_message}")
        
        result = notification_layer.send_sms(
            to_phone=test_phone,
            message=test_message
        )
        
        if result.success:
            print(f"\n✅ SMS sent successfully!")
            print(f"   📋 Message ID: {result.message_id}")
            print(f"   📊 Status: {result.status.value}")
            print(f"   ⏰ Delivery time: {result.delivery_time}")
            
            if result.provider_response:
                print(f"   🔍 Provider response:")
                for key, value in result.provider_response.items():
                    print(f"      - {key}: {value}")
            
            return True
        else:
            print(f"\n❌ SMS failed: {result.error_message}")
            if result.provider_response:
                print(f"   🔍 Provider response: {result.provider_response}")
            return False
            
    except SMSDeliveryError as e:
        print(f"❌ SMS delivery error: {e}")
        return False
    except NotificationError as e:
        print(f"❌ Notification error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def test_bulk_sms():
    """Test sending bulk SMS messages."""
    print("\n📱 Testing Bulk SMS Sending")
    print("=" * 40)
    
    # Sample phone numbers (replace with real ones for testing)
    test_phones = [
        "+1234567890",  # Replace with actual test numbers
        "+1234567891",
        "+1234567892"
    ]
    
    print("⚠️  Using sample phone numbers. Replace with real numbers for actual testing.")
    
    messages = []
    for i, phone in enumerate(test_phones, 1):
        messages.append({
            "to_phone": phone,
            "message": f"🧪 Bulk test message {i} from AdsCompetitor!"
        })
    
    try:
        notification_layer = NotificationLayer()
        
        print(f"📤 Sending {len(messages)} SMS messages...")
        
        results = notification_layer.send_bulk_sms(messages)
        
        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful
        
        print(f"\n📊 Bulk SMS Results:")
        print(f"   ✅ Successful: {successful}")
        print(f"   ❌ Failed: {failed}")
        
        for i, result in enumerate(results):
            phone = test_phones[i]
            status = "✅" if result.success else "❌"
            print(f"   {status} {phone}: {result.status.value}")
            if not result.success and result.error_message:
                print(f"      Error: {result.error_message}")
        
        return successful > 0
        
    except Exception as e:
        print(f"❌ Bulk SMS error: {e}")
        return False


def main():
    """Main test function."""
    print("🧪 TWILIO SMS INTEGRATION TEST")
    print("=" * 50)
    print("This script will test your Twilio SMS integration step by step.")
    print()
    
    # Step 1: Test configuration
    if not test_twilio_configuration():
        print("\n❌ Configuration test failed. Please fix environment variables first.")
        return
    
    # Step 2: Test connection
    if not test_twilio_connection():
        print("\n❌ Connection test failed. Please check your Twilio credentials.")
        return
    
    # Step 3: Test single SMS
    print("\n" + "=" * 50)
    if not test_sms_sending():
        print("\n❌ SMS sending test failed.")
        return
    
    # Step 4: Ask about bulk testing
    print("\n" + "=" * 50)
    bulk_test = input("Do you want to test bulk SMS sending? (y/n): ").strip().lower()
    
    if bulk_test in ['y', 'yes']:
        test_bulk_sms()
    
    print("\n" + "=" * 50)
    print("🎉 Twilio SMS integration test completed!")
    print("✅ Your Twilio integration is working correctly!")


def show_help():
    """Show help information."""
    print("TWILIO SMS TEST SCRIPT HELP")
    print("=" * 40)
    print()
    print("This script tests your Twilio SMS integration.")
    print()
    print("Required Environment Variables:")
    print("  - TWILIO_ACCOUNT_SID: Your Twilio Account SID")
    print("  - TWILIO_AUTH_TOKEN: Your Twilio Auth Token")
    print("  - TWILIO_PHONE_NUMBER: Your Twilio phone number")
    print()
    print("Setup Instructions:")
    print("1. Get credentials from https://console.twilio.com/")
    print("2. Create a .env file with your credentials")
    print("3. Run: python test_twilio.py")
    print()
    print("Example .env file:")
    print("  TWILIO_ACCOUNT_SID=AC1234567890abcdef1234567890abcdef")
    print("  TWILIO_AUTH_TOKEN=your_auth_token_here")
    print("  TWILIO_PHONE_NUMBER=+1234567890")
    print()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        show_help()
    else:
        main()
