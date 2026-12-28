
import re
import json
from pathlib import Path

input_file = Path("extracted_text/Tomato_Curated_Text.txt")
output_file = Path("chunked_data/tomato_topic_chunks.json")

text = input_file.read_text(encoding="utf-8")

# Identify the six curated sections
sections = re.split(
    r"SECTION\s+\d+:\s*TOMATO CULTIVATION",
    text,
    flags=re.IGNORECASE
)

section_numbers = re.findall(
    r"SECTION\s+(\d+):\s*TOMATO CULTIVATION",
    text,
    flags=re.IGNORECASE
)

def identify_topic(content):
    value = content.lower()

    if any(word in value for word in [
        "variety", "varieties", "hybrid"
    ]):
        return "Varieties"

    if any(word in value for word in [
        "nursery", "seed treatment", "seedling",
        "sowing", "transplant"
    ]):
        return "Nursery and Transplanting"

    if any(word in value for word in [
        "irrigation", "water", "mulching"
    ]):
        return "Irrigation and Water Management"

    if any(word in value for word in [
        "fertilizer", "nutrient", "npk", "manure"
    ]):
        return "Nutrient Management"

    if any(word in value for word in [
        "weed", "weeding", "herbicide"
    ]):
        return "Weed Management"

    if any(word in value for word in [
        "disease", "blight", "rot", "wilt",
        "mildew", "fungal"
    ]):
        return "Disease Management"

    if any(word in value for word in [
        "pest", "borer", "whitefly", "thrips",
        "mite", "pheromone", "insect"
    ]):
        return "Pest Management"

    if any(word in value for word in [
        "staking", "earthing", "gap filling",
        "crop maintenance"
    ]):
        return "Crop Maintenance"

    if "fruit cracking" in value or "borax" in value:
        return "Fruit Management"

    return "General Tomato Cultivation"


chunks = []

for number, section in zip(section_numbers, sections[1:]):
    page_match = re.search(r"Source PDF Page:\s*(\d+)", section)
    region_match = re.search(r"Region:\s*([^\n]+)", section)

    if not page_match:
        continue

    page = int(page_match.group(1))
    region = region_match.group(1).strip() if region_match else "Not specified"

    body = re.sub(r"Source:.*\n", "", section, count=1)
    body = re.sub(r"Source PDF Page:.*\n", "", body, count=1)
    body = re.sub(r"Region:.*\n", "", body, count=1)

    paragraphs = re.split(r"\n\s*\n", body)

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        paragraph = re.sub(r"^-{5,}.*$", "", paragraph, flags=re.MULTILINE)
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        topic = identify_topic(paragraph)

        chunks.append({
            "crop": "Tomato",
            "topic": topic,
            "source": "ICAR Kharif Agro-Advisory 2025",
            "source_pdf_page": page,
            "region": region,
            "section": int(number),
            "text": paragraph
        })

output_file.parent.mkdir(parents=True, exist_ok=True)

with output_file.open("w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("Tomato topic chunking completed!")
print("Total chunks:", len(chunks))
print("Output file:", output_file)
print("Topics found:", sorted(set(c["topic"] for c in chunks)))
