import os
import tempfile
from fastapi import FastAPI, File, HTTPException, UploadFile

from extractor import extract_deck_metrics
from rules import audit_extraction

app = FastAPI(
    title="Pitch Deck Consistency Auditor",
    description="Extracts revenue, users, and funding ask from startup pitch deck PDFs and flags real inconsistencies while ignoring ARR/MRR and actual/projection pairs.",
    version="1.0.0",
)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Pitch Deck Auditor API is running"}

@app.post("/audit-deck")
async def audit_deck(file: UploadFile = File(...)):
    # 1. Basic validation: accept only PDF files
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    tmp_path = None
    try:
        # 2. Save the uploaded file temporarily so PyMuPDF can read it
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        # 3. Run your Day 2 pipeline
        extraction = extract_deck_metrics(tmp_path)
        audit_result = audit_extraction(extraction)
        return audit_result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

    finally:
        # 4. Always delete the temp file after processing
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
