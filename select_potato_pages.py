
import re
import os

input_path = r"extracted_text\Potato_Cultivation_ICAR_CPRI_01.txt"
output_path = r"extracted_text\Potato_Selected_Pages.txt"

with open(input_path, "r", encoding="utf-8") as file:
    content = file.read()

pages = re.split(r"\n--- PAGE (\d+) ---\n", content)

# Select the introduction and the main potato cultivation chapters.
selected_ranges = [
    (12, 13),     # Introduction
    (86,152),     # Main potato cultivation chapters
    (158, 161)     # Cultivation chapters and useful annexures
]

selected_text = ""
selected_count = 0

for i in range(1, len(pages), 2):
    pdf_page = int(pages[i])

    if any(start <= pdf_page <= end for start, end in selected_ranges):
        selected_text += f"\n\n--- PDF PAGE {pdf_page} ---\n\n"
        selected_text += pages[i + 1]
        selected_count += 1

os.makedirs("extracted_text", exist_ok=True)

with open(output_path, "w", encoding="utf-8") as file:
    file.write(selected_text)

print("Potato page selection completed!")
print("Total selected PDF pages:", selected_count)
print("Output saved at:", output_path)
