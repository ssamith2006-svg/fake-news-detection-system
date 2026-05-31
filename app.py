import os
import json
import urllib.request
import re
from flask import Flask, render_template, request, jsonify, send_file
from io import BytesIO
import pandas as pd
from model import FakeNewsModelManager
from database import init_db, save_prediction, get_history, clear_history

app = Flask(__name__)
model_manager = FakeNewsModelManager()

# Ensure database is initialized on startup
init_db()

def extract_text_from_url(url):
    """
    Extracts text content from `<p>` tags of a URL using standard Python libraries to avoid external dependencies.
    """
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8', errors='ignore')
            
        # Extract title
        title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
        title = title_match.group(1) if title_match else "Extracted Article"
        
        # Extract paragraph texts
        paragraphs = re.findall(r'<p[^>]*>(.*?)</p>', html, re.DOTALL)
        
        # Clean paragraph HTML tags and join
        cleaned_paragraphs = []
        for p in paragraphs:
            # Strip inline tags
            text = re.sub(r'<[^>]+>', '', p)
            # Normalize whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            if len(text) > 40:  # Ignore short fragments
                cleaned_paragraphs.append(text)
                
        article_text = " ".join(cleaned_paragraphs[:10])  # limit to first 10 paragraphs
        
        return title, article_text
        
    except Exception as e:
        raise ValueError(f"Failed to scrape URL: {str(e)}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    if not data or 'news_text' not in data:
        return jsonify({'error': 'No news text provided'}), 400
        
    news_text = data['news_text'].strip()
    model_name = data.get('model_name', 'logistic_regression')
    
    if len(news_text) < 15:
        return jsonify({'error': 'News content is too short to evaluate. Please enter at least 15 characters.'}), 400
        
    try:
        result = model_manager.predict(news_text, model_name)
        if 'error' in result:
            return jsonify({'error': result['error']}), 400
            
        # Log to Database
        save_prediction(
            news_text=news_text[:500],  # Store a preview snippet in logs
            prediction=result['prediction'],
            confidence=result['confidence'],
            model_used=model_name
        )
        
        return jsonify(result)
        
    except FileNotFoundError:
        return jsonify({
            'error': 'Model weights not trained yet. Please run training pipeline first.'
        }), 500
    except Exception as e:
        return jsonify({'error': f"Prediction error: {str(e)}"}), 500

@app.route('/predict-url', methods=['POST'])
def predict_url():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'No URL provided'}), 400
        
    url = data['url'].strip()
    model_name = data.get('model_name', 'logistic_regression')
    
    if not url.startswith('http://') and not url.startswith('https://'):
        return jsonify({'error': 'Invalid URL format. Please start with http:// or https://'}), 400
        
    try:
        title, text = extract_text_from_url(url)
        
        if len(text) < 20:
            return jsonify({'error': 'Could not extract sufficient text content from this website.'}), 400
            
        # Run prediction on the extracted content
        result = model_manager.predict(text, model_name)
        if 'error' in result:
            return jsonify({'error': result['error']}), 400
            
        # Log to Database
        save_prediction(
            news_text=f"[URL: {url}] {title} - {text[:200]}",
            prediction=result['prediction'],
            confidence=result['confidence'],
            model_used=model_name
        )
        
        # Add extracted details to response
        result['url_title'] = title
        result['extracted_text_preview'] = text[:300] + "..."
        result['url'] = url
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': f"Failed to extract or analyze URL: {str(e)}"}), 500

@app.route('/dashboard')
def dashboard():
    metrics_path = 'static/model_metrics.json'
    metrics = {}
    
    if os.path.exists(metrics_path):
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
            
    return render_template('dashboard.html', metrics=metrics)

@app.route('/compare')
def compare():
    metrics_path = 'static/model_metrics.json'
    metrics = {}
    
    if os.path.exists(metrics_path):
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
            
    return render_template('compare.html', metrics=metrics)

@app.route('/history')
def history():
    history_logs = get_history()
    return render_template('history.html', history=history_logs)

@app.route('/clear-history', methods=['POST'])
def clear():
    clear_history()
    return jsonify({'status': 'success'})

@app.route('/export')
def export_csv():
    try:
        logs = get_history()
        if not logs:
            # Create an empty template if no logs exist yet
            logs = [{'id': '', 'timestamp': '', 'news_text': 'No records found', 'prediction': '', 'confidence': '', 'model_used': ''}]
            
        df = pd.DataFrame(logs)
        # Reorder/rename columns for premium reporting
        df = df[['timestamp', 'model_used', 'prediction', 'confidence', 'news_text']]
        df.columns = ['Timestamp', 'Model Used', 'Classification', 'Confidence Score', 'Analyzed Text Snippet']
        
        # Output as streaming file attachment
        output = BytesIO()
        df.to_csv(output, index=False, encoding='utf-8')
        output.seek(0)
        
        return send_file(
            output,
            mimetype='text/csv',
            as_attachment=True,
            download_name='fake_news_prediction_report.csv'
        )
    except Exception as e:
        return f"Error exporting records: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
