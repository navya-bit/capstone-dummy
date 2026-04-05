import pdfplumber
import os
import re

# --- CONFIGURATION ---
# Path to the cloned repo's documents folder
pdf_source_folder = '/Users/prekshakreddy/Desktop/kleister-nda/documents'
# Path to your new shared output folder
txt_output_folder = '/Users/prekshakreddy/Desktop/kleister-nda/Corpus-TXT-check'

# List of PDF files assigned to you (copy from your tracking sheet)
my_files = [
   "05f3fedb20a022253215e295a6dd6af2.pdf",
  
]

# --- PREPROCESSING FUNCTION ---
def preprocess_text(text):
    # Normalize whitespace: replace multiple spaces/newlines with a single one
    text = re.sub(r'\s+', ' ', text)
    # Remove any lingering form feed characters from page breaks
    text = text.replace('\f', ' ')
    # You can add more specific cleaning rules here if you find common errors
    return text.strip()

# --- MAIN SCRIPT ---
if not os.path.exists(txt_output_folder):
    os.makedirs(txt_output_folder)

for pdf_filename in my_files:
    pdf_path = os.path.join(pdf_source_folder, pdf_filename)
    txt_filename = pdf_filename.replace('.pdf', '.txt')
    txt_path = os.path.join(txt_output_folder, txt_filename)

    full_text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                # Extract text from the page
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"

        # Apply preprocessing to the full extracted text
        cleaned_text = preprocess_text(full_text)

        with open(txt_path, 'w', encoding='utf-8') as txt_file:
            txt_file.write(cleaned_text)

        print(f"Successfully converted and cleaned: {pdf_filename}")
    except Exception as e:
        print(f"Error processing {pdf_filename}: {e}")
