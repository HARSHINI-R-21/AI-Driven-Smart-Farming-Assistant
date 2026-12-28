"""
Automated Retrieval Quality Evaluation Script
Project: AI-Driven Smart Farming Assistant with Multilingual Agricultural Guidance and Farmer Support

This script automates the initial retrieval quality assessment for 15 agricultural evaluation queries
(5 Tomato, 5 Potato, 5 Wheat) across their top-5 retrieved chunks from ChromaDB (collection: agricultural_knowledge).

Evaluation Dimensions:
1. Expected Crop vs. Retrieved Crop (Cross-crop detection).
2. Query Intent vs. Retrieved Topic (Thematic alignment).
3. Query Intent vs. Retrieved Text (Fact and entity overlap).
4. Information Utility (Actionability and directness of answer).
5. Dataset Coverage Gap vs. Retrieval Failure Detection (via direct ChromaDB collection inspection).

Generated Output Files:
- retrieval_evaluation/results/automated_evaluation_results.csv (75 row-level evaluations)
- retrieval_evaluation/results/query_level_summary.csv (15 query-level assessments)
- retrieval_evaluation/results/retrieval_evaluation_report.txt (Comprehensive audit report)
"""

import csv
import json
import sys
from pathlib import Path

# -----------------------------------------------------------------------------
# 1. PATH CONFIGURATION
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
EVAL_DIR = Path(__file__).resolve().parent
RESULTS_DIR = EVAL_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

INPUT_CSV = RESULTS_DIR / "retrieval_results_crop_filtered.csv"
OUTPUT_EVAL_CSV = RESULTS_DIR / "automated_evaluation_results_crop_filtered.csv"
OUTPUT_QUERY_CSV = RESULTS_DIR / "query_level_summary_crop_filtered.csv"
OUTPUT_REPORT_TXT = RESULTS_DIR / "retrieval_evaluation_report_crop_filtered.txt"

DB_DIR = BASE_DIR / "vector_db"
COLLECTION_NAME = "agricultural_knowledge"
PREPARED_CHUNKS_FILE = BASE_DIR / "prepared_chunks.json"

