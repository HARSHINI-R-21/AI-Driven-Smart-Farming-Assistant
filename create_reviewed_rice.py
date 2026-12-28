
import json
from pathlib import Path

source_file = Path("chunked_data/rice_topic_chunks.json")
output_file = Path("chunked_data/rice_reviewed_chunks.json")

with open(source_file, "r", encoding="utf-8") as f:
    original = json.load(f)

reviewed = []

topics = {
    "RICE_002": "Rice Variety Information – CR Dhan 108",
    "RICE_003": "Land Preparation, Seed Treatment and Sowing",
    "RICE_004": "Fertilizer and Weed Management"
}

for chunk in original:
    item = chunk.copy()

    if item["chunk_id"] in topics:
        item["topic"] = topics[item["chunk_id"]]
        item["retrieval_enabled"] = False
        item["review_status"] = "pending_review"
        reviewed.append(item)

    elif item["chunk_id"] == "RICE_005":
        content = item["content"]

        plant, harvesting = content.split("\nHarvesting", 1)

        plant_item = item.copy()
        plant_item["chunk_id"] = "RICE_005A"
        plant_item["topic"] = "Plant Protection"
        plant_item["content"] = plant.strip()
        plant_item["retrieval_enabled"] = False
        plant_item["review_status"] = "verification_required"
        reviewed.append(plant_item)

        harvest_text = harvesting.split(
            "CRRI Technology Bulletin No.", 1
        )[0]

        harvest_item = item.copy()
        harvest_item["chunk_id"] = "RICE_005B"
        harvest_item["topic"] = "Harvesting"
        harvest_item["content"] = (
            "Harvesting" + harvest_text
        ).strip()
        harvest_item["retrieval_enabled"] = False
        harvest_item["review_status"] = "pending_review"
        reviewed.append(harvest_item)

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(reviewed, f, ensure_ascii=False, indent=2)

print("Reviewed rice dataset created successfully!")
print("Total records:", len(reviewed))
print("Output:", output_file)
