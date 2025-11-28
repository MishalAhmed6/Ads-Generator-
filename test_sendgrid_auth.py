"""
Quick test to check SendGrid authentication and sender verification status.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
import ssl

# Handle SSL
try:
    ssl._create_default_https_context = ssl._create_unverified_context
except:
    pass

load_dotenv(Path(__file__).parent / '.env')

print("=" * 70)
print("SendGrid Authentication & Sender Verification Test")
print("=" * 70)

api_key = os.getenv("SENDGRID_API_KEY")
from_email = os.getenv("SENDGRID_FROM_EMAIL")

if not api_key or not from_email:
    print("❌ Missing environment variables")
    exit(1)

print(f"\nFrom Email: {from_email}")
print(f"API Key: {api_key[:7]}...{api_key[-4:]}")

try:
    import sendgrid
    from sendgrid.helpers.mail import Mail
    
    sg = sendgrid.SendGridAPIClient(api_key=api_key)
    
    print("\n" + "-" * 70)
    print("Testing SendGrid API Connection...")
    print("-" * 70)
    
    # Try to get sender verification status
    try:
        response = sg.client.verified_senders.get()
        print(f"✓ API Key is valid (Status: {response.status_code})")
        
        if response.status_code == 200:
            import json
            data = json.loads(response.body)
            
            print(f"\nVerified Senders Found: {len(data.get('results', []))}")
            
            if data.get('results'):
                for sender in data['results']:
                    status = "✅ VERIFIED" if sender.get('verified') else "⚠️ NOT VERIFIED"
                    print(f"  {status} - {sender.get('from_email', 'Unknown')}")
            else:
                print("\n⚠️ NO VERIFIED SENDERS FOUND!")
                print("\nThis is why you're getting 403 Forbidden errors!")
                print("\n🔧 FIX: Go to https://app.sendgrid.com/settings/sender_auth")
                print("   and verify: " + from_email)
    except Exception as e:
        print(f"⚠️ Could not check verified senders: {e}")
    
    print("\n" + "-" * 70)
    print("Attempting to Send Test Email...")
    print("-" * 70)
    
    # Try to send a test email (will fail if sender not verified)
    test_email = from_email  # Send to yourself
    
    message = Mail(
        from_email=from_email,
        to_emails=test_email,
        subject='SendGrid Test',
        html_content='<p>Test email</p>'
    )
    
    response = sg.send(message)
    
    if response.status_code in [200, 201, 202]:
        print(f"✅ SUCCESS! Email sent (Status: {response.status_code})")
        print(f"   Sender is verified!")
    else:
        print(f"⚠️ Unexpected status: {response.status_code}")
        
except Exception as e:
    error_msg = str(e)
    print(f"\n❌ ERROR: {error_msg}")
    
    if "403" in error_msg or "Forbidden" in error_msg:
        print("\n" + "=" * 70)
        print("🔴 SENDER NOT VERIFIED!")
        print("=" * 70)
        print(f"""
Your sender email ({from_email}) is NOT verified in SendGrid.

This is why you're getting 403 Forbidden errors.

TO FIX:
1. Go to: https://app.sendgrid.com/settings/sender_auth
2. Click "Verify a Single Sender"
3. Enter: {from_email}
4. Check your email and click verification link
5. Try sending again

This is a one-time setup and takes 2 minutes!
""")
    elif "401" in error_msg or "Unauthorized" in error_msg:
        print("\n⚠️ API Key Authentication Failed")
        print("   Check if your SENDGRID_API_KEY is correct")
    else:
        print("\n⚠️ Unexpected error")
        import traceback
        traceback.print_exc()

print("\n" + "=" * 70)

