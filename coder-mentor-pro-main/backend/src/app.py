"""
Code Review Assistant - Main Flask Application
An AI-powered code review system that analyzes code for structure, readability, and best practices.
"""

import os, sys
import re
from html import escape
from flask import Flask, request, render_template, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from models.code_analyzer import CodeAnalyzer
from models.llm_integration import LLMIntegration
import logging
import json
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
# Enable CORS for development
CORS(app, resources={r"/api/*": {"origins": "*"}, r"/upload": {"origins": "*"}, r"/review/*": {"origins": "*"}})

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['REPORTS_FOLDER'] = 'reports'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    'py', 'js', 'java', 'cpp', 'c', 'h', 'hpp', 'cs', 'php', 'rb', 'go',
    'rs', 'swift', 'kt', 'scala', 'ts', 'jsx', 'tsx', 'vue', 'html', 'css'
}

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def ensure_directories():
    """Ensure upload and reports directories exist."""
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['REPORTS_FOLDER'], exist_ok=True)

# Initialize components
ensure_directories()
code_analyzer = CodeAnalyzer()
llm_integration = LLMIntegration()

def format_llm_review(review: dict) -> dict:
    """
    Parses the LLM review text (Markdown) into semantic HTML with 
    Tailwind CSS classes for beautiful, readable rendering.
    """
    out = dict(review)
    text = review.get('review_text') or review.get('review') or ''
    if not isinstance(text, str):
        text = str(text)

    lines = text.split('\n')
    html_parts = []
    
    # States
    in_list = False
    in_code_block = False
    list_type = None # 'ul' or 'ol'

    for line in lines:
        stripped = line.strip()

        # --- 1. Handle Code Blocks (```) ---
        if stripped.startswith('```'):
            if in_code_block:
                # End of code block
                html_parts.append('</code></pre></div>')
                in_code_block = False
            else:
                # Start of code block
                # Close any open lists first
                if in_list:
                    html_parts.append('</ul>' if list_type == 'ul' else '</ol>')
                    in_list = False
                
                html_parts.append('<div class="my-4 rounded-lg overflow-hidden bg-slate-900 text-slate-50"><pre class="p-4 overflow-x-auto"><code class="font-mono text-sm">')
        # Respect PORT and FLASK_DEBUG environment variables so the app can run
        # correctly in Railway or other hosts. When using gunicorn (recommended)
        # the server is started by the process manager and this block is not used.
        port = int(os.environ.get('PORT', os.environ.get('FLASK_RUN_PORT', 5001)))
        debug_env = os.environ.get('FLASK_DEBUG', 'False').lower() in ('1', 'true', 'yes')
        app.run(debug=debug_env, host='0.0.0.0', port=port)

        if in_code_block:
            # Escape HTML inside code blocks to prevent rendering tags
            html_parts.append(escape(line) + '\n')
            continue

        # --- 2. Handle Empty Lines ---
        if not stripped:
            if in_list:
                html_parts.append('</ul>' if list_type == 'ul' else '</ol>')
                in_list = False
            continue

        # --- 3. Handle Headers (###, ##) ---
        if stripped.startswith('### '):
            if in_list: html_parts.append('</ul>' if list_type == 'ul' else '</ol>'); in_list = False
            content = escape(stripped[4:])
            html_parts.append(f'<h3 class="text-lg font-semibold text-foreground mt-6 mb-3">{content}</h3>')
            
        elif stripped.startswith('## '):
            if in_list: html_parts.append('</ul>' if list_type == 'ul' else '</ol>'); in_list = False
            content = escape(stripped[3:])
            html_parts.append(f'<h2 class="text-xl font-bold text-primary mt-8 mb-4 pb-2 border-b border-border">{content}</h2>')
        
        elif stripped.startswith('# '):
            if in_list: html_parts.append('</ul>' if list_type == 'ul' else '</ol>'); in_list = False
            content = escape(stripped[2:])
            html_parts.append(f'<h1 class="text-2xl font-bold text-foreground mt-8 mb-6">{content}</h1>')

        # --- 4. Handle Lists ---
        # Bullet points (* or -)
        elif stripped.startswith('* ') or stripped.startswith('- '):
            if not in_list or list_type != 'ul':
                if in_list: html_parts.append('</ol>') # Close mismatched list
                html_parts.append('<ul class="list-disc list-outside ml-6 space-y-2 mb-4 text-muted-foreground">')
                in_list = True
                list_type = 'ul'
            
            content = escape(stripped[2:])
            # Bold formatting
            content = re.sub(r'\*\*(.*?)\*\*', r'<span class="font-bold text-foreground">\1</span>', content)
            # Inline code formatting
            content = re.sub(r'`(.*?)`', r'<code class="bg-muted px-1.5 py-0.5 rounded font-mono text-sm text-foreground">\1</code>', content)
            html_parts.append(f'<li class="pl-1">{content}</li>')

        # Numbered lists (1. )
        elif re.match(r'^\d+\.\s', stripped):
            if not in_list or list_type != 'ol':
                if in_list: html_parts.append('</ul>') # Close mismatched list
                html_parts.append('<ol class="list-decimal list-outside ml-6 space-y-2 mb-4 text-muted-foreground">')
                in_list = True
                list_type = 'ol'
            
            match = re.match(r'^(\d+)\.\s(.*)', stripped)
            content = escape(match.group(2))
            
            content = re.sub(r'\*\*(.*?)\*\*', r'<span class="font-bold text-foreground">\1</span>', content)
            content = re.sub(r'`(.*?)`', r'<code class="bg-muted px-1.5 py-0.5 rounded font-mono text-sm text-foreground">\1</code>', content)
            html_parts.append(f'<li class="pl-1">{content}</li>')

        # --- 5. Standard Paragraphs ---
        else:
            if in_list: 
                html_parts.append('</ul>' if list_type == 'ul' else '</ol>')
                in_list = False
            
            content = escape(stripped)
            content = re.sub(r'\*\*(.*?)\*\*', r'<span class="font-bold text-foreground">\1</span>', content)
            content = re.sub(r'`(.*?)`', r'<code class="bg-muted px-1.5 py-0.5 rounded font-mono text-sm text-foreground">\1</code>', content)
            
            html_parts.append(f'<p class="mb-4 leading-7 text-muted-foreground">{content}</p>')

    # Cleanup at end
    if in_list:
        html_parts.append('</ul>' if list_type == 'ul' else '</ol>')
    if in_code_block:
        html_parts.append('</code></pre></div>')

    out['review_html'] = "\n".join(html_parts)

    # --- Clean up Suggestions (And Format them) ---
    suggestions = review.get('suggestions')
    cleaned_suggestions = []
    
    # Helper to format a single suggestion line (bold/code)
    def format_suggestion_line(s):
        s = str(s).strip()
        # Remove leading bullets or numbers if the LLM included them
        s = re.sub(r'^[-*]\s+', '', s)
        s = re.sub(r'^\d+\.\s+', '', s)
        # Escape HTML characters first
        s = escape(s)
        # Apply Bold formatting
        s = re.sub(r'\*\*(.*?)\*\*', r'<span class="font-bold text-foreground">\1</span>', s)
        # Apply Code formatting
        s = re.sub(r'`(.*?)`', r'<code class="bg-muted px-1.5 py-0.5 rounded font-mono text-sm text-foreground">\1</code>', s)
        return s

    if not suggestions:
        # Extract from text if missing (simple heuristic)
        for line in lines:
            if line.strip().startswith('*') and any(x in line.lower() for x in ['suggest', 'recommend', 'consider', 'fix']):
                cleaned_suggestions.append(format_suggestion_line(line))
    elif isinstance(suggestions, list):
        for s in suggestions:
            # Filter out headers that might have accidentally been caught
            if str(s).strip().startswith('#'):
                continue
            formatted = format_suggestion_line(s)
            if formatted:
                cleaned_suggestions.append(formatted)
                
    out['suggestions'] = cleaned_suggestions
    
    return out

