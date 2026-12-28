
import fitz
import os

pdf_path = r"source_docs\wheat\Wheat_Cultivation_ICAR_DWR_01.pdf"
output_path = r"extracted_text\Wheat_Selected_Pages.txt"

selected_pages = range(6, 40)

os.makedirs("extracted_text", exist_ok=True)

doc = fitz.open(pdf_path)

with open(output_path, "w", encoding="utf-8") as file:
    for pdf_page in selected_pages:
        page = doc[pdf_page - 1]
        text = page.get_text()

        file.write(f"\n\n===== PDF PAGE {pdf_page} =====\n\n")
        file.write(text)

doc.close()

print("Selected pages extracted successfully!")
print("PDF pages selected:", len(selected_pages))
print("Output:", output_path)
