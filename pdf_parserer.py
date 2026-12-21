import pymupdf  # PyMuPDF

def extract_slides(pdf_path: str) -> list[dict]:
    doc = pymupdf.open(pdf_path)
    slides = []

    for i, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        # text = page.get_text("dict")["blocks"]
        slides.append({
            "slide_number": i,
            "text": text
        })

    doc.close()
    return slides

# Quick test
if __name__ == "__main__":
    data = extract_slides(r"C:\Users\dahod\OneDrive\Desktop\College_DSCE\Internship\InternTask\SampleDeck.pdf")
    for slide in data:
        print(f"--- Slide {slide['slide_number']} ---")
        print(slide["text"])
    # print(data)