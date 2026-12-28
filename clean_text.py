
import re
import os

input_file = "extracted_text/Rice_Cultivation_ICAR_01.txt"
output_file = "extracted_text/Rice_Cultivation_ICAR_01_cleaned.txt"

with open(input_file, "r", encoding="utf-8") as file:
    text = file.read()

# Remove unnecessary spaces
text = re.sub(r"[ \t]+", " ", text)

# Remove excessive blank lines
text = re.sub(r"\n{3,}", "\n\n", text)

# Remove spaces at the beginning and end
text = text.strip()

with open(output_file, "w", encoding="utf-8") as file:
    file.write(text)

print("Text cleaning completed!")
print("Cleaned text saved at:", output_file)
print("Total characters:", len(text))
