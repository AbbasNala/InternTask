import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import time
from google.genai.errors import ServerError

from pdf_parserer import extract_slides
from Schema import DeckExtraction

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """
You are a precise financial data extractor analyzing a startup pitch deck.
Extract ALL claims related to:
1. revenue (MRR, ARR, or other revenue figures)
2. users (active users, customers, signups, etc.)
3. funding_ask (how much capital the startup is raising)

Rules:
- Convert values to raw base numbers (e.g., "$50K" -> 50000.0, "$1.2M" -> 1200000.0).
- Set basis to "actual" for past/current facts, "projection" for future goals/forecasts, or "unspecified" if unclear.
- Set period to the year/timeframe mentioned (e.g., "2026", "Q3 2026"), or null if none is stated.
- Copy the exact_quote verbatim from the slide text. Do not invent or guess numbers.
"""

def extract_deck_metrics(pdf_path: str) -> DeckExtraction:
    slides = extract_slides(pdf_path)

    # Format slide text clearly so the LLM tracks slide numbers accurately
    formatted_slides = "\n\n".join(
        f"--- Slide {s['slide_number']} ---\n{s['text']}" for s in slides
    )

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=formatted_slides,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.0,
                    response_mime_type="application/json",
                    response_schema=DeckExtraction,
                ),
            )
            break
        except ServerError as e:
            if attempt == 2:
                raise e
            time.sleep(2 * (attempt + 1))  # waits 2s, then 4s


    # Validate the returned JSON back into your Pydantic model
    return DeckExtraction.model_validate_json(response.text)

if __name__ == "__main__":
    result = extract_deck_metrics(r"C:\Users\dahod\OneDrive\Desktop\College_DSCE\Internship\InternTask\SampleDeck.pdf")
    print(result.model_dump_json(indent=2))
