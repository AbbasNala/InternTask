import json
from extractor import extract_deck_metrics
from rules import audit_extraction

if __name__ == "__main__":
    extraction = extract_deck_metrics(r"C:\Users\dahod\OneDrive\Desktop\College_DSCE\Internship\InternTask\SampleDeck.pdf")
    audit = audit_extraction(extraction)

    with open("sample_output.json", "w") as f:
        json.dump(audit, f, indent=2)

    print(json.dumps(audit, indent=2))
