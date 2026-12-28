
import re
import os

input_path = r"extracted_text\Potato_Selected_Pages.txt"
output_path = r"extracted_text\Potato_Curated_Text.txt"

with open(input_path, "r", encoding="utf-8") as file:
    content = file.read()

parts = re.split(r"\n--- PDF PAGE (\d+) ---\n", content)

# Store each PDF page separately
pages = {}

for i in range(1, len(parts), 2):
    pdf_page = int(parts[i])
    pages[pdf_page] = parts[i + 1].strip()

# Topic name, PDF page range, and region information
topics = [
    ("Introduction", 12, 13, "Not specified in source"),
    ("Soil Requirements", 86, 88, "General"),
    ("Field Preparation", 89, 90, "Hills, plateau and plains"),
    ("Seed and Planting", 91, 94, "Hills, plateau and plains"),
    ("Potato-Based Crop Module", 95, 113,
     "Multiple agro-ecological zones"),
    ("Nutrient Management", 114, 119, "Not specified in source"),
    ("Weed Management", 120, 124, "Not specified in source"),
    ("Water Management", 125, 128, "Not specified in source"),
    ("Pest Management", 129, 137, "Not specified in source"),
    ("Disease Management", 138, 147, "Not specified in source"),
    ("Harvest and Post-Harvest Management", 148, 149,
     "Not specified in source"),
    ("Potato Storage", 150, 151, "Not specified in source"),
    ("Miscellaneous", 152, 152, "Not specified in source"),
    ("Potato Tuber Composition", 158, 158,
     "Not specified in source"),
    ("Regional Potato Cultivation Practices", 159, 161,
     "Zone-wise; states listed in source")
]

os.makedirs("extracted_text", exist_ok=True)

with open(output_path, "w", encoding="utf-8") as output:
    output.write(
        "POTATO CURATED AGRICULTURAL KNOWLEDGE DATASET\n"
        "Source: Good Agricultural Practices (GAP) for "
        "Production of Potato Crop\n"
        "Publisher: ICAR-Central Potato Research Institute\n"
        "Source file: Potato_Cultivation_ICAR_CPRI_01.pdf\n"
    )

    total_topic_pages = 0

    for topic, start, end, region in topics:
        available_pages = [
            page for page in range(start, end + 1)
            if page in pages
        ]

        if not available_pages:
            continue

        output.write("\n\n" + "=" * 70 + "\n")
        output.write("TOPIC: " + topic + "\n")
        output.write("REGION: " + region + "\n")
        output.write(
            "SOURCE PDF PAGES: "
            + ", ".join(map(str, available_pages))
            + "\n"
        )
        output.write("=" * 70 + "\n")

        for page in available_pages:
            output.write(
                f"\n\n--- SOURCE PDF PAGE {page} ---\n\n"
            )
            output.write(pages[page])

        total_topic_pages += len(available_pages)

print("Potato curation completed!")
print("Total topic sections:", len(topics))
print("Total pages included:", total_topic_pages)
print("Output saved at:", output_path)