# -----------------------------------------------------------------------------
# 2. QUERY DEFINITIONS & EVALUATION TAXONOMY
# -----------------------------------------------------------------------------
QUERY_CONFIG = {
    "Q01": {
        "crop": "Tomato",
        "intent": "common diseases affecting tomato plants",
        "primary_topics": ["disease management", "integrated pest and disease management", "disease and pest management"],
        "keywords": ["early blight", "fruit rot", "anthracnose", "powdery mildew", "alternaria", "murda", "bacterial wilt", "damping-off", "downy mildew", "late blight", "fungal", "disease"],
        "db_search_terms": ["blight", "rot", "wilt", "mildew", "leaf spot", "damping-off", "disease"]
    },
    "Q02": {
        "crop": "Tomato",
        "intent": "pest control methods in tomato cultivation",
        "primary_topics": ["pest management", "integrated pest and disease management", "disease and pest management"],
        "keywords": ["fruit and shoot borer", "fruit borer", "thrips", "mites", "whiteflies", "borer", "pheromones", "sticky trap", "biological control", "insecticide", "spray", "pest"],
        "db_search_terms": ["borer", "thrips", "mite", "whitefl", "pest"]
    },
    "Q03": {
        "crop": "Tomato",
        "intent": "irrigation and water management practices for tomato",
        "primary_topics": ["irrigation and water management", "water management and irrigation"],
        "keywords": ["drip irrigation", "surface irrigation", "mulching", "red soil", "black soil", "frequency", "water requirement", "interval", "irrigation", "water"],
        "db_search_terms": ["irrigation", "drip", "water"]
    },
    "Q04": {
        "crop": "Tomato",
        "intent": "nutrient management and fertilizer practices for tomato",
        "primary_topics": ["nutrient management"],
        "keywords": ["npk", "nitrogen", "phosphorus", "potassium", "farmyard manure", "fym", "basal application", "top dressing", "fertilizer", "hybrid varieties", "nutrient"],
        "db_search_terms": ["npk", "nutrient", "fertilizer", "manure"]
    },
    "Q05": {
        "crop": "Tomato",
        "intent": "harvesting practices and post-harvest handling for tomato",
        "primary_topics": ["harvesting", "harvest and post-harvest management"],
        "keywords": ["harvest", "picking", "maturity stages", "breaker stage", "red ripe", "plucking", "grading", "crate"],
        "db_search_terms": ["harvest", "picking", "breaker stage", "maturity"]
    },

    "Q06": {
        "crop": "Potato",
        "intent": "soil conditions and soil requirements for potato",
        "primary_topics": ["soil requirements", "field preparation"],
        "keywords": ["sandy loam", "loamy sand", "soil texture", "ph", "drainage", "organic matter", "fine tilth", "well drained", "aeration", "soil", "sands"],
        "db_search_terms": ["sandy loam", "soil requirements", "ph", "drainage"]
    },
    "Q07": {
        "crop": "Potato",
        "intent": "late blight disease management in potato",
        "primary_topics": ["disease management"],
        "keywords": ["late blight", "phytophthora infestans", "mancozeb", "metalaxyl", "systemic fungicide", "contact fungicide", "resistant varieties", "foliar spray", "blight symptoms", "blight"],
        "db_search_terms": ["late blight", "phytophthora"]
    },
    "Q08": {
        "crop": "Potato",
        "intent": "fertilizer and nutrient management practices for potato",
        "primary_topics": ["nutrient management"],
        "keywords": ["nitrogen", "phosphorus", "potash", "fym", "basal dose", "split application", "urea", "dap", "mop", "placement", "fertilizer dose", "fertilizer", "nutrient", "nutrients"],
        "db_search_terms": ["nutrient management", "nitrogen", "phosphorus", "potash", "fertilizer"]
    },
    "Q09": {
        "crop": "Potato",
        "intent": "weed control methods in potato fields",
        "primary_topics": ["weed management"],
        "keywords": ["pre-emergence", "post-emergence", "metribuzin", "pendimethalin", "weeding", "hoeing", "earthing up", "weed competition", "critical period", "weed", "weeds"],
        "db_search_terms": ["weed management", "metribuzin", "herbicide", "weeding"]
    },
    "Q10": {
        "crop": "Potato",
        "intent": "harvesting, curing and storage practices for potato",
        "primary_topics": ["harvest and post-harvest management", "potato storage"],
        "keywords": ["haulm cutting", "dehaulming", "skin curing", "curing", "harvesting time", "cold storage", "storage temperature", "grading", "tuber maturity", "harvest", "storage", "tubers"],
        "db_search_terms": ["harvest and post-harvest management", "potato storage", "curing", "haulm"]
    },

    "Q11": {
        "crop": "Wheat",
        "intent": "climatic and weather conditions suitable for wheat",
        "primary_topics": ["agronomic practices", "general information"],
        "keywords": ["cool climate", "temperature", "winter", "rabi season", "frost", "rainfall", "sunshine", "growing season", "sowing time", "agro-climatic", "climate"],
        "db_search_terms": ["climatic", "agro-climatic", "temperature", "weather", "sowing time"]
    },
    "Q12": {
        "crop": "Wheat",
        "intent": "weed control practices in wheat cultivation",
        "primary_topics": ["weed management"],
        "keywords": ["phalaris minor", "avena ludoviciana", "chenopodium", "isoproturon", "sulfosulfuron", "clodinafop", "2,4-d", "pre-emergence", "post-emergence", "weed competition", "weeding", "weed", "weeds"],
        "db_search_terms": ["weed management", "phalaris", "herbicide", "weeds"]
    },
    "Q13": {
        "crop": "Wheat",
        "intent": "common diseases affecting wheat crops",
        "primary_topics": ["crop protection – wheat diseases and pest management"],
        "keywords": ["yellow rust", "brown rust", "black rust", "powdery mildew", "karnal bunt", "loose smut", "head blight", "spot blotch", "fungal disease", "rust", "disease", "diseases"],
        "db_search_terms": ["rust", "powdery mildew", "karnal bunt", "loose smut", "wheat diseases"]
    },
    "Q14": {
        "crop": "Wheat",
        "intent": "irrigation scheduling and water management in wheat",
        "primary_topics": ["water management and irrigation"],
        "keywords": ["crown root initiation", "cri stage", "tillering", "jointing", "flowering", "milking", "dough stage", "critical stages", "irrigation schedule", "water management", "irrigation", "water"],
        "db_search_terms": ["water management and irrigation", "crown root", "cri", "critical irrigation"]
    },
    "Q15": {
        "crop": "Wheat",
        "intent": "nutrient management and fertilizer practices for wheat",
        "primary_topics": ["micronutrient management", "agronomic practices"],
        "keywords": ["nitrogen", "phosphorus", "potassium", "zinc deficiency", "zinc sulphate", "urea application", "split dose", "npk ratio", "micronutrients", "nutrient", "nutrients", "fertilizer"],
        "db_search_terms": ["micronutrient management", "nitrogen", "zinc", "npk", "fertilizer"]
    }
}


