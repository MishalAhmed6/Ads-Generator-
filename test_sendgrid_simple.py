"""
Simple SendGrid test that bypasses SSL issues and directly tests email sending.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import ssl

# Disable SSL verification for testing (Windows compatibility)
try:
    ssl._create_default_https_context = ssl._create_unverified_context
except:
    pass

# Load .env file
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    load_dotenv(env_path)

print("=" * 70)
print("SendGrid Simple Email Test")
print("=" * 70)

# Check environment
sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
sendgrid_from_email = os.getenv("SENDGRID_FROM_EMAIL")
sendgrid_from_name = os.getenv("SENDGRID_FROM_NAME", "AdsCompetitor")

if not sendgrid_api_key or not sendgrid_from_email:
    print("❌ Error: SENDGRID_API_KEY and SENDGRID_FROM_EMAIL must be set in .env")
    sys.exit(1)

print(f"✓ From Email: {sendgrid_from_email}")
print(f"✓ From Name: {sendgrid_from_name}")

# Test with NotificationLayer
print("\n" + "-" * 70)
print("Testing Email Sending via NotificationLayer")
print("-" * 70)

try:
    from notification_layer import NotificationLayer
    
    notification_layer = NotificationLayer()
    print("✓ NotificationLayer initialized")
    
    # Check status
    status = notification_layer.get_provider_status()
    email_status = status['providers'].get('email', {})
    
    if email_status.get('enabled'):
        print(f"✓ Email provider is enabled: {email_status.get('name', 'Unknown')}")
    else:
        print("❌ Email provider is not enabled!")
        print(f"   Status details: {email_status}")
        sys.exit(1)
    
    # Ask for test email
    print("\n" + "-" * 70)
    test_email = input("Enter your email address to send a test email (or press Enter to skip): ").strip()
    
    if test_email:
        print(f"\nSending test email to {test_email}...")
        
        result = notification_layer.send_email(
            to_email=test_email,
            subject="✅ SendGrid Test - AdsCompetitor",
            content=f"""
Hello!

This is a test email from your AdsCompetitor application.

If you're receiving this email, your SendGrid configuration is working perfectly!

Configuration:
- From: {sendgrid_from_email} ({sendgrid_from_name})
- To: {test_email}

Your SendGrid integration is ready to use for sending ad notifications!

Best regards,
The AdsCompetitor Team
            """,
            html_content=f"""
<html>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
        <h1 style="color: white; margin: 0;">✅ SendGrid Test Success!</h1>
    </div>
    
    <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
        <p style="font-size: 16px; color: #333;">Hello!</p>
        
        <p style="font-size: 16px; color: #333;">
            This is a test email from your <strong>AdsCompetitor</strong> application.
        </p>
        
        <div style="background: white; border-left: 4px solid #28a745; padding: 20px; margin: 20px 0; border-radius: 5px;">
            <p style="margin: 0; font-size: 16px; color: #28a745; font-weight: bold;">
                🎉 Your SendGrid configuration is working perfectly!
            </p>
        </div>
        
        <h3 style="color: #667eea;">Configuration Details:</h3>
        <ul style="color: #666;">
            <li><strong>From:</strong> {sendgrid_from_email} ({sendgrid_from_name})</li>
            <li><strong>To:</strong> {test_email}</li>
        </ul>
        
        <p style="font-size: 16px; color: #333;">
            Your SendGrid integration is ready to use for sending ad campaign notifications!
        </p>
        
        <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
            <p style="color: #999; font-size: 14px; margin: 0;">
                Best regards,<br>
                <strong>The AdsCompetitor Team</strong>
            </p>
        </div>
    </div>
</body>
</html>
            """
        )
        
        print("\n" + "=" * 70)
        if result.success:
            print("✅ SUCCESS! Email sent successfully!")
            print("=" * 70)
            print(f"Message ID: {result.message_id}")
            print(f"Status: {result.status.value}")
            print(f"Delivery Time: {result.delivery_time}")
            print(f"\n📧 Check your inbox at {test_email}")
            print("   (Don't forget to check spam folder!)")
            print("\n✅ Your SendGrid integration is working perfectly!")
        else:
            print("❌ FAILED - Email could not be sent")
            print("=" * 70)
            print(f"Error: {result.error_message}")
            if result.provider_response:
                print(f"Provider Response: {result.provider_response}")
            
            print("\n⚠ Troubleshooting:")
            print("  1. Verify your SENDGRID_API_KEY is correct")
            print("  2. Verify your SENDGRID_FROM_EMAIL is verified in SendGrid")
            print("  3. Check https://app.sendgrid.com/settings/sender_auth")
            print("  4. Make sure the recipient email is valid")
    else:
        print("\nSkipping email send test.")
        print("✓ Configuration looks good! Run this script again to send a test email.")
    
    notification_layer.close()
    
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("   Make sure all dependencies are installed:")
    print("   pip install -r requirements.txt")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()
    
    print("\n⚠ Common Issues:")
    print("  1. Verify sender email in SendGrid: https://app.sendgrid.com/settings/sender_auth")
    print("  2. Check API key permissions")
    print("  3. Ensure API key is active and not restricted")

print("\n" + "=" * 70)
print("Test Complete")
print("=" * 70)

