"""
Flask web application for AdsCompetitor.
Provides a web interface for generating and sending ads.
"""

import os
import sys
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS

# Try to load .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    # Load .env file from project root
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"Loaded environment variables from: {env_path}")
except ImportError:
    # dotenv not installed, will use system environment variables
    pass

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from ai_generation_layer import AIGenerationLayer
from input_layer import InputLayer, InputType
from processing_layer import ProcessingLayer
from notification_layer import NotificationLayer
from notification_layer.models.notification_types import NotificationType
from notification_layer.exceptions import NotificationError
from notification_layer.utils import validate_phone_number, validate_email, normalize_phone_number

# Get the directory where app.py is located
app_dir = Path(__file__).parent

app = Flask(__name__, 
            template_folder=str(app_dir / 'templates'),
            static_folder=str(app_dir / 'static'))
app.secret_key = os.getenv('SECRET_KEY', 'adscompetitor-secret-key-change-in-production')
CORS(app)

# Initialize layers (lazy loading)
ai_layer = None
notification_layer = None
input_layer = None
processing_layer = None


def get_ai_layer():
    """Get or initialize AI Generation Layer."""
    global ai_layer
    if ai_layer is None:
        try:
            ai_layer = AIGenerationLayer()
        except Exception as e:
            raise Exception(f"Failed to initialize AI Generation Layer: {e}")
    return ai_layer


def get_notification_layer():
    """Get or initialize Notification Layer."""
    global notification_layer
    if notification_layer is None:
        try:
            notification_layer = NotificationLayer()
        except Exception as e:
            # If notifications aren't configured, return None instead of failing
            # This allows the app to work for ad generation even without notification setup
            print(f"Warning: Notification Layer not available: {e}")
            print("Note: You can still generate ads. Notifications require Twilio/SendGrid credentials.")
            return None
    return notification_layer


def get_input_layer():
    """Get or initialize Input Layer."""
    global input_layer
    if input_layer is None:
        try:
            input_layer = InputLayer()
        except Exception as e:
            raise Exception(f"Failed to initialize Input Layer: {e}")
    return input_layer


def get_processing_layer():
    """Get or initialize Processing Layer."""
    global processing_layer
    if processing_layer is None:
        try:
            processing_layer = ProcessingLayer()
        except Exception as e:
            raise Exception(f"Failed to initialize Processing Layer: {e}")
    return processing_layer


@app.route('/')
def index():
    """Main page."""
    return render_template('index.html')


@app.route('/api/validate/phone', methods=['POST'])
def validate_phone():
    """Validate phone number."""
    data = request.json
    phone = data.get('phone', '')
    
    is_valid = validate_phone_number(phone)
    normalized = normalize_phone_number(phone) if is_valid else phone
    
    return jsonify({
        'valid': is_valid,
        'normalized': normalized if is_valid else phone
    })


@app.route('/api/validate/email', methods=['POST'])
def validate_email_endpoint():
    """Validate email address."""
    data = request.json
    email = data.get('email', '')
    
    is_valid = validate_email(email)
    
    return jsonify({
        'valid': is_valid
    })


