@app.route('/signup', methods=['POST'])
def signup():
    if not request.is_json:
        return jsonify({'success': False, 'error': 'JSON required'}), 400
    data = request.get_json()
    fullname = data.get('fullname', '').strip()
    cellphone = data.get('cellphone', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    parts = fullname.split()
    username = email.split('@')[0] if email else ''
    if not (fullname and cellphone and email and password):
        return jsonify({'success': False, 'error': 'Please fill all fields.'}), 400
    if len(password) < 8:
        return jsonify({'success': False, 'error': 'Password must be at least 8 characters.'}), 400
    if User.query.filter((User.email==email)|(User.cell==cellphone)|(User.username==username)).first():
        return jsonify({'success': False, 'error': 'Account with that email, cell, or username already exists.'}), 409
    user = User(
        username=username,
        fullname=fullname,
        cell=cellphone,
        email=email
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({'success': True}), 200

@app.route('/login', methods=['POST'])
def login():
    if not request.is_json:
        return jsonify({'success': False, 'error': 'JSON required'}), 400
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password):
        return jsonify({'success': True, 'username': user.username, 'fullname': user.fullname, 'cell': user.cell, 'email': user.email}), 200
    return jsonify({'success': False, 'error': 'Invalid credentials.'}), 401
# User Profile Endpoint 
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from collections import Counter
import nltk
from nltk.corpus import stopwords
import re
import json
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash


@app.route('/profile', methods=['GET'])
def profile():
    username = request.args.get('username')
    if not username:
        return jsonify({'success': False, 'message': 'Username required.'}), 400
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
    return jsonify({
        'success': True,
        'username': user.username,
        'fullname': user.fullname,
        'cell': user.cell,
        'email': user.email
    }), 200
# --- API endpoint to search zulu_translation.json for word instances ---
@app.route('/json_search', methods=['GET'])
def json_search():
    query = request.args.get('query', '').strip().lower()
    if not query:
        return jsonify({'message': 'Query parameter is required'}), 400
    translations = zulu_data.get('translations', [])
    matches = [item for item in translations if query in item.get('isizulu_text', '').lower() or query in item.get('english_translation', '').lower()]
    word_frequency = len(matches)
    if not matches:
        return jsonify({'message': 'No results found', 'word_frequency': 0}), 404
    return jsonify({'results': matches, 'word_frequency': word_frequency}), 200
# Imports 
# Flask: web framework for building APIs
# SQLAlchemy: ORM for database operations
# Counter: for word frequency analysis
# NLTK: natural language processing toolkit
# re: regular expressions for text cleaning
# json: for loading translation data from .json file
import json
# Load zulu_translation.json data
try:
    with open('zulu_translation.json', encoding='utf-8') as f:
        zulu_data = json.load(f)
except Exception as e:
    zulu_data = {"error": str(e)}

# Add endpoint to serve translations from JSON
# This function returns the loaded translation data as JSON
# Used for the /translations endpoint


# Flask App and Database Setup
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///corpus.db'  # Use SQLite for simplicity
app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # Use Gmail SMTP (change as needed)
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'thandekax06@gmail.com'  # Replace with your email
app.config['MAIL_PASSWORD'] = '0602130178083T_dk'     # Replace with your app password
mail = Mail(app)
db = SQLAlchemy(app)

# Ensure NLTK resources are downloaded (for text processing)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

# --- Database Model ---
# Represents a single entry in the corpus with isiZulu text and its English translation
class CorpusEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    isizulu_text = db.Column(db.String(500), nullable=False)
    english_translation = db.Column(db.String(500), nullable=False)

    def __repr__(self):
        return f"<CorpusEntry(isizulu_text='{self.isizulu_text}', english_translation='{self.english_translation}')>"

# --- User Model ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    fullname = db.Column(db.String(120), nullable=False)
    cell = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


with app.app_context():
    db.create_all()


def clean_text(text):
    """
    Remove punctuation and convert to lowercase.
    This helps standardize text for analysis.
    """
    text = re.sub(r'[^\w\s]', '', text)  # Correct regex: keep word chars and spaces
    return text.lower()

# --- Tokenization Utility ---
def tokenize_text(text):
    """
    Tokenize text into words using NLTK.
    """
    return nltk.word_tokenize(text)

# --- Stopword Removal Utility ---
def remove_stopwords(tokens, language='isizulu'):
    """
    Remove stopwords from a list of tokens.
    Supports both isiZulu and English stopwords.
    """
    if language == 'isizulu':
        #  A basic list of isiZulu stopwords;  expand this significantly for real use.
        isizulu_stopwords = set(['ukuthi', 'kube', 'kuba', 'ngokuba', 'ukuba', 'yokuthi', 'ukuba', 'na'])
        stop_words = isizulu_stopwords.union(set(stopwords.words('english')))  # Include English stopwords as well
    else:
        stop_words = set(stopwords.words('english'))

    return [token for token in tokens if token not in stop_words]

# --- Word Frequency Utility ---
def calculate_word_frequency(text):
    """
    Calculate word frequency in a text.
    Returns a Counter object of word frequencies.
    """
    cleaned_text = clean_text(text)
    tokens = tokenize_text(cleaned_text)
    filtered_tokens = remove_stopwords(tokens)
    return Counter(filtered_tokens)

# --- Collocation Utility ---
def find_collocations(tokens, n=2):
    """
    Find commonly paired words (collocations) in a list of tokens.
    Uses NLTK's BigramCollocationFinder.
    """
    finder = nltk.collocations.BigramCollocationFinder.from_words(tokens)
    return finder.ngram_fd.most_common(20)  # Return top 20 collocations

# --- API endpoint to add a new corpus entry to the database ---
@app.route('/add', methods=['POST'])
def add_entry():
    data = request.get_json()
    isizulu_text = data.get('isizulu_text')
    english_translation = data.get('english_translation')

    # Validate input
    if not isizulu_text or not english_translation:
        return jsonify({'message': 'Both isiZulu text and English translation are required'}), 400

    # Add entry to database
    new_entry = CorpusEntry(isizulu_text=isizulu_text, english_translation=english_translation)
    db.session.add(new_entry)
    db.session.commit()

    return jsonify({'message': 'Entry added successfully'}), 201

# --- API endpoint to search corpus entries by text or translation ---
@app.route('/search', methods=['GET'])
def search_corpus():
    query = request.args.get('query')
    if not query:
        return jsonify({'message': 'Query parameter is required'}), 400

    # Search for entries containing the query in either isiZulu or English
    results = CorpusEntry.query.filter(
        (CorpusEntry.isizulu_text.contains(query)) | (CorpusEntry.english_translation.contains(query))
    ).all()

    if not results:
        return jsonify({'message': 'No results found'}), 404

    # Format output
    output = []
    for result in results:
        output.append({
            'id': result.id,
            'isizulu_text': result.isizulu_text,
            'english_translation': result.english_translation
        })

    return jsonify(output), 200

# --- API endpoint to analyze a specific corpus entry ---
@app.route('/analyze/<int:entry_id>', methods=['GET'])
def analyze_entry(entry_id):
    entry = CorpusEntry.query.get_or_404(entry_id)
    isizulu_text = entry.isizulu_text

    # Word Usage (Example: Displaying the text itself)
    word_usage = isizulu_text

    # Word Frequency
    word_frequency = calculate_word_frequency(isizulu_text)

    # Commonly Paired Words and Phrases (Collocations)
    cleaned_text = clean_text(isizulu_text)
    tokens = tokenize_text(cleaned_text)
    collocations = find_collocations(tokens)

    # Corpus Statistics (Example: Total word count)
    total_word_count = len(tokens)

    # Build analysis dictionary
    analysis = {
        'word_usage': word_usage,
        'word_frequency': dict(word_frequency),
        'collocations': collocations,
        'total_word_count': total_word_count
    }

    return jsonify(analysis), 200

# --- Load zulu_translation.json data and serve via API endpoint ---
with open('zulu_translation.json', encoding='utf-8') as f:
    zulu_data = json.load(f)

# --- API endpoint to get all translations from the JSON file ---
@app.route('/translations', methods=['GET'])
def get_translations():
    return jsonify(zulu_data)


# --- User Signup Endpoint for sidebar.js integration ---
@app.route('/signup', methods=['POST'])
def signup():
    username = request.form.get('username')
    password = request.form.get('password')
    fullname = request.form.get('fullname')
    cell = request.form.get('cell')
    email = request.form.get('email')
    if not all([username, password, fullname, cell, email]):
        return jsonify({'success': False, 'message': 'All fields are required.'}), 400
    if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Username or email already exists.'}), 400
    user = User(username=username, fullname=fullname, cell=cell, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    # Optionally send email here
    return jsonify({'success': True, 'username': username, 'message': 'Signup successful!'}), 201


# --- User Login Endpoint for sidebar.js integration ---
@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        return jsonify({
            'success': True,
            'username': user.username,
            'message': 'Login successful.'
        }), 200
    return jsonify({'success': False, 'message': 'Invalid username or password.'}), 401


# --- Serve sidebar.js as a static file ---
from flask import send_from_directory

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

# --- Run the Flask app ---
if __name__ == '__main__':
    app.run(debug=True)