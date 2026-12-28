
import pymupdf
import os

# Potato PDF input location
pdf_path = r"source_docs\potato\Potato_Cultivation_ICAR_CPRI_01.pdf"

# Potato text output location
output_path = r"extracted_text\Potato_Cultivation_ICAR_CPRI_01.txt"

# Create output folder if necessary
os.makedirs("extracted_text", exist_ok=True)

# Open and extract PDF text
document = pymupdf.open(pdf_path)

all_text = ""

for page_number, page in enumerate(document, start=1):
    all_text += f"\n\n--- PAGE {page_number} ---\n\n"
    all_text += page.get_text()

# Save extracted text
with open(output_path, "w", encoding="utf-8") as file:
    file.write(all_text)

print("Potato PDF text extraction completed!")
print("Total pages:", len(document))
print("Output saved at:", output_path)

document.close()
