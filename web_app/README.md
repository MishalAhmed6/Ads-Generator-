# AdsCompetitor Web Application

A modern web interface for generating and sending AI-powered ads to users via SMS and Email.

## Features

- 🎯 **Competitor Analysis**: Input competitor information to generate targeted ads
- 🤖 **AI Ad Generation**: Automatically generate multiple ad variations using AI
- 📱 **SMS Support**: Send ads via SMS using Twilio
- 📧 **Email Support**: Send ads via Email using SendGrid
- ✅ **Real-time Validation**: Phone numbers and emails are validated in real-time
- 📊 **Results Dashboard**: View detailed sending results and statistics

## Installation

1. Install dependencies:
```bash
pip install flask flask-cors
```

Or install all requirements:
```bash
pip install -r requirements.txt
```

## Running the Application

1. Make sure your environment variables are set (see `env.example`):
   - `GEMINI_API_KEY` - For AI ad generation
   - `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` - For SMS
   - `SENDGRID_API_KEY`, `SENDGRID_FROM_EMAIL` - For Email

2. Run the Flask application:
```bash
python web_app/app.py
```

Or:
```bash
cd web_app
python app.py
```

3. Open your browser to:
```
http://localhost:5000
```

## Usage Flow

1. **Step 1: Competitor Information**
   - Enter competitor name, location, ZIP code
   - Add hashtags (optional)
   - Click "Generate Ads"

2. **Step 2: Review Generated Ads**
   - View all AI-generated ads
   - Review headlines, ad text, CTAs, and hashtags
   - Click "Continue to Add Users"

3. **Step 3: Add Users**
   - Add phone numbers for SMS recipients
   - Add email addresses for Email recipients
   - See real-time summary of recipients

4. **Step 4: Send & Results**
   - Click "Send Ads to Users"
   - View sending progress
   - See detailed results with success/failure counts

## API Endpoints

- `GET /` - Main web interface
- `POST /api/generate` - Generate ads from competitor data
- `POST /api/send` - Send generated ads to users
- `POST /api/validate/phone` - Validate phone number
- `POST /api/validate/email` - Validate email address
- `GET /api/status` - Get notification provider status

## Structure

```
web_app/
├── app.py              # Flask application
├── templates/
│   └── index.html      # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css   # Styles
│   └── js/
│       └── app.js      # Frontend JavaScript
└── README.md           # This file
```

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change port
```

### API Key Issues
Make sure your `.env` file is in the project root with all required keys.

### Import Errors
Ensure you're running from the project root directory so Python can find all modules.

## Development

To run in development mode with auto-reload:
```bash
export FLASK_ENV=development
python web_app/app.py
```

Or modify `app.py` to always run in debug mode (already set).

## Production Deployment

For production, use a proper WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_app.app:app
```

Make sure to:
- Set `FLASK_ENV=production`
- Use a proper secret key in `SECRET_KEY` environment variable
- Disable debug mode
- Use HTTPS
- Set up proper logging

