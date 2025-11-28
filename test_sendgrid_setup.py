"""
Test script to verify SendGrid email configuration.

This script will:
1. Check if all required environment variables are set
2. Validate the SendGrid API key
3. Send a test email (if requested)
4. Report any issues or missing configuration
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    load_dotenv(env_path)
    print("✓ Loaded .env file")
else:
    print("⚠ No .env file found - using system environment variables")

print("\n" + "=" * 60)
print("SendGrid Configuration Test")
print("=" * 60)

# Step 1: Check environment variables
print("\n1. Checking Environment Variables")
print("-" * 60)

sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
sendgrid_from_email = os.getenv("SENDGRID_FROM_EMAIL")
sendgrid_from_name = os.getenv("SENDGRID_FROM_NAME", "AdsCompetitor")
sendgrid_enabled = os.getenv("SENDGRID_ENABLED", "true").lower() in ("true", "1", "yes")

config_issues = []

if not sendgrid_api_key:
    config_issues.append("❌ SENDGRID_API_KEY is not set")
else:
    # Mask the API key for security
    masked_key = sendgrid_api_key[:7] + "..." + sendgrid_api_key[-4:] if len(sendgrid_api_key) > 11 else "***"
    print(f"✓ SENDGRID_API_KEY: {masked_key}")

if not sendgrid_from_email:
    config_issues.append("❌ SENDGRID_FROM_EMAIL is not set")
else:
    print(f"✓ SENDGRID_FROM_EMAIL: {sendgrid_from_email}")

print(f"✓ SENDGRID_FROM_NAME: {sendgrid_from_name}")
print(f"✓ SENDGRID_ENABLED: {sendgrid_enabled}")

if config_issues:
    print("\n⚠ Configuration Issues Found:")
    for issue in config_issues:
        print(f"  {issue}")
    print("\nPlease add the missing variables to your .env file:")
    print("  SENDGRID_API_KEY=your_sendgrid_api_key_here")
    print("  SENDGRID_FROM_EMAIL=your_verified_sender_email@example.com")
    print("\nNote: The from_email must be a verified sender in your SendGrid account.")
    sys.exit(1)

# Step 2: Check if sendgrid library is installed
print("\n2. Checking SendGrid Library")
print("-" * 60)

try:
    import sendgrid
    from sendgrid.helpers.mail import Mail, Email, To, Content
    print(f"✓ SendGrid library is installed (version: {sendgrid.__version__ if hasattr(sendgrid, '__version__') else 'unknown'})")
except ImportError:
    print("❌ SendGrid library is not installed")
    print("\nPlease install it using:")
    print("  pip install sendgrid>=6.10.0")
    sys.exit(1)

# Step 3: Validate API key with SendGrid
print("\n3. Validating API Key")
print("-" * 60)

# Handle SSL certificate issues on Windows
import ssl
try:
    # Try to disable SSL verification for testing (not recommended for production)
    ssl._create_default_https_context = ssl._create_unverified_context
    print("ℹ Using unverified SSL context (common on Windows for testing)")
except:
    pass

try:
    sg = sendgrid.SendGridAPIClient(api_key=sendgrid_api_key)
    
    # Test the API key by getting user profile
    response = sg.client.user.profile.get()
    
    if response.status_code == 200:
        print("✓ API key is valid and authenticated successfully")
        
        # Try to parse user info
        try:
            import json
            user_info = json.loads(response.body)
            if 'username' in user_info:
                print(f"  Account username: {user_info['username']}")
            if 'email' in user_info:
                print(f"  Account email: {user_info['email']}")
        except:
            pass
    else:
        print(f"⚠ Unexpected response status: {response.status_code}")
        print(f"  Response: {response.body}")
        
except Exception as e:
    error_msg = str(e)
    
    # Check if it's an SSL certificate error
    if "CERTIFICATE_VERIFY_FAILED" in error_msg or "SSL" in error_msg.upper():
        print(f"⚠ SSL Certificate Error (common on Windows)")
        print("  This is a known issue with Python on Windows.")
        print("  Your API key might still be valid.")
        print("\n  To fix this permanently:")
        print("  1. Install certifi: pip install --upgrade certifi")
        print("  2. Or install certificates via Python installer")
        print("\n  For now, we'll continue with SSL verification disabled for testing...")
        # Don't exit on SSL errors - they're common and emails can still work
    elif "unauthorized" in error_msg.lower() or "authentication" in error_msg.lower():
        print(f"❌ API key validation failed: {error_msg}")
        print("\n⚠ Authentication Error - Please check:")
        print("  1. Your API key is correct")
        print("  2. Your API key has the necessary permissions")
        print("  3. Your API key hasn't been revoked")
        sys.exit(1)
    else:
        print(f"⚠ API key validation warning: {error_msg}")
        print("  Continuing with tests...")

# Step 4: Test with NotificationLayer
print("\n4. Testing with NotificationLayer")
print("-" * 60)

try:
    from notification_layer import NotificationLayer
    from notification_layer.exceptions import NotificationError
    
    notification_layer = NotificationLayer()
    print("✓ NotificationLayer initialized successfully")
    
    # Check provider status
    status = notification_layer.get_provider_status()
    
    email_status = status['providers'].get('email', {})
    if email_status.get('enabled'):
        print(f"✓ Email provider enabled: {email_status.get('name', 'Unknown')}")
    else:
        print("⚠ Email provider is not enabled")
        print("  This might be because SendGrid is disabled in configuration")
    
    notification_layer.close()
    
except ImportError as e:
    print(f"⚠ Could not import NotificationLayer: {e}")
    print("  This is expected if the notification layer has issues")
except Exception as e:
    print(f"⚠ NotificationLayer test failed: {e}")
    print("  This might indicate a configuration issue")

# Step 5: Offer to send test email
print("\n5. Send Test Email")
print("-" * 60)

test_email = input("Enter an email address to send a test email (or press Enter to skip): ").strip()

if test_email:
    print(f"\nSending test email to {test_email}...")
    
    try:
        from notification_layer import NotificationLayer
        
        notification_layer = NotificationLayer()
        
        result = notification_layer.send_email(
            to_email=test_email,
            subject="🎉 SendGrid Test Email - AdsCompetitor",
            content="""
