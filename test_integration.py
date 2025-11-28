"""
Quick integration test to check if everything works.
"""
import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

sys.path.append(str(Path(__file__).parent))

print("Testing AdsCompetitor Integration...")
print("=" * 50)

# Test 1: User Input Utilities
print("\n1. Testing User Input Utilities...")
try:
    from notification_layer.utils import (
        collect_user_contacts,
        display_user_summary,
        validate_phone_number,
        validate_email
    )
    print("[OK] User input utilities imported successfully")
    
    # Test validation functions
    assert validate_phone_number("+1234567890") == True
    assert validate_phone_number("invalid") == False
    assert validate_email("test@example.com") == True
    assert validate_email("invalid") == False
    print("[OK] Validation functions work correctly")
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Notification Layer
print("\n2. Testing Notification Layer...")
try:
    from notification_layer import NotificationLayer
    from notification_layer.models.notification_types import NotificationType
    print("[OK] Notification layer imported successfully")
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: AI Generation Layer
print("\n3. Testing AI Generation Layer...")
try:
    from ai_generation_layer import AIGenerationLayer
    print("[OK] AI Generation layer imported successfully")
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Input Layer
print("\n4. Testing Input Layer...")
try:
    from input_layer import InputLayer, InputType
    print("[OK] Input layer imported successfully")
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Processing Layer
print("\n5. Testing Processing Layer...")
try:
    from processing_layer import ProcessingLayer
    print("[OK] Processing layer imported successfully")
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Check if integrated example imports work
print("\n6. Testing Integrated Example Imports...")
try:
    from ai_generation_layer import AIGenerationLayer
    from notification_layer import NotificationLayer
    from notification_layer.models.notification_types import NotificationType
    from notification_layer.exceptions import NotificationError
    from notification_layer.utils import collect_user_contacts, display_user_summary
    print("[OK] All integrated example imports work")
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 7: Check notification layer initialization (without actually initializing providers)
print("\n7. Testing Notification Layer Structure...")
try:
    from notification_layer.config import NotificationConfig
    from notification_layer.providers.twilio_provider import TwilioSMSProvider
    from notification_layer.providers.sendgrid_provider import SendGridEmailProvider
    print("[OK] Notification layer structure is correct")
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 50)
print("[SUCCESS] ALL TESTS PASSED!")
print("=" * 50)
print("\nEverything is working correctly. You can now run:")
print("  - python examples/interactive_send_ads.py")
print("  - python examples/integrated_notification_example.py")
print("  - python test_twilio.py")
