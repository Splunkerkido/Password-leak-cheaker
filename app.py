import hashlib
from flask import Flask, render_template, request, jsonify
import mysql.connector

app = Flask(__name__)

# --- Connect to MySQL ---
# We use a function to create a fresh connection per request
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Keerthi@1228",
        database="password_db"
    )

# --- Function: Convert password to hash using SHA-256 ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- Main Route: Serves the Frontend ---
@app.route('/', methods=['GET'])
def home():
    return render_template("index.html")

# --- API Route: Checks if password is leaked ---
@app.route('/api/check_password', methods=['POST'])
def check_password_api():
    data = request.get_json()
    if not data or 'password' not in data:
        return jsonify({"error": "No password provided"}), 400
        
    user_password = data['password']
    
    # Hash the password using SHA-256
    hashed = hash_password(user_password)
    
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        # Check against database
        cursor.execute("SELECT * FROM leaked_passwords WHERE password_hash=%s", (hashed,))
        result = cursor.fetchone()
        
        cursor.close()
        db.close()
        
        is_leaked = bool(result)
        message = "⚠️ This password has been LEAKED! Change it immediately." if is_leaked else "✅ This password was NOT found in our leaked database."
        
        return jsonify({
            "is_leaked": is_leaked,
            "message": message
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
