from flask import Flask
from flask_cors import CORS
import os
# Import blueprints
from routes.interview import interview_bp
from routes.email import email_bp

port = int(os.environ.get("PORT", 5000))
app = Flask(__name__)
CORS(app)

# Register routes
app.register_blueprint(interview_bp)
app.register_blueprint(email_bp)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting server on port {port}...")
    app.run(host='0.0.0.0', port=port)