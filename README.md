# Pitch Deck Consistency Auditor

An automated **FastAPI** service that extracts **revenue**, **users**, and **funding ask** claims from startup pitch deck PDFs using **Gemini structured outputs (`pydantic`)**, then flags genuine contradictions using a deterministic Python rule engine.

Built as a focused prototype to reliably audit pitch decks without false positives on **ARR vs. MRR** or **actuals vs. projections**.

---

## Architecture & Pipeline

Rather than asking an LLM to do arithmetic or judge conflicts directly, this project cleanly separates **AI extraction** from **deterministic Python validation**:

```text
PDF Upload (FastAPI)
   │
   ▼  pdf_parser.py (PyMuPDF)
Slide-tagged plain text ([{"slide_number": 1, "text": "..."}])
   │
   ▼  extractor.py (Gemini API + Pydantic Schema)
Structured JSON (DeckExtraction: lists of MetricClaim objects)
   │
   ▼  rules.py (Pure Python — NO AI)
Final Audit Report (conflicts_found, exact conflicts & reasons)
```

### How Each Stage Works

1. **PDF Parsing (`pdf_parser.py`):** Uses `PyMuPDF` (`get_text("text")`) to read the PDF page by page while preserving each `slide_number`. This keeps token usage low and avoids low-level layout noise from `get_text("dict")`.
2. **Structured Extraction (`schemas.py` & `extractor.py`):**
   - Defines two strict Pydantic models: `MetricClaim` (single claim with `value`, `metric_type`, `basis`, `period`, `slide_number`, and `exact_quote`) and `DeckExtraction` (`revenue`, `users`, `funding_ask` lists).
   - Calls `gemini-3.5-flash-lite` with `temperature=0.0` and `response_schema=DeckExtraction` so the LLM returns deterministic, quote-grounded JSON matching the exact schema.
   - Includes retry backoff handling for transient `503 UNAVAILABLE` API spikes.
3. **Deterministic Rule Engine (`rules.py`):**
   - **Rule 1 — ARR vs. MRR Reconciliation:** Converts `MRR × 12` to an annual basis before comparing against `ARR`, using a `15%` tolerance (`TOLERANCE = 0.15`) to account for rounding.
   - **Rule 2 — Actuals vs. Projections:** Skips comparing any `actual` claim against a `projection` claim so future targets are never flagged as conflicts against current traction.
   - **Timeframe Awareness:** Only compares claims from matching periods (e.g., `Y1` vs. `Y1`).
   - **Real Contradictions:** Flags pairs whose normalized values differ by more than `15%`, returning both claims with their `slide_number` and `exact_quote`.
4. **API Layer (`main.py`):** Wraps the pipeline in a FastAPI `POST /audit-deck` endpoint that validates PDF uploads, writes bytes to a temporary file (`delete=False`), runs extraction and auditing, and guarantees cleanup inside a `finally` block.

---

## Project Structure

```text
├── main.py                  # FastAPI app exposing POST /audit-deck and /docs UI
├── pdf_parser.py            # Slide-by-slide PDF text extraction (PyMuPDF)
├── schemas.py               # Pydantic data contracts (MetricClaim, DeckExtraction)
├── extractor.py             # Gemini API structured extraction with retry logic
├── rules.py                 # Deterministic conflict checker (pure Python)
├── test_rules.py            # Unit test covering ARR/MRR, actual/projection, and real conflicts
├── sample_data/
│   └── SampleDeck.pdf       # Sample 11-slide startup pitch deck for instant testing
├── sample_output.json       # Real API output generated from SampleDeck.pdf
├── .env.example             # Environment variable template
├── .gitignore               # Ignores venv/, .env, __pycache__/
└── requirements.txt         # Project dependencies
```

---

## Setup & Execution (For New Users)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd <your-repo-folder>
```

### 2. Create & Activate a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

_(Core packages: `fastapi`, `uvicorn`, `python-multipart`, `pymupdf`, `pydantic`, `python-dotenv`, `google-genai`.)_

### 4. Configure Your API Key

Copy `.env.example` to `.env` and add your Gemini API key:

```bash
cp .env.example .env
```

Inside `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Run the FastAPI Server

```bash
uvicorn main:app --reload
```

Open **`http://127.0.0.1:8000/docs`** in your browser:

1. Expand **`POST /audit-deck`** → click **Try it out**.
2. Upload **`sample_data/SampleDeck.pdf`** (or any startup pitch deck PDF).
3. Click **Execute** to inspect the structured JSON audit report.