@app.route('/api/generate', methods=['POST'])
def generate_ads():
    """Generate ads from competitor data."""
    try:
        data = request.json
        
        our_brand = data.get('our_brand', '')
        competitor_data = {
            "competitor_name": data.get('competitor_name', 'Competitor'),
            "ad_copy": data.get('ad_copy', 'Best service in town!'),
            "hashtags": data.get('hashtags', []),
            "location": data.get('location', 'Local Area'),
            "special_offers": data.get('special_offers', []),
            "our_brand": our_brand
        }
        
        zipcode = data.get('zipcode', '12345')
        hashtags = data.get('hashtags', [])
        
        # Generate ads using the full processing pipeline
        # Step 1: Process inputs through Input Layer
        input_layer = get_input_layer()
        processed_results = []
        
        # Process competitor name
        competitor_name = competitor_data.get("competitor_name", "")
        if competitor_name:
            comp_result = input_layer.process_single(competitor_name, InputType.COMPETITOR_NAME)
            processed_results.append(comp_result.to_dict())
        
        # Process hashtags
        if hashtags:
            for tag in hashtags:
                if tag:
                    hashtag_result = input_layer.process_single(tag, InputType.HASHTAG)
                    processed_results.append(hashtag_result.to_dict())
        
        # Process ZIP code
        if zipcode:
            zip_result = input_layer.process_single(zipcode, InputType.ZIP_CODE)
            processed_results.append(zip_result.to_dict())
        
        # Step 2: Build marketing context using Processing Layer
        processing_layer = get_processing_layer()
        marketing_context_obj = processing_layer.build_context(processed_results)
        marketing_context = marketing_context_obj.to_dict()
        
        # Step 3: Add business-specific information
        marketing_context["business"] = {
            "our_brand": competitor_data.get("our_brand", ""),
            "competitor": competitor_data.get("competitor_name", ""),
            "competitor_ad_copy": competitor_data.get("ad_copy", ""),
            "niche_hashtags": hashtags if hashtags else [],
            "location": competitor_data.get("location", ""),
            "zipcode": zipcode
        }
        
        # Ensure hashtags list format
        if not hashtags:
            hashtags = ["#business"]
        elif isinstance(hashtags, str):
            hashtags = [hashtags]
        
        # Generate ads
        ai = get_ai_layer()
        
        # Generate multiple ads (3 variations)
        ads_list = []
        for i in range(3):  # Generate 3 ad variations
            try:
                generated_content = ai.generate_content(marketing_context)
                
                # Format user-provided hashtags (ensure they start with #)
                user_hashtag_list = []
                if hashtags and len(hashtags) > 0:
                    for tag in hashtags:
                        tag = tag.strip()
                        if not tag.startswith('#'):
                            tag = '#' + tag.lstrip('#')
                        user_hashtag_list.append(tag)
                
                # Extract AI-generated hashtags (they're ContentPiece objects with .content attribute)
                ai_generated_hashtags = []
                for h in generated_content.hashtags:
                    if hasattr(h, 'content'):
                        ai_generated_hashtags.append(h.content)
                    elif isinstance(h, str):
                        ai_generated_hashtags.append(h)
                    else:
                        ai_generated_hashtags.append(str(h))
                
                # Combine: user hashtags first, then AI-generated ones (avoid duplicates)
                final_hashtags = user_hashtag_list.copy()
                for ai_tag in ai_generated_hashtags:
                    # Normalize for comparison
                    ai_tag_clean = ai_tag.strip().lower()
                    # Check if it's not already in user's list
                    if ai_tag_clean not in [t.strip().lower() for t in user_hashtag_list]:
                        final_hashtags.append(ai_tag)
                
                # If user didn't provide any hashtags, use only AI-generated ones
                if not user_hashtag_list:
                    final_hashtags = ai_generated_hashtags
                
                ads_list.append({
                    'headline': generated_content.headline.content,
                    'ad_text': generated_content.ad_text.content,
                    'hashtags': final_hashtags,
                    'cta': generated_content.cta.content,
                    'quality_score': generated_content.overall_quality.overall_score if hasattr(generated_content, 'overall_quality') else None
                })
            except Exception as e:
                # If generation fails, continue with next attempt
                print(f"Ad generation attempt {i+1} failed: {e}")
                continue
        
        # If no ads were generated, create a default one
        if not ads_list:
            ads_list.append({
                'headline': f"New {competitor_data.get('competitor_name', 'Business')} Solution",
                'ad_text': competitor_data.get('ad_copy', 'Best service in town!'),
                'hashtags': hashtags if hashtags else ['#business'],
                'cta': 'Learn More Today!',
                'quality_score': 0.5
            })
        
        # Store in session
        session['generated_ads'] = ads_list
        session['competitor_data'] = competitor_data
        
        return jsonify({
            'success': True,
            'ads': ads_list,
            'count': len(ads_list)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/send', methods=['POST'])
def send_ads():
    """Send generated ads to users."""
    try:
        print(f"[DEBUG] /api/send endpoint called")
        data = request.json
        print(f"[DEBUG] Request data: sms_users={len(data.get('sms_users', []))}, email_users={len(data.get('email_users', []))}")
        
        # Get generated ads from session
        ads = session.get('generated_ads', [])
        if not ads:
            return jsonify({
                'success': False,
                'error': 'No ads generated. Please generate ads first.'
            }), 400
        
        sms_users = data.get('sms_users', [])
        email_users = data.get('email_users', [])
        
        if not sms_users and not email_users:
            return jsonify({
                'success': False,
                'error': 'No users provided. Please add at least one phone number or email.'
            }), 400
        
        notification = get_notification_layer()
        
        # Check if notification layer is available
        if notification is None:
            print("[DEBUG] Notification layer is None - not configured")
            return jsonify({
                'success': False,
                'error': 'Notifications not configured. Please set up Twilio (for SMS) or SendGrid (for Email) credentials in your environment variables. See env.example for details.'
            }), 400
        
        print(f"[DEBUG] Notification layer initialized. Available providers: {list(notification.providers.keys())}")
        
        results = {
            'sms_results': [],
            'email_results': [],
            'summary': {}
        }
        
        # Send SMS
        if sms_users:
            print(f"[DEBUG] Processing {len(sms_users)} SMS users for {len(ads)} ads")
            # Check if SMS provider is available
            if NotificationType.SMS not in notification.providers:
                print("[DEBUG] SMS provider not available")
                # SMS provider not available - add error for all users
                for user in sms_users:
                    for ad in ads:
                        results['sms_results'].append({
                            'success': False,
                            'error_message': 'SMS provider not available. Please configure Twilio credentials.',
                            'status': 'failed'
                        })
            else:
                # SMS provider available - try to send
                for ad in ads:
                    sms_message = f"🎯 {ad['headline']}\n\n{ad['ad_text']}\n\n{ad['cta']}\n\nHashtags: {', '.join(ad['hashtags'])}"
                    
                    try:
                        sms_results = notification.send_to_user_list(
                            user_list=sms_users,
                            message_content=sms_message,
                            notification_type=NotificationType.SMS
                        )
                        results['sms_results'].extend(sms_results)
                        # Log results for debugging
                        for result in sms_results:
                            if hasattr(result, 'success'):
                                if not result.success:
                                    error_msg = getattr(result, 'error_message', 'Unknown error')
                                    print(f"SMS failed: {error_msg}")
                            elif isinstance(result, dict):
                                if not result.get('success', False):
                                    print(f"SMS failed: {result.get('error_message', 'Unknown error')}")
                    except Exception as e:
                        # Continue with other ads even if one fails
                        error_msg = str(e)
                        print(f"SMS error: {error_msg}")
                        # Add failed results for each user
                        for user in sms_users:
                            results['sms_results'].append({
                                'success': False,
                                'error_message': error_msg,
                                'status': 'failed'
                            })
        
        # Send Email
        if email_users:
            print(f"[DEBUG] Processing {len(email_users)} email users for {len(ads)} ads")
            # Check if Email provider is available
            if NotificationType.EMAIL not in notification.providers:
                print("[DEBUG] Email provider not available")
                # Email provider not available - add error for all users
                for user in email_users:
                    for ad in ads:
                        results['email_results'].append({
                            'success': False,
                            'error_message': 'Email provider not available. Please configure SendGrid credentials.',
                            'status': 'failed'
                        })
            else:
                # Email provider available - try to send
                for ad in ads:
                    email_subject = f"🎯 New Ad Campaign: {ad['headline']}"
                    email_content = f"""
                    <html>
                    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                            <h2 style="color: #2c3e50;">🎯 New Ad Campaign</h2>
                            
                            <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                                <h3 style="color: #e74c3c; margin-top: 0;">{ad['headline']}</h3>
                                <p style="font-size: 16px;">{ad['ad_text']}</p>
                                <p style="text-align: center; margin: 20px 0;">
                                    <strong style="background: #3498db; color: white; padding: 12px 24px; border-radius: 5px; display: inline-block;">
                                        {ad['cta']}
                                    </strong>
                                </p>
                                <p style="color: #7f8c8d; font-size: 14px;">
                                    Hashtags: {', '.join(ad['hashtags'])}
                                </p>
                            </div>
                        </div>
                    </body>
                    </html>
                    """
                    
                    for user in email_users:
                        try:
                            email_result = notification.send_email(
                                to_email=user['email'],
                                subject=email_subject,
                                content=f"New Ad Campaign: {ad['headline']}\n\n{ad['ad_text']}\n\n{ad['cta']}",
                                html_content=email_content
                            )
                            results['email_results'].append(email_result)
                        except Exception as e:
                            # Catch all exceptions and log the error
                            error_msg = str(e)
                            print(f"Email error for {user.get('name', 'user')} ({user.get('email', 'unknown')}): {error_msg}")
                            results['email_results'].append({
                                'success': False,
                                'error_message': error_msg,
                                'status': 'failed'
                            })
        
        # Convert NotificationResult objects to dictionaries for JSON serialization
        def result_to_dict(result):
            """Convert NotificationResult to dictionary, handling enums."""
            if isinstance(result, dict):
                return result
            elif hasattr(result, 'to_dict'):
                return result.to_dict()
            elif hasattr(result, '__dict__'):
                # Manually convert if to_dict not available
                result_dict = {}
                for key, value in result.__dict__.items():
                    if hasattr(value, 'value'):  # Enum
                        result_dict[key] = value.value
                    elif hasattr(value, 'isoformat'):  # datetime
                        result_dict[key] = value.isoformat()
                    else:
                        result_dict[key] = value
                return result_dict
            else:
                return str(result)
        
        # Convert all results to dictionaries
        results['sms_results'] = [result_to_dict(r) for r in results['sms_results']]
        results['email_results'] = [result_to_dict(r) for r in results['email_results']]
        
        # Calculate summary
        # Handle both NotificationResult objects and dictionaries
        total_sms_sent = sum(1 for r in results['sms_results'] 
                            if isinstance(r, dict) and r.get('success', False))
        
        total_email_sent = sum(1 for r in results['email_results'] 
                              if r and isinstance(r, dict) and r.get('success', False))
        
        # Collect error messages for debugging
        error_messages = []
        
        # Check SMS errors
        for result in results['sms_results']:
            if isinstance(result, dict) and not result.get('success', False):
                error_msg = result.get('error_message', 'Unknown SMS error')
                error_messages.append(f"SMS error: {error_msg}")
        
        # Check Email errors
        for result in results['email_results']:
            if result and isinstance(result, dict) and not result.get('success', False):
                error_msg = result.get('error_message', 'Unknown email error')
                error_messages.append(f"Email error: {error_msg}")
        
        results['summary'] = {
            'total_sms': len(results['sms_results']),
            'successful_sms': total_sms_sent,
            'failed_sms': len(results['sms_results']) - total_sms_sent,
            'total_email': len(results['email_results']),
            'successful_email': total_email_sent,
            'failed_email': len(results['email_results']) - total_email_sent,
            'total_sent': total_sms_sent + total_email_sent,
            'error_messages': error_messages if error_messages else []
        }
        
        print(f"[DEBUG] Sending completed. Summary: {results['summary']}")
        if error_messages:
            print(f"[DEBUG] Errors found: {error_messages}")
        
        return jsonify({
            'success': True,
            'results': results,
            'error_details': error_messages if error_messages else None
        })
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"[ERROR] Exception in send_ads: {str(e)}")
        print(f"[ERROR] Traceback:\n{error_trace}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get notification provider status."""
    try:
        notification = get_notification_layer()
        if notification is None:
            return jsonify({
                'success': True,
                'status': {
                    'overall_enabled': False,
                    'providers': {},
                    'message': 'Notifications not configured. Set up Twilio/SendGrid credentials to enable.'
                }
            })
        status = notification.get_provider_status()
        return jsonify({
            'success': True,
            'status': status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("=" * 60)
    print("AdsCompetitor Web Application")
    print("=" * 60)
    print("\nStarting server...")
    print("Open your browser to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
