import io
import logging
import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from src.api.models.request_models import ReportRequest

try:
    from fpdf import FPDF
except ImportError:
    FPDF = None

router = APIRouter()
logger = logging.getLogger("legal_ai_copilot_api")

@router.post("/report")
async def generate_report(request: ReportRequest):
    if FPDF is None:
        logger.error("Report generation dependency missing: fpdf2")
        raise HTTPException(status_code=500, detail="Report generation dependency is not installed.")

    if not request.review_results:
        raise HTTPException(status_code=400, detail="Review results cannot be empty.")

    buffer = io.BytesIO()
    pdf = FPDF(format='A4')
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font('Helvetica', 'B', 18)
    pdf.cell(0, 12, 'NDA Review Report', new_x='LMARGIN', new_y='NEXT')
    pdf.ln(4)

    pdf.set_font('Helvetica', '', 11)
    width = 0  # 0 indicates the cell will extend up to the right margin
    pdf.multi_cell(width, 6, f'Total Clauses Reviewed: {request.total_clauses}', new_x='LMARGIN', new_y='NEXT')
    pdf.multi_cell(width, 6, f'Filename: {request.filename or "nda_review_report"}', new_x='LMARGIN', new_y='NEXT')
    pdf.ln(4)

    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 7, 'Risk Summary', new_x='LMARGIN', new_y='NEXT')
    pdf.set_font('Helvetica', '', 11)
    for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
        count = request.risk_summary.get(severity, 0)
        pdf.multi_cell(width, 6, f'  {severity}: {count}', new_x='LMARGIN', new_y='NEXT')
    pdf.ln(4)

    for idx, result in enumerate(request.review_results, start=1):
        if pdf.get_y() > 245:
            pdf.add_page()

        pdf.set_font('Helvetica', 'B', 12)
        pdf.cell(0, 7, f'Clause {idx}', new_x='LMARGIN', new_y='NEXT')

        pdf.set_font('Helvetica', 'B', 11)
        pdf.multi_cell(width, 6, 'Clause Text:', new_x='LMARGIN', new_y='NEXT')
        pdf.set_font('Helvetica', '', 10)
        pdf.multi_cell(width, 5, _safe_text(result.get('clause_text', '')), new_x='LMARGIN', new_y='NEXT')
        pdf.ln(2)

        pdf.set_font('Helvetica', 'B', 11)
        pdf.multi_cell(width, 6, 'Analysis:', new_x='LMARGIN', new_y='NEXT')
        pdf.set_font('Helvetica', '', 10)
        pdf.multi_cell(width, 5, _safe_text(result.get('analysis', '')), new_x='LMARGIN', new_y='NEXT')
        pdf.ln(4)

    output_data = pdf.output(dest='S')
    if isinstance(output_data, str):
        output_bytes = output_data.encode('latin-1')
    else:
        output_bytes = bytes(output_data)

    filename = os.path.basename(request.filename) or 'nda_review_report'
    headers = {
        'Content-Disposition': f'attachment; filename="{filename}.pdf"'
    }
    return StreamingResponse(io.BytesIO(output_bytes), media_type='application/pdf', headers=headers)


def _safe_text(value: str) -> str:
    text = str(value or '')
    # Map common smart quotes, dashes, bullets, and ellipses to ASCII equivalents
    replacements = {
        '“': '"', '”': '"', 
        '‘': "'", '’': "'", 
        '—': '-', '–': '-',
        '…': '...', '•': '-',
        '\u200b': '', '\ufeff': ''
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
        
    # Replace anything else that can't be represented in latin-1 with a generic ASCII apostrophe or ? character
    text = text.encode('ascii', errors='replace').decode('ascii')
    
    return text.replace('\r', '').replace('\t', '    ')
