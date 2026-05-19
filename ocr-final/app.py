import pytesseract
import cv2
import numpy as np
import requests
from flask import Flask, request, render_template, send_file
from PIL import Image
import easyocr
import re
from fpdf import FPDF
from io import BytesIO
from docx import Document
import csv
import io


# Initialize Flask app (this should be done FIRST)
app = Flask(__name__)

# Ensure to set Tesseract path for Windows if needed
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"

# ---------- Your preprocessing and utility functions here ---------- #

# OCR API call function
def call_ocr_api(image_path):
    api_key = "K83315076888957"
    url = "https://api.ocr.space/parse/image"
    with open(image_path, 'rb') as image_file:
        response = requests.post(
            url,
            files={"file": image_file},
            data={"apikey": api_key, "language": "eng"}
        )
    return response.json().get("ParsedResults", [{}])[0].get("ParsedText", "")

# Clean text function
def clean_text(text):
    text = re.sub(r'[^A-Za-z0-9\s.,’"“”\-•\n]', '', text)
    text = re.sub(r'\n+', '\n', text).strip()
    text = text.replace("SCHAUMS", "SCHAUM'S").replace("ouTlines", "outlines")
    text = text.replace("Simplities", "Simplifies").replace("6 Trees", "B Trees")
    text = re.sub(r'•\s*\d+\s*', '• ', text)
    text = re.sub(r'\b(oe|wih|om)\b', '', text)
    return text

# ---------- Routes ---------- #

# Home page route
@app.route('/', methods=['GET', 'POST'])
def index():
    extracted_text = ''
    if request.method == 'POST':
        file = request.files.get('image')
        if file:
            file_path = "temp_image.jpg"
            file.save(file_path)
            extracted_text = call_ocr_api(file_path)
            extracted_text = clean_text(extracted_text)
    return render_template('index.html', extracted_text=extracted_text)


# Export as PDF
@app.route('/export/pdf', methods=['POST'])
def export_pdf():
    text = request.form['text']
    text = text.encode('ascii', 'ignore').decode('ascii')  # Remove non-ascii chars
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for line in text.split('\n'):
        pdf.cell(200, 10, txt=line, ln=True, align='L')
    pdf_bytes = pdf.output(dest='S').encode('latin-1')
    pdf_output = io.BytesIO(pdf_bytes)
    pdf_output.seek(0)
    return send_file(pdf_output, mimetype='application/pdf', as_attachment=True, download_name='extracted_text.pdf')




# Export as Word
@app.route('/export/word', methods=['POST'])
def export_word():
    text = request.form['text']
    doc = Document()
    doc.add_paragraph(text)
    doc_output = BytesIO()
    doc.save(doc_output)
    doc_output.seek(0)
    return send_file(doc_output, as_attachment=True, download_name="extracted_text.docx", mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')


# Export as TXT
@app.route('/export/txt', methods=['POST'])
def export_txt():
    text = request.form['text']
    txt_output = BytesIO()
    txt_output.write(text.encode('utf-8'))
    txt_output.seek(0)
    return send_file(txt_output, as_attachment=True, download_name="extracted_text.txt", mimetype='text/plain')


# Export as CSV
@app.route('/export/csv', methods=['POST'])
def export_csv():
    text = request.form['text']
    csv_output = io.StringIO()  # ✅ Use StringIO for text-based content
    writer = csv.writer(csv_output)
    for line in text.split('\n'):
        writer.writerow([line])  # Write each line as a row
    csv_output.seek(0)
    return send_file(
        io.BytesIO(csv_output.getvalue().encode('utf-8')),  # ✅ Convert to BytesIO with encoding
        mimetype='text/csv',
        as_attachment=True,
        download_name='extracted_text.csv'
    )



# Run the app
if __name__ == '__main__':
    app.run(debug=True)
