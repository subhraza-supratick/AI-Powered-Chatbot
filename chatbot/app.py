import os
import sqlite3
from flask import Flask, request, jsonify, render_template
import nltk
from transformers import pipeline

# Download NLTK data if not already present
nltk.download('punkt')

app = Flask(__name__)
DB_PATH = 'chatlogs.db'

# Initialize chatbot pipeline
chatbot = pipeline('text-generation', model='microsoft/DialoGPT-small')

# Ensure database exists
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_message TEXT,
    bot_response TEXT
)''')
conn.commit()
conn.close()

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')
    # Generate bot response
    bot_response = chatbot(user_message, max_length=100)[0]['generated_text']
    # Log interaction
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO logs (user_message, bot_response) VALUES (?, ?)', (user_message, bot_response))
    conn.commit()
    conn.close()
    return jsonify({'response': bot_response})

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)