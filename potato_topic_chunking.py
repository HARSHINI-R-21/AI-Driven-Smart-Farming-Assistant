
import re
import json
import os

input_path = r"extracted_text\Potato_Curated_Text.txt"
output_path = r"chunked_data\potato_topic_chunks.json"

source = (
    "Good Agricultural Practices (GAP) for Production of Potato Crop, "
    "ICAR-Central Potato Research Institute"
)

MAX_CHARS = 2500

with open(input_path, "r", encoding="utf-8") as file:
    content = file.read()

sections = re.split(r"\n={10,}\nTOPIC: ", content)

chunks = []

for section in sections[1:]:
    lines = section.splitlines()
    topic = lines[0].strip()

    region = "Not specified in source"

    for line in lines:
        if line.startswith("REGION:"):
            region = line.replace("REGION:", "").strip()
            break

    page_matches = list(re.finditer(
        r"--- SOURCE PDF PAGE (\d+) ---",
        section
    ))

    combined_text = ""
    page_starts = []

    # Combine consecutive pages within the same topic
    for i, match in enumerate(page_matches):
        page_number = int(match.group(1))

        start = match.end()
        end = (
            page_matches[i + 1].start()
            if i + 1 < len(page_matches)
            else len(section)
        )

        page_text = section[start:end].strip()

        # Remove printed book page number at the start
        page_text = re.sub(
            r"^\d+\s*\n",
            "",
            page_text,
            count=1
        )

        if not page_text:
            continue

        if combined_text:
            combined_text += "\n"

        page_starts.append((len(combined_text), page_number))
        combined_text += page_text

    # Identify paragraphs after combining pages
    paragraphs = list(re.finditer(
        r"\S.*?(?=\n\s*\n|$)",
        combined_text,
        re.DOTALL
    ))

    current_text = ""
    current_page = None

    for paragraph in paragraphs:
        paragraph_text = paragraph.group().strip()

        if not paragraph_text:
            continue

        paragraph_start = paragraph.start()

        # Find the PDF page where this text begins
        paragraph_page = page_starts[0][1]

        for offset, page_number in page_starts:
            if offset <= paragraph_start:
                paragraph_page = page_number
            else:
                break

        # Split unusually long paragraphs at sentence boundaries
        if len(paragraph_text) > MAX_CHARS:
            if current_text.strip():
                chunks.append({
                    "crop": "Potato",
                    "topic": topic,
                    "source": source,
                    "source_pdf_page": current_page,
                    "region": region,
                    "section": topic,
                    "text": current_text.strip(),
                    "include_in_retrieval": True
                })
                current_text = ""
                current_page = None

            sentences = re.split(
                r"(?<=[.!?])\s+",
                paragraph_text
            )

            for sentence in sentences:
                if current_text and (
                    len(current_text) + len(sentence) + 1 > MAX_CHARS
                ):
                    chunks.append({
                        "crop": "Potato",
                        "topic": topic,
                        "source": source,
                        "source_pdf_page": current_page,
                        "region": region,
                        "section": topic,
                        "text": current_text.strip(),
                        "include_in_retrieval": True
                    })
                    current_text = ""
                    current_page = paragraph_page

                if not current_text:
                    current_page = paragraph_page

                current_text += sentence + " "

            continue

        # Start a new chunk if the size limit is exceeded
        if current_text and (
            len(current_text) + len(paragraph_text) + 2 > MAX_CHARS
        ):
            chunks.append({
                "crop": "Potato",
                "topic": topic,
                "source": source,
                "source_pdf_page": current_page,
                "region": region,
                "section": topic,
                "text": current_text.strip(),
                "include_in_retrieval": True
            })

            current_text = ""
            current_page = None

        if not current_text:
            current_page = paragraph_page

        current_text += paragraph_text + "\n\n"

    if current_text.strip():
        chunks.append({
            "crop": "Potato",
            "topic": topic,
            "source": source,
            "source_pdf_page": current_page,
            "region": region,
            "section": topic,
            "text": current_text.strip(),
            "include_in_retrieval": True
        })

os.makedirs("chunked_data", exist_ok=True)

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("Potato improved chunking completed!")
print("Total topic sections:", len(set(c["topic"] for c in chunks)))
print("Total chunks:", len(chunks))
print("Maximum chunk length:", max(len(c["text"]) for c in chunks))
print("Output saved at:", output_path)
