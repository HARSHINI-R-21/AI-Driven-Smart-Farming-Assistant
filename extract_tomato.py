
import pymupdf
import os

pdf_path = r"source_docs\tomato\Tomato_ICAR_IIVR_01.pdf"
output_path = r"extracted_text\Tomato_ICAR_IIVR_01.txt"

os.makedirs("extracted_text", exist_ok=True)

document = pymupdf.open(pdf_path)

all_text = ""

for page_number, page in enumerate(document, start=1):
    all_text += f"\n\n--- PAGE {page_number} ---\n\n"
    all_text += page.get_text()

with open(output_path, "w", encoding="utf-8") as file:
    file.write(all_text)

print("Tomato PDF extraction completed!")
print("Total pages:", len(document))
print("Output saved at:", output_path)

document.close()