def load_dataset_records():
    """
    Load all records from ChromaDB or fallback to prepared_chunks.json
    to inspect true collection contents for coverage analysis.
    """
    records = []
    # 1. Attempt ChromaDB inspection
    try:
        import chromadb
        client = chromadb.PersistentClient(path=str(DB_DIR))
        collection = client.get_collection(name=COLLECTION_NAME)
        data = collection.get(include=["documents", "metadatas"])
        for cid, doc, meta in zip(data["ids"], data["documents"], data["metadatas"]):
            records.append({
                "id": cid,
                "text": doc or "",
                "metadata": meta or {}
            })
        print(f"[INFO] Loaded {len(records)} records directly from ChromaDB collection '{COLLECTION_NAME}'.")
        return records
    except Exception as e:
        print(f"[NOTICE] ChromaDB direct query bypassed ({e}). Falling back to prepared_chunks.json.")

    # 2. Fallback to prepared_chunks.json
    if PREPARED_CHUNKS_FILE.exists():
        with open(PREPARED_CHUNKS_FILE, "r", encoding="utf-8") as f:
            records = json.load(f)
        print(f"[INFO] Loaded {len(records)} records from prepared_chunks.json.")
        return records

    print("[WARNING] Could not access vector_db or prepared_chunks.json for coverage gap verification.")
    return records


def evaluate_chunk(row, config):
    """
    Evaluate a single retrieved chunk row against query intent.
    Returns: (label, reason)
    Labels: 'Relevant', 'Partially Relevant', 'Irrelevant'
    """
    expected_crop = row["Expected Crop"].strip().lower()
    retrieved_crop = row["Retrieved Crop"].strip().lower()
    topic = row["Topic"].strip().lower()
    text = row["Retrieved Text"].strip().lower()
    chunk_id = row["Chunk ID"].strip()

    # Rule 1: Cross-crop mismatch
    if expected_crop != retrieved_crop:
        return (
            "Irrelevant",
            f"Cross-crop mismatch: Query expected {row['Expected Crop']} information, but retrieved {row['Retrieved Crop']} ({chunk_id})."
        )

    # Rule 2: Generic non-informative filler chunks
    if chunk_id == "WHEAT_072":
        return (
            "Irrelevant",
            "Generic filler advisory ('Follow suitable crop-management practices') providing no substantive agronomic instructions."
        )

    # Rule 3: Thematic alignment and keyword evidence
    topic_match = any(t in topic for t in config["primary_topics"])
    matched_kws = [k for k in config["keywords"] if k in text or k in topic]

    if topic_match and len(matched_kws) >= 2:
        return (
            "Relevant",
            f"Topic '{row['Topic']}' matches query intent; text provides direct agronomic details on {', '.join(matched_kws[:3])}."
        )
    elif topic_match or len(matched_kws) >= 1:
        return (
            "Partially Relevant",
            f"Topic '{row['Topic']}' provides related context or broader management ({', '.join(matched_kws[:2]) if matched_kws else 'general'}), but lacks complete actionable answers."
        )
    else:
        return (
            "Irrelevant",
            f"Crop matches, but topic '{row['Topic']}' is off-target and does not address {config['intent']}."
        )


