from flask import Flask
from flask_cors import CORS

# Import blueprints
from routes.interview import interview_bp
from routes.email import email_bp

app = Flask(__name__)
CORS(app)

# Register routes
app.register_blueprint(interview_bp)
app.register_blueprint(email_bp)

if __name__ == '__main__':
    print("Server running on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)