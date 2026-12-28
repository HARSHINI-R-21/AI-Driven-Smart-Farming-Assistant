
import fitz
import os

pdf_path = r"source_docs\wheat\Wheat_Cultivation_ICAR_DWR_01.pdf"
output_path = r"extracted_text\Wheat_Cultivation_ICAR_DWR_01.txt"

os.makedirs("extracted_text", exist_ok=True)

doc = fitz.open(pdf_path)

print("Total PDF pages:", len(doc))

with open(output_path, "w", encoding="utf-8") as file:
    for page_number, page in enumerate(doc, start=1):
        text = page.get_text()
        file.write(f"\n\n===== PDF PAGE {page_number} =====\n\n")
        file.write(text)

doc.close()

print("Extraction completed successfully!")
print("Output file:", output_path)