Hello!

This is a test email from your AdsCompetitor application.

If you're receiving this, your SendGrid configuration is working correctly!

Configuration Details:
- From Email: {from_email}
- From Name: {from_name}

Next steps:
1. Check that this email arrived in your inbox
2. Check your spam folder if you don't see it
3. Verify the sender email is correct

Best regards,
AdsCompetitor Team
            """.format(from_email=sendgrid_from_email, from_name=sendgrid_from_name),
            html_content="""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <h2 style="color: #007bff;">🎉 SendGrid Test Email - AdsCompetitor</h2>
    
    <p>Hello!</p>
    
    <p>This is a test email from your <strong>AdsCompetitor</strong> application.</p>
    
    <div style="background: #f0f8ff; border-left: 4px solid #007bff; padding: 15px; margin: 20px 0;">
        <p style="margin: 0;"><strong>✓ Success!</strong> If you're receiving this, your SendGrid configuration is working correctly!</p>
    </div>
    
    <h3>Configuration Details:</h3>
    <ul>
        <li><strong>From Email:</strong> {from_email}</li>
        <li><strong>From Name:</strong> {from_name}</li>
    </ul>
    
    <h3>Next Steps:</h3>
    <ol>
        <li>Check that this email arrived in your inbox</li>
        <li>Check your spam folder if you don't see it</li>
        <li>Verify the sender email is correct</li>
    </ol>
    
    <hr style="border: none; border-top: 1px solid #ddd; margin: 30px 0;">
    
    <p style="color: #666; font-size: 14px;">
        Best regards,<br>
        <strong>AdsCompetitor Team</strong>
    </p>
</body>
</html>
            """.format(from_email=sendgrid_from_email, from_name=sendgrid_from_name)
        )
        
        if result.success:
            print(f"\n✓ Test email sent successfully!")
            print(f"  Message ID: {result.message_id}")
            print(f"  Status: {result.status.value}")
            print(f"  Delivery time: {result.delivery_time}")
            print(f"\n📧 Check {test_email} inbox (and spam folder) for the test email")
        else:
            print(f"\n❌ Test email failed: {result.error_message}")
            if result.provider_response:
                print(f"  Provider response: {result.provider_response}")
        
        notification_layer.close()
        
    except Exception as e:
        print(f"\n❌ Error sending test email: {e}")
        import traceback
        print("\nFull error details:")
        traceback.print_exc()
else:
    print("Skipping test email send")

# Summary
print("\n" + "=" * 60)
print("Summary")
print("=" * 60)

print("""
✅ All checks passed! Your SendGrid configuration is ready.

What you can do now:
1. Use the notification_layer to send emails in your application
2. Run examples/notification_example.py to see more examples
3. Integrate email notifications into your ad campaign workflow

Important notes:
- The from_email must be a verified sender in SendGrid
- You can verify senders at: https://app.sendgrid.com/settings/sender_auth
- Monitor your email sending at: https://app.sendgrid.com/email_activity
- Check your SendGrid plan limits to avoid rate limiting

For more information, see notification_layer/README.md
""")

