# Interactive Script Preview

This document shows what happens when you run the interactive scripts.

## 📱 Running: `python examples/interactive_send_ads.py`

### Expected Output Flow:

```
============================================================
🎯 AdsCompetitor: Interactive Ad Generation & Sending
============================================================

This script will:
1. Ask you to enter competitor information
2. Collect user phone numbers and emails
3. Generate ads using AI
4. Send ads to all users automatically

Initializing system...
✓ System initialized successfully

📝 STEP 1: Competitor Information
----------------------------------------
Enter competitor name (e.g., 'Local Pizza Palace'): [YOUR INPUT]
Enter competitor ad copy (press Enter to skip): [YOUR INPUT]
Enter location (e.g., 'Downtown', press Enter to skip): [YOUR INPUT]
Enter ZIP code (e.g., '12345'): [YOUR INPUT]
Enter hashtags (comma-separated, e.g., '#pizza,#delivery'): [YOUR INPUT]

✓ Competitor data collected:
  - Name: [COMPETITOR_NAME]
  - Location: [LOCATION]
  - ZIP: [ZIP_CODE]
  - Hashtags: [HASHTAGS]

============================================================
📝 STEP 2: Collect User Contacts
============================================================

Do you want to send SMS notifications? (y/n): y

📱 PHONE NUMBER INPUT
==================================================
Enter phone numbers to send SMS notifications.
Format: +1234567890 (with country code) or 1234567890
Press Enter with empty input to finish.

Enter name (optional, press Enter to skip): John Doe
Enter phone number (or press Enter to finish): +1234567890
✓ Added: John Doe - +1234567890

Enter name (optional, press Enter to skip): Jane Smith
Enter phone number (or press Enter to finish): +1987654321
✓ Added: Jane Smith - +1987654321

Enter name (optional, press Enter to skip): [PRESS ENTER]
Enter phone number (or press Enter to finish): [PRESS ENTER TO FINISH]

✓ Collected 2 phone number(s)

Do you want to send email notifications? (y/n): y

📧 EMAIL ADDRESS INPUT
==================================================
Enter email addresses to send email notifications.
Format: user@example.com
Press Enter with empty input to finish.

Enter name (optional, press Enter to skip): Alice Brown
Enter email address (or press Enter to finish): alice@example.com
✓ Added: Alice Brown - alice@example.com

Enter name (optional, press Enter to skip): [PRESS ENTER]
Enter email address (or press Enter to finish): [PRESS ENTER TO FINISH]

✓ Collected 1 email address(es)

==================================================
📊 USER SUMMARY
==================================================

📱 SMS Recipients (2):
  1. John Doe - +1234567890
  2. Jane Smith - +1987654321

📧 Email Recipients (1):
  1. Alice Brown - alice@example.com

✓ Total recipients: 3

============================================================
🤖 STEP 3: Generate Ads with AI
============================================================

Generating ads...

✓ Generated 2 ad(s)

  Ad 1:
    📰 Headline: [AI GENERATED HEADLINE]
    📝 Text: [AI GENERATED AD TEXT]
    🏷️  Hashtags: [AI GENERATED HASHTAGS]
    🎯 CTA: [AI GENERATED CTA]

  Ad 2:
    📰 Headline: [AI GENERATED HEADLINE]
    📝 Text: [AI GENERATED AD TEXT]
    🏷️  Hashtags: [AI GENERATED HASHTAGS]
    🎯 CTA: [AI GENERATED CTA]

============================================================
📤 STEP 4: Send Ads to Users
============================================================

⚠️  Ready to send 2 ad(s) to:
   📱 2 phone number(s)
   📧 1 email address(es)

Do you want to proceed? (yes/no): yes

📱 Sending via SMS (2 recipients)...
  Sending Ad 1...
    ✓ 2/2 SMS messages sent successfully
  Sending Ad 2...
    ✓ 2/2 SMS messages sent successfully

📧 Sending via Email (1 recipients)...
  Sending Ad 1...
    ✓ 1/1 emails sent successfully
  Sending Ad 2...
    ✓ 1/1 emails sent successfully

============================================================
📊 FINAL SUMMARY
============================================================

✅ Campaign completed!
   📱 SMS: 4/4 sent
   📧 Email: 2/2 sent
   🎯 Total: 6 notifications delivered

✓ System closed successfully
```

## 🔄 Running: `python examples/integrated_notification_example.py`

Similar flow but it uses the predefined competitor data and then asks for user contacts interactively.

## 📝 Key Features:

1. **Interactive Phone Collection**:
   - Validates phone format
   - Normalizes to E.164 format (+1234567890)
   - Shows confirmation after each entry
   - Press Enter to finish

2. **Interactive Email Collection**:
   - Validates email format
   - Shows confirmation after each entry
   - Press Enter to finish

3. **User Summary**:
   - Shows all collected users before sending
   - Displays counts for SMS and Email recipients
   - Confirmation before sending

4. **Error Handling**:
   - Invalid phone/email prompts for retry
   - Clear error messages
   - Continues even if some entries fail

## 🎯 To Run:

1. **Full Interactive Experience**:
   ```bash
   python examples/interactive_send_ads.py
   ```

2. **Integration Test**:
   ```bash
   python examples/integrated_notification_example.py
   ```

3. **Validation Demo** (no interaction needed):
   ```bash
   python demo_user_input.py
   ```

All scripts are ready and working! 🚀