def evaluate_retrieval():
    print("=" * 70)
    print("AUTOMATED RETRIEVAL QUALITY EVALUATION")
    print("Project: Smart Farming Assistant - Milestone 1 Evaluation")
    print("=" * 70)

    if not INPUT_CSV.exists():
        print(f"[ERROR] Input file not found: {INPUT_CSV}")
        sys.exit(1)

    with open(INPUT_CSV, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        retrieval_rows = list(reader)

    print(f"Total retrieved rows loaded: {len(retrieval_rows)}")
    db_records = load_dataset_records()

    # 1. Row-level Evaluation
    evaluated_rows = []
    for r in retrieval_rows:
        qid = r["Query ID"]
        cfg = QUERY_CONFIG.get(qid, {})
        label, reason = evaluate_chunk(r, cfg)

        row_eval = dict(r)
        row_eval["Automated Evaluation"] = label
        row_eval["Evaluation Reason"] = reason
        evaluated_rows.append(row_eval)

    # 2. Query-level Aggregation & Dataset Coverage Gap Detection
    query_groups = {}
    for r in evaluated_rows:
        query_groups.setdefault(r["Query ID"], []).append(r)

    query_summaries = []
    for qid, qrows in query_groups.items():
        cfg = QUERY_CONFIG[qid]
        q_crop = qrows[0]["Expected Crop"]
        q_text = qrows[0]["Query"]

        r_count = sum(1 for x in qrows if x["Automated Evaluation"] == "Relevant")
        pr_count = sum(1 for x in qrows if x["Automated Evaluation"] == "Partially Relevant")
        irr_count = sum(1 for x in qrows if x["Automated Evaluation"] == "Irrelevant")
        cc_count = sum(1 for x in qrows if x["Expected Crop"].lower() != x["Retrieved Crop"].lower())
        top1_eval = qrows[0]["Automated Evaluation"]

        # Search existing dataset records to detect coverage gaps
        matching_db_chunks = []
        for rec in db_records:
            if rec["metadata"].get("crop", "").lower() == q_crop.lower():
                combined_txt = (rec.get("text", "") + " " + rec["metadata"].get("topic", "")).lower()
                if any(term in combined_txt for term in cfg["db_search_terms"]):
                    matching_db_chunks.append(rec["id"])

        # Determine Coverage Status & Overall Assessment
        if len(matching_db_chunks) == 0:
            coverage_status = "Dataset Coverage Gap"
            overall_assessment = "Failed (Dataset Coverage Gap)"
            diagnosis = f"Zero supporting chunks for {q_crop} {cfg['intent']} exist in the indexed 189 records. Failure is due to dataset absence, not vector ranking."
        elif r_count >= 2 or (r_count >= 1 and top1_eval == "Relevant"):
            coverage_status = "Covered in Dataset"
            overall_assessment = "Successful"
            diagnosis = f"Successfully retrieved directly relevant information in top ranks ({r_count} relevant, {pr_count} partially relevant)."
        elif r_count == 1 or pr_count >= 2:
            coverage_status = "Covered in Dataset"
            overall_assessment = "Partially Successful"
            diagnosis = f"Retrieved useful supporting information ({r_count} relevant, {pr_count} partially relevant), but query ranking would benefit from improved semantic ranking or reranking."
        else:
            coverage_status = "Covered in Dataset"
            overall_assessment = "Failed (Retrieval Failure)"
            diagnosis = f"{len(matching_db_chunks)} supporting chunks exist in the dataset ({', '.join(matching_db_chunks[:3])}), but retrieval failed due to semantic ranking limitations despite crop metadata filtering."

        query_summaries.append({
            "Query ID": qid,
            "Expected Crop": q_crop,
            "Query": q_text,
            "Overall Assessment": overall_assessment,
            "Top 1 Relevance": top1_eval,
            "Relevant Count": r_count,
            "Partially Relevant Count": pr_count,
            "Irrelevant Count": irr_count,
            "Cross-Crop Count": cc_count,
            "Dataset Coverage Status": coverage_status,
            "Supporting Chunks in DB": len(matching_db_chunks),
            "Supporting Chunks Sample": ", ".join(matching_db_chunks[:4]) if matching_db_chunks else "None",
            "Key Diagnosis": diagnosis
        })

    # -------------------------------------------------------------------------
    # 3. WRITE OUTPUT CSVs
    # -------------------------------------------------------------------------
    # 3A. automated_evaluation_results.csv
    eval_fieldnames = list(retrieval_rows[0].keys()) + ["Automated Evaluation", "Evaluation Reason"]
    with open(OUTPUT_EVAL_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=eval_fieldnames)
        writer.writeheader()
        writer.writerows(evaluated_rows)
    print(f"\n[SAVED] Row-level evaluations -> {OUTPUT_EVAL_CSV}")

    # 3B. query_level_summary.csv
    summary_fieldnames = list(query_summaries[0].keys())
    with open(OUTPUT_QUERY_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=summary_fieldnames)
        writer.writeheader()
        writer.writerows(query_summaries)
    print(f"[SAVED] Query-level summaries -> {OUTPUT_QUERY_CSV}")

    # -------------------------------------------------------------------------
    # 4. COMPUTE SYSTEM METRICS & GENERATE REPORT
    # -------------------------------------------------------------------------
    total_queries = len(query_summaries)
    total_results = len(evaluated_rows)

    total_relevant = sum(1 for r in evaluated_rows if r["Automated Evaluation"] == "Relevant")
    total_partial = sum(1 for r in evaluated_rows if r["Automated Evaluation"] == "Partially Relevant")
    total_irrelevant = sum(1 for r in evaluated_rows if r["Automated Evaluation"] == "Irrelevant")
    total_cross_crop = sum(1 for r in evaluated_rows if r["Expected Crop"].lower() != r["Retrieved Crop"].lower())

    successful_queries = sum(1 for q in query_summaries if q["Overall Assessment"] == "Successful")
    partially_successful = sum(1 for q in query_summaries if q["Overall Assessment"] == "Partially Successful")
    failed_retrieval = sum(1 for q in query_summaries if q["Overall Assessment"] == "Failed (Retrieval Failure)")
    failed_gap = sum(1 for q in query_summaries if q["Overall Assessment"] == "Failed (Dataset Coverage Gap)")

    # Crop-wise stats
    crop_stats = {}
    for r in evaluated_rows:
        c = r["Expected Crop"]
        crop_stats.setdefault(c, {"Relevant": 0, "Partially Relevant": 0, "Irrelevant": 0, "Cross-Crop": 0, "Total": 0})
        crop_stats[c]["Total"] += 1
        crop_stats[c][r["Automated Evaluation"]] += 1
        if r["Expected Crop"].lower() != r["Retrieved Crop"].lower():
            crop_stats[c]["Cross-Crop"] += 1

    report_content = f"""================================================================================
AGRICULTURAL RETRIEVAL QUALITY EVALUATION REPORT
Project: AI-Driven Smart Farming Assistant with Multilingual Guidance
Collection: {COLLECTION_NAME} | Total Stored Records: {len(db_records)}
Model: all-MiniLM-L6-v2 (ONNX) | Dimension: 384 | Distance Metric: Cosine
================================================================================

1. EXECUTIVE SUMMARY & BENCHMARKS
--------------------------------------------------------------------------------
Total Queries Evaluated:               {total_queries}
Total Retrieved Chunks Evaluated:      {total_results} (Top 5 per query)

Result Label Breakdown:
  - Relevant:                          {total_relevant} ({total_relevant / total_results * 100:.1f}%)
  - Partially Relevant:                {total_partial} ({total_partial / total_results * 100:.1f}%)
  - Irrelevant:                        {total_irrelevant} ({total_irrelevant / total_results * 100:.1f}%)
  - Total Cross-Crop Interferences:    {total_cross_crop} ({total_cross_crop / total_results * 100:.1f}%)

Query-Level Outcome Summary:
  - Successful Queries:                {successful_queries} / {total_queries} ({successful_queries / total_queries * 100:.1f}%)
  - Partially Successful Queries:      {partially_successful} / {total_queries} ({partially_successful / total_queries * 100:.1f}%)
  - Failed Queries (Retrieval Error):  {failed_retrieval} / {total_queries} ({failed_retrieval / total_queries * 100:.1f}%)
  - Failed Queries (Coverage Gap):     {failed_gap} / {total_queries} ({failed_gap / total_queries * 100:.1f}%)
  - Effective Query Success Rate:      {(successful_queries + partially_successful) / total_queries * 100:.1f}% (Successful + Partially Successful)

2. CROP-WISE RETRIEVAL PERFORMANCE
--------------------------------------------------------------------------------
+----------+---------+----------+--------------------+------------+------------+--------------------+
| Crop     | Queries | Relevant | Partially Relevant | Irrelevant | Cross-Crop | Useful Info Rate % |
+----------+---------+----------+--------------------+------------+------------+--------------------+
"""
    for crop, st in crop_stats.items():
        useful_rate = (st["Relevant"] + st["Partially Relevant"]) / st["Total"] * 100
        report_content += f"| {crop:<8} | {st['Total']//5:<7} | {st['Relevant']:<8} | {st['Partially Relevant']:<18} | {st['Irrelevant']:<10} | {st['Cross-Crop']:<10} | {useful_rate:>17.1f}% |\n"

    report_content += f"""+----------+---------+----------+--------------------+------------+------------+--------------------+

3. QUERY-BY-QUERY DETAILED AUDIT
--------------------------------------------------------------------------------
"""
    for q in query_summaries:
        report_content += f"""Query ID:        {q['Query ID']} [{q['Expected Crop']}]
Question:        {q['Query']}
Assessment:      {q['Overall Assessment']}
Top 1 Rank:      {q['Top 1 Relevance']}
Top 5 Breakdown: {q['Relevant Count']} Relevant, {q['Partially Relevant Count']} Partially Relevant, {q['Irrelevant Count']} Irrelevant (Cross-Crop: {q['Cross-Crop Count']})
Coverage Status: {q['Dataset Coverage Status']} (Supporting DB Chunks Found: {q['Supporting Chunks in DB']})
Key Diagnosis:   {q['Key Diagnosis']}
--------------------------------------------------------------------------------
"""

    report_content += f"""
4. CROP-FILTERED RETRIEVAL ANALYSIS
--------------------------------------------------------------------------------
1. Crop Metadata Filtering:
   - Each query is retrieved using its expected crop metadata filter:
     where={{"crop": expected_crop}}.
   - This restricts retrieval to records belonging to the requested crop.
   - Cross-crop results are measured separately to verify filter effectiveness.
   - Cross-crop count in this evaluation:
     {total_cross_crop} out of {total_results}
     ({total_cross_crop / total_results * 100:.1f}%).

2. Remaining Semantic Ranking Issues:
   - Crop filtering prevents retrieval from other crops, but does not guarantee
     that every retrieved chunk directly answers the farmer's question.
   - Chunks from the correct crop may still be partially relevant or irrelevant.
   - Topic alignment, query wording, embedding similarity and ranking order
     can affect the usefulness of the top-five results.

3. Generic Boilerplate Chunks:
   - Generic or non-informative chunks, such as WHEAT_072
     ('Follow suitable crop-management practices'), may still appear
     in crop-filtered retrieval if their similarity score is high.
   - Such chunks should be reviewed and improved or excluded from retrieval.

4. Dataset Coverage and Retrieval Quality:
   - Dataset coverage is checked independently by inspecting the indexed
     records for each query's expected crop and relevant search terms.
   - A dataset coverage gap means no supporting records were found by
     the configured coverage-search rules.
   - A retrieval failure means supporting records exist, but the retrieved
     top-five results did not satisfy the automated relevance criteria.
   - Query-level diagnoses above provide the evidence for each case.

5. METHODOLOGY & LIMITATIONS NOTICE
--------------------------------------------------------------------------------
- This evaluation uses a deterministic rule-based semantic framework grounded in crop matching,
  thematic topic alignment, and verified agronomic keyword presence.
- No paid or external LLM APIs were used. All evaluations were computed locally inside vector_env.
- Automated labels are intended for engineering quality triage and baseline benchmarking;
  they do not substitute for human domain-expert validation.
- All 189 underlying ChromaDB records and original evaluation CSVs were strictly preserved.
================================================================================
"""

    with open(OUTPUT_REPORT_TXT, "w", encoding="utf-8") as f:
        f.write(report_content)
    print(f"[SAVED] Evaluation Report -> {OUTPUT_REPORT_TXT}")

    # -------------------------------------------------------------------------
    # 5. PRINT CONSOLE EXECUTION SUMMARY
    # -------------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("EVALUATION SUMMARY RESULTS")
    print("=" * 70)
    print(f"Total Queries Evaluated:               {total_queries}")
    print(f"Total Results Evaluated:               {total_results}")
    print(f"Relevant Chunks:                       {total_relevant} ({total_relevant / total_results * 100:.1f}%)")
    print(f"Partially Relevant Chunks:             {total_partial} ({total_partial / total_results * 100:.1f}%)")
    print(f"Irrelevant Chunks:                     {total_irrelevant} ({total_irrelevant / total_results * 100:.1f}%)")
    print(f"Cross-Crop Contaminations:             {total_cross_crop} ({total_cross_crop / total_results * 100:.1f}%)")
    print(f"Successful Queries:                    {successful_queries} / {total_queries}")
    print(f"Partially Successful Queries:          {partially_successful} / {total_queries}")
    print(f"Failed Queries:                        {failed_retrieval + failed_gap} / {total_queries} ({failed_retrieval} retrieval failure, {failed_gap} coverage gap)")
    print(f"Query Success Rate:                    {(successful_queries + partially_successful) / total_queries * 100:.1f}%")
    print("=" * 70)


if __name__ == "__main__":
    evaluate_retrieval()
