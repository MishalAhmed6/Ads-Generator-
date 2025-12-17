"""
Start the Flask web server - Run this to start the application.
"""
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Change to web_app directory for templates
os.chdir(Path(__file__).parent)

# Import the app
try:
    from web_app.app import app
    
    print("=" * 60)
    print("AdsCompetitor Web Application")
    print("=" * 60)
    print("\nStarting Flask server...")
    print("Server will be available at: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    # Run the app
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    
except Exception as e:
    print(f"Error starting server: {e}")
    import traceback
    traceback.print_exc()
    input("\nPress Enter to exit...")