### 6. Verify the Rule Engine (Optional, No API Key Needed)

Run the standalone unit test to verify that `ARR vs. MRR` and `actual vs. projection` are skipped while real contradictions are flagged:

```bash
python test_rules.py
```

---

## Real Sample Output (`SampleDeck.pdf`)

Below is the actual JSON response returned by `POST /audit-deck` on the included 11-slide `SampleDeck.pdf` (**0 conflicts found**, confirming zero false positives across consistent projections and repeated funding asks):

```json
{
  "extracted_claims": {
    "revenue": [
      {
        "value": 2440000,
        "metric_type": "ARR",
        "basis": "projection",
        "period": "Y1",
        "slide_number": 9,
        "exact_quote": "24.4"
      },
      {
        "value": 9590000,
        "metric_type": "ARR",
        "basis": "projection",
        "period": "Y2",
        "slide_number": 9,
        "exact_quote": "95.9"
      },
      {
        "value": 29100000,
        "metric_type": "ARR",
        "basis": "projection",
        "period": "Y3",
        "slide_number": 9,
        "exact_quote": "291"
      },
      {
        "value": 59850000,
        "metric_type": "ARR",
        "basis": "projection",
        "period": "Y4",
        "slide_number": 9,
        "exact_quote": "598.5"
      },
      {
        "value": 101400000,
        "metric_type": "ARR",
        "basis": "projection",
        "period": "Y5",
        "slide_number": 9,
        "exact_quote": "1014"
      }
    ],
    "users": [
      {
        "value": 5,
        "metric_type": "users",
        "basis": "projection",
        "period": "Months 0-6",
        "slide_number": 8,
        "exact_quote": "5"
      },
      {
        "value": 40,
        "metric_type": "users",
        "basis": "projection",
        "period": "Months 7-12",
        "slide_number": 8,
        "exact_quote": "40"
      },
      {
        "value": 150,
        "metric_type": "users",
        "basis": "projection",
        "period": "Year 2",
        "slide_number": 8,
        "exact_quote": "150"
      },
      {
        "value": 450,
        "metric_type": "users",
        "basis": "projection",
        "period": "Year 3",
        "slide_number": 8,
        "exact_quote": "450"
      },
      {
        "value": 1500,
        "metric_type": "users",
        "basis": "projection",
        "period": "Years 4-5",
        "slide_number": 8,
        "exact_quote": "1,500"
      },
      {
        "value": 40,
        "metric_type": "users",
        "basis": "projection",
        "period": "Y1",
        "slide_number": 9,
        "exact_quote": "40"
      },
      {
        "value": 150,
        "metric_type": "users",
        "basis": "projection",
        "period": "Y2",
        "slide_number": 9,
        "exact_quote": "150"
      },
      {
        "value": 450,
        "metric_type": "users",
        "basis": "projection",
        "period": "Y3",
        "slide_number": 9,
        "exact_quote": "450"
      },
      {
        "value": 900,
        "metric_type": "users",
        "basis": "projection",
        "period": "Y4",
        "slide_number": 9,
        "exact_quote": "900"
      },
      {
        "value": 1500,
        "metric_type": "users",
        "basis": "projection",
        "period": "Y5",
        "slide_number": 9,
        "exact_quote": "1,500"
      }
    ],
    "funding_ask": [
      {
        "value": 20000000,
        "metric_type": "funding_ask",
        "basis": "projection",
        "period": null,
        "slide_number": 1,
        "exact_quote": "Seed round: ₹2 crore"
      },
      {
        "value": 20000000,
        "metric_type": "funding_ask",
        "basis": "projection",
        "period": null,
        "slide_number": 11,
        "exact_quote": "₹2 crore seed for 15% equity (₹13.3 crore post-money)"
      }
    ]
  },
  "conflicts_found": 0,
  "conflicts": []
}
```

---

## Design Note: Why No RAG / Vector Database Here?

A typical 10–15 slide pitch deck fits comfortably inside modern LLM context windows in a single pass, giving the model **full cross-slide visibility** without risking missed metrics during chunk retrieval. When scaling this system to **multi-document startup data rooms** or investor Q&A across hundreds of decks, **RAG + embeddings + a vector store (ChromaDB/FAISS)** becomes the right next architectural layer.

## My Role

Solo developer — built the PyMuPDF slide extractor, Pydantic schemas, Gemini structured extraction pipeline with retry logic, deterministic Python rule engine, FastAPI endpoint, unit test, and documentation.
