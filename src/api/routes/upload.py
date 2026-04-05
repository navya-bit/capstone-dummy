import os
import re
import tempfile
import logging
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from src.api.models.response_models import UploadResponse

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

router = APIRouter()
logger = logging.getLogger("legal_ai_copilot_api")

# Clause type detection keywords
CLAUSE_KEYWORDS = [
    (re.compile(r"confidential", re.I), "Definition of Confidential Information"),
    (re.compile(r"term|duration|expire", re.I), "Term of Confidentiality"),
    (re.compile(r"governing law|jurisdiction", re.I), "Governing Law"),
    (re.compile(r"return|destroy|destruction", re.I), "Return or Destruction"),
    (re.compile(r"exclusion|carve", re.I), "Exclusions"),
    (re.compile(r"use|purpose|solely", re.I), "Permitted Use"),
    (re.compile(r"affiliate|subsidiary", re.I), "Affiliates"),
]

# Clause splitting regex patterns
CLAUSE_SPLIT_PATTERNS = [
    r"(?m)^\s*(?:Section|ARTICLE|Article)?\s*\d+[\.:\)]",  # Section 1, ARTICLE I, 1., 2:
    r"(?m)^[A-Z\s]{5,}(?=\n)",  # ALL CAPS headings
]

@router.post("/upload", response_model=UploadResponse)
async def upload_contract(file: UploadFile = File(...)):
    """
    Accepts a PDF or TXT NDA contract, extracts and splits into clauses, detects clause types.
    - Accepts: multipart/form-data with file field
    - Returns: UploadResponse
    """
    if not file.filename.lower().endswith(('.pdf', '.txt')):
        logger.error(f"Rejected file type: {file.filename}")
        raise HTTPException(status_code=400, detail="Only .pdf and .txt files are supported.")

    # Save to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    logger.info(f"Saved upload to {tmp_path}")

    try:
        if file.filename.lower().endswith('.txt'):
            with open(tmp_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
        elif file.filename.lower().endswith('.pdf'):
            if fitz is None:
                raise HTTPException(status_code=500, detail="PyMuPDF (fitz) is not installed.")
            doc = fitz.open(tmp_path)
            text = "\n".join(page.get_text() for page in doc)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Split into clauses
        clauses = split_into_clauses(text)
        # Detect clause types
        clause_dicts = []
        for clause in clauses:
            ctype = detect_clause_type(clause)
            clause_dicts.append({
                "clause_type": ctype,
                "text": clause,
                "char_count": len(clause)
            })
        response = UploadResponse(
            filename=file.filename,
            clauses_extracted=len(clause_dicts),
            clauses=clause_dicts,
            message="File processed successfully."
        )
        logger.info(f"/api/upload success: {file.filename}, {len(clause_dicts)} clauses")
        return response
    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        raise HTTPException(status_code=500, detail=str(e) or "Error processing file.")
    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass

def split_into_clauses(text: str) -> List[str]:
    pattern = "|".join(p.replace('(?m)', '') for p in CLAUSE_SPLIT_PATTERNS)
    splits = re.split(pattern, text, flags=re.MULTILINE)
    clauses = [c.strip() for c in splits if len(c.strip()) >= 50]
    clauses = [c[:5000] for c in clauses]
    return clauses

def detect_clause_type(clause: str) -> str:
    for regex, ctype in CLAUSE_KEYWORDS:
        if regex.search(clause):
            return ctype
    return "Unrecognized"
