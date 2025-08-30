from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
import google.generativeai as genai
import tempfile
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend-backend communication

# Configure AI model (replace with your actual API key)
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
model = genai.GenerativeModel('gemini-pro')

@app.route('/api/upload-pdf', methods=['POST'])
def upload_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save and process PDF
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
        file.save(temp_file.name)
        text = extract_text_from_pdf(temp_file.name)
        os.unlink(temp_file.name)
    
    return jsonify({'text': text})

def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

@app.route('/api/ask-question', methods=['POST'])
def ask_question():
    data = request.get_json()
    question = data.get('question')
    context = data.get('context', '')
    
    # Use AI model to generate answer
    prompt = f"Based on the following context: {context[:3000]}\n\nAnswer this question: {question}"
    response = model.generate_content(prompt)
    
    return jsonify({'answer': response.text})

if __name__ == '__main__':
    app.run(debug=True, port=5000)