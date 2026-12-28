
import pymupdf
import os

pdf_path = r"source_docs\tomato\Tomato_ICAR_IIVR_01.pdf"
output_path = r"extracted_text\Tomato_Selected_Pages.txt"

# PDF page numbers (1-based)
selected_pages = [59, 91, 132, 152, 198, 267]

document = pymupdf.open(pdf_path)

os.makedirs("extracted_text", exist_ok=True)

with open(output_path, "w", encoding="utf-8") as file:
    for page_number in selected_pages:
        page = document[page_number - 1]

        file.write(f"\n\n========== PDF PAGE {page_number} ==========\n\n")
        file.write(page.get_text())

document.close()

print("Selected tomato pages extracted!")
print("Pages extracted:", len(selected_pages))
print("Saved at:", output_path)
