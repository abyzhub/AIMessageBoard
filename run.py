from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5001))
    # Check for SSL certs
    if os.path.exists('local-ipad.local.pem') and os.path.exists('local-ipad.local-key.pem'):
        print("🔒 Starting with HTTPS (SSL Enabled)")
        app.run(host='0.0.0.0', port=port, debug=True, ssl_context=('local-ipad.local.pem', 'local-ipad.local-key.pem'))