@app.route('/')
def index():
    """Main dashboard page."""
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    dist_path = os.path.join(project_root, 'dist')
    dist_index = os.path.join(dist_path, 'index.html')

    if os.path.exists(dist_index):
        return send_from_directory(dist_path, 'index.html')

    try:
        return render_template('index.html')
    except Exception:
        frontend_index = os.path.join(project_root, 'index.html')
        if os.path.exists(frontend_index):
            return send_from_directory(project_root, 'index.html')
        return jsonify({'message': 'Code Review Assistant API', 'status': 'ready'})

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    """Handle file upload and code review."""
    if request.method == 'GET':
        return render_template('upload.html')

    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not supported'}), 400

    try:
        original_filename = secure_filename(file.filename)
        timestamp = code_analyzer.get_timestamp()
        saved_filename = f"{timestamp}_{original_filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
        file.save(filepath)

        with open(filepath, 'r', encoding='utf-8') as f:
            code_content = f.read()

        # Analyze the code
        analysis_result = code_analyzer.analyze_code(code_content, original_filename)

        # Get LLM review
        llm_review_raw = llm_integration.get_code_review(code_content, original_filename)

        # Format the review for HTML display
        llm_review = format_llm_review(llm_review_raw)

        review_result = {
            'original_filename': original_filename,
            'saved_filename': saved_filename,
            'saved_path': filepath,
            'analysis': analysis_result,
            'llm_review': llm_review,
            'timestamp': timestamp
        }

        report_filename = f"review_{saved_filename}_{timestamp}.json"
        report_path = os.path.join(app.config['REPORTS_FOLDER'], report_filename)

        with open(report_path, 'w') as f:
            json.dump(review_result, f, indent=2)

        review_result['filename'] = original_filename
        review_result['report_filename'] = report_filename

        return jsonify({'success': True, 'report': review_result, 'report_filename': report_filename})

    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/review/<report_filename>')
def view_review(report_filename):
    """View a specific review report."""
    try:
        safe_name = os.path.basename(report_filename)
        report_path = os.path.join(app.config['REPORTS_FOLDER'], safe_name)
        if not os.path.exists(report_path):
            return jsonify({'error': 'Report not found'}), 404

        with open(report_path, 'r') as f:
            report_data = json.load(f)

        return jsonify({'success': True, 'report': report_data})

    except Exception as e:
        logger.error(f"Error loading report: {str(e)}")
        return jsonify({'error': 'Error loading report'}), 500

@app.route('/api/health')
def health_check():
    return jsonify({'status': 'healthy', 'service': 'Code Review Assistant'})

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 413

# Serve production-built frontend
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DIST_PATH = os.path.join(project_root, 'dist')

if os.path.isdir(DIST_PATH):
    @app.route('/<path:filename>')
    def serve_dist_file(filename):
        if filename.startswith(('api/', 'upload', 'review')):
            return jsonify({'error': 'Not found'}), 404

        full_path = os.path.join(DIST_PATH, filename)
        if os.path.exists(full_path) and os.path.isfile(full_path):
            return send_from_directory(DIST_PATH, filename)

        index_file = os.path.join(DIST_PATH, 'index.html')
        if os.path.exists(index_file):
            return send_from_directory(DIST_PATH, 'index.html')

        return jsonify({'error': 'Not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)