# Smart Farming Assistant — Milestone 1: Agricultural Knowledge Base & Vector Database

## Overview
This repository contains the completed implementation of **Milestone 1** for the **AI-Driven Smart Farming Assistant**. The goal of this milestone is to build a reliable, domain-specific agricultural knowledge retrieval engine using modern vector search technologies.

The system processes verified agricultural cultivation guidelines, extracts topic-aligned text chunks, transforms them into high-dimensional semantic embeddings using a localized ONNX model, and stores them in a persistent vector database configured with cosine similarity search.

---

## Technical Specifications & Architecture

| Parameter | Specification | Details / Source |
| :--- | :--- | :--- |
| **Vector Database** | **ChromaDB 1.5.9** | Persistent client storage in `vector_db/` |
| **Target Collection** | `agricultural_knowledge` | Dedicated namespace for crop production guidance |
| **Embedding Model** | `all-MiniLM-L6-v2` | Loaded via `ONNXMiniLM_L6_V2` |
| **Execution Engine** | ONNX Runtime (`onnxruntime==1.32.0`) | Local CPU inference without cloud API latency |
| **Embedding Dimension** | **384 dimensions** | Dense float32 vector representations |
| **Distance Metric** | **Cosine Distance** (`cosine`) | Configured via `{"hnsw:space": "cosine"}` |
| **Indexed Records** | **189 Chunks** | Verified agricultural package of practices |
| **Crops Indexed** | Tomato (30), Potato (68), Wheat (91) | Sourced from official ICAR guides |

---

## 1. Agricultural Data Collection & Sources

Agricultural data was collected from authoritative, government-backed Indian Council of Agricultural Research (ICAR) technology bulletins and Directorate pocket guides:

1. **Tomato Dataset (30 Chunks):**
   - *Source:* ICAR package of practices for tomato cultivation.
   - *Topics:* Nursery management, field preparation, transplanting, balanced NPK fertilization, irrigation scheduling, physiological disorders, and harvesting.
2. **Potato Dataset (68 Chunks):**
   - *Source:* ICAR – Central Potato Research Institute (CPRI) production technology guidelines.
   - *Topics:* Seed tuber selection, dormancy breaking, planting geometry, dehaulming, late blight surveillance, tuber storage, and soil management.
3. **Wheat Dataset (91 Chunks):**
   - *Source:* ICAR – Directorate of Wheat Research (DWR), *Wheat Cultivation in India – Pocket Guide*.
   - *Topics:* Varietal recommendations, sowing depth, crown root initiation (CRI) irrigation, critical weed management (Phalaris minor / broadleaf), rust management, and post-harvest grain handling.

---

## 2. Data Cleaning & Topic Chunking Pipeline

Raw agricultural texts were cleaned and chunked using agronomic topic boundaries rather than arbitrary token slicing to preserve complete operational context for farmers:

- **Text Normalization:** Stripped extraneous whitespace, standard ASCII/UTF-8 character normalization, ligature resolution, and section header alignment (`clean_text.py`).
- **Semantic Topic Chunking:** Texts were split across well-defined agronomic categories (e.g., *Agronomic Practices*, *Weed Management*, *Fertilizer Management*, *Plant Protection*, *Harvesting*).
- **Metadata Tagging:** Every chunk is annotated with structured metadata:
  ```json
  {
    "id": "WHEAT_027",
    "crop": "Wheat",
    "topic": "Weed Management",
    "source": "ICAR – Directorate of Wheat Research (DWR), Wheat Cultivation in India – Pocket Guide",
    "source_pdf_page": 15,
    "region": "India",
    "section": "Weed Management"
  }
  ```
- **Approved Indexed Breakdown:**
  - `tomato_topic_chunks.json`: **30 approved chunks**
  - `potato_topic_chunks.json`: **68 approved chunks**
  - `wheat_topic_chunks.json`: **91 approved chunks**
  - **Total Indexed Chunks:** **189 chunks**

---

## 3. Embedding Model Architecture

Embeddings are generated using **`all-MiniLM-L6-v2`** running on the ONNX runtime engine (`chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2.ONNXMiniLM_L6_V2`).

- **Model Download & Local Storage:** The model files are localized in `embedding_model/`, bypassing default cache directories to ensure local reproducibility.
- **Dimensionality:** Each chunk is converted into a **384-dimensional dense semantic vector**.
- **Batch Processing:** Implemented in `create_vectors.py` using a batch size of 32 to optimize memory utilization and CPU inference throughput.

---

## 4. ChromaDB Storage & Vector Indexing

The storage layer is implemented in `store_embeddings.py`:

1. **Client Initialization:** Connects via `chromadb.PersistentClient(path="vector_db")`.
2. **Collection Creation:** Retrieves or creates the `agricultural_knowledge` collection configured with HNSW cosine distance:
   ```python
   collection = client.get_or_create_collection(
       name="agricultural_knowledge",
       metadata={"hnsw:space": "cosine"}
   )
   ```
3. **Batch Upsert:** Records are upserted in batches of 50 chunks, mapping unique chunk IDs, 384-dimensional vectors, original textual contents, and structured metadata dictionaries.
4. **Verification:** Total count verified at **189 stored records**.

---

## 5. Similarity Search Testing & Results

A semantic search test was conducted using `test_vector_search.py` against the persistent database to evaluate retrieval accuracy on real-world farmer queries.

### Test Query:
> **"How can farmers control weeds in wheat cultivation?"**

### Top 5 Retrieved Results:

| Rank | Chunk ID | Crop | Topic | Source & Page | Cosine Distance | Retrieved Content Excerpt |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | `WHEAT_027` | Wheat | Weed Management | ICAR-DWR Guide, p. 15 | **0.2191** | *"Weeds compete with wheat plants for nutrients, water, sunlight and space. Proper weed management is important for healthy crop growth and improved productivity."* |
| **2** | `WHEAT_031` | Wheat | Weed Management | ICAR-DWR Guide, p. 16 | **0.3403** | *"- Identifying the weed species present in the field. - Using suitable cultural and mechanical weed-control practices. - Following locally recommended weed-management methods..."* |
| **3** | `WHEAT_002` | Wheat | Agronomic Practices | ICAR-DWR Guide, p. 11 | **0.3436** | *"Appropriate crop management practices such as fertilization, irrigation, weed management, crop geometry and crop residue management help improve wheat productivity."* |
| **4** | `WHEAT_030` | Wheat | Weed Management | ICAR-DWR Guide, p. 16 | **0.3671** | *"Weed management can include: cultural practices, mechanical weeding, and timely field sanitation..."* |
| **5** | `WHEAT_001` | Wheat | General Information | ICAR-DWR Guide, p. 6 | **0.4009** | *"Wheat is an important cereal crop cultivated in India. Successful wheat cultivation depends on suitable varieties, proper sowing practices, nutrient management, irrigation, weed control..."* |

**Result Analysis:** All top 5 retrieved documents are wheat-specific and directly address weed management principles with high semantic proximity (cosine distances $< 0.40$), confirming the effectiveness of the vector indexing and distance metric.

---

## 6. Curated Datasets in Holding (Not Indexed)

To preserve safety and prevent unverified agricultural recommendations from reaching farmers:
- **Rice Dataset (`chunked_data/rice_reviewed_chunks.json`):** Contains 5 reviewed chunks. 4 chunks retain `verification_required` due to unresolved agronomic discrepancies (e.g., conflicting maturity durations, 4–6 cm sowing depth, unverified chemical tank mixes), and 1 chunk retains `pending_review`. All 5 have `retrieval_enabled: false`.
- **Government Schemes Dataset (`chunked_data/government_schemes_approved_chunks.json`):** Contains 4 candidate scheme records (`GOV_003` PMFBY, `GOV_005` KCC, `GOV_009` Soil Health Card, `GOV_013` NFSM). All 4 retain `review_status: "pending_review"` and `retrieval_enabled: false` pending formal institutional authorization.

**Neither Rice nor Government Scheme records are indexed into ChromaDB.**

---

## 7. Project File Structure

```
milestone_1/
├── chunked_data/
│   ├── tomato_topic_chunks.json            # 30 approved chunks (indexed)
│   ├── potato_topic_chunks.json            # 68 approved chunks (indexed)
│   ├── wheat_topic_chunks.json             # 91 approved chunks (indexed)
│   ├── rice_reviewed_chunks.json           # 5 reviewed chunks (retrieval disabled)
│   ├── government_scheme_chunks.json       # 14 raw chunks (retrieval disabled)
│   └── government_schemes_approved_chunks.json # 4 candidate chunks (pending review)
├── clean_text.py                           # Text normalization utility
├── tomato_topic_chunking.py                # Tomato chunk extraction
├── potato_topic_chunking.py                # Potato chunk extraction
├── create_wheat_chunks.py                  # Wheat chunk extraction
├── generate_embeddings.py                  # Consolidates 189 approved chunks
├── prepared_chunks.json                    # 189 standardized chunks
├── load_embedding_model.py                 # Loads and tests ONNX embedding model
├── create_vectors.py                       # Generates 384-dim embeddings
├── store_embeddings.py                     # Upserts embeddings to ChromaDB
├── test_vector_search.py                   # Semantic similarity test runner
├── Farming_data.csv                        # Dataset metadata catalogue
├── requirements.txt                        # Pinned dependencies
├── .gitignore                              # Git exclusion rules
└── README.md                               # Milestone documentation
```

---

## 8. How to Reproduce

### 1. Environment Setup
```bash
python -m venv vector_env
# On Windows:
vector_env\Scripts\activate
# On Linux/macOS:
source vector_env/bin/activate

pip install -r requirements.txt
```

### 2. Verify Embedding Model
```bash
python load_embedding_model.py
```

### 3. Prepare Chunks & Generate Vectors
```bash
python generate_embeddings.py
python create_vectors.py
```

### 4. Store Embeddings in ChromaDB
```bash
python store_embeddings.py
```

### 5. Run Semantic Search Test
```bash
python test_vector_search.py
```

---

## 9. Retrieval-Augmented Generation (RAG) Pipeline

The agricultural knowledge base was extended into a Retrieval-Augmented Generation (RAG) system.

The pipeline retrieves relevant agricultural information from ChromaDB and uses Google's Gemini model to generate farmer-friendly answers grounded in the retrieved evidence.

### RAG Workflow

1. Accept an agricultural question from the user.
2. Identify the selected response language.
3. Translate the question into English when required for retrieval.
4. Detect the relevant crop when possible.
5. Apply crop-specific filtering to improve retrieval relevance.
6. Retrieve the top 5 relevant agricultural knowledge chunks from ChromaDB.
7. Build context using retrieved content and source metadata.
8. Generate an answer using Gemini with grounding instructions.
9. Return the answer with source citations.

### Main Components

- `rag_pipeline/context_builder.py` – Prepares retrieved context and citations.
- `rag_pipeline/gemini_generator.py` – Generates grounded agricultural answers using Gemini.
- `rag_pipeline/multilingual_rag_pipeline.py` – Handles multilingual retrieval and crop filtering.
- `rag_pipeline/language_config.py` – Defines supported languages and language instructions.

The system uses retrieved agricultural evidence to reduce unsupported recommendations and preserve source references.

---

## 10. Multilingual Agricultural Guidance

The Smart Farming Assistant supports four languages:

| Language | Code |
|---|---|
| English | `en` |
| Tamil | `ta` |
| Hindi | `hi` |
| Kannada | `kn` |

Users can select their preferred language and submit agricultural questions.

The multilingual pipeline prepares questions for retrieval and generates answers in the selected language.

### Multilingual Testing

The following areas were tested:

- Language configuration and validation.
- Multilingual question processing.
- Crop-specific retrieval.
- Context preparation and citation preservation.
- Gemini answer generation.
- English, Tamil, Hindi and Kannada responses.

All four supported language retrieval tests passed.

---

## 11. Backend Development — FastAPI

A FastAPI backend connects the agricultural RAG pipeline with the frontend.

### API Structure

```text
api/
├── main.py
├── schemas.py
└── rag_service.py
```

### API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome endpoint |
| GET | `/health` | Backend health check |
| GET | `/languages` | Returns supported languages |
| POST | `/ask` | Processes agricultural questions |

The `/ask` endpoint accepts a question and selected language, invokes the RAG pipeline and returns the generated answer with citations.

### Start the Backend

From the project root:

```cmd
.\vector_env\Scripts\python.exe -m uvicorn api.main:app --reload
```

Backend address:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

---

## 12. Frontend Development — Next.js

A farmer-friendly web interface was developed using Next.js and React.

### Frontend Technologies

- Next.js
- React
- JavaScript
- React Markdown
- Firebase Authentication

### Main Frontend Structure

```text
frontend/
├── src/
│   ├── app/
│   │   ├── page.js
│   │   ├── login/
│   │   │   └── page.js
│   │   └── register/
│   │       └── page.js
│   └── lib/
│       └── firebase.js
├── .env.local
└── package.json
```

### Implemented Features

- User registration using email and password.
- User login using email and password.
- Google authentication.
- Dashboard with language selection.
- Agricultural question submission.
- Connection to the FastAPI backend.
- Markdown-formatted agricultural answers.
- Separate source citation display.
- Loading indicators while generating answers.
- Friendly error messages when the backend is unavailable.
- Question validation and a 500-character limit.
- Logout functionality and client-side authentication-based dashboard redirection.

### Start the Frontend

Open a separate Command Prompt:

```cmd
cd /d D:\Smart_Farming_Assistant\milestone_1\frontend
npm run dev
```

Open:

`http://localhost:3000`

---

## 13. Frontend and Backend Integration

The Next.js frontend communicates with the FastAPI backend through HTTP requests.

The frontend submits:

- Agricultural question
- Selected language

The backend processes the request using the RAG pipeline and Gemini, then returns the answer and source citations.

The frontend displays the generated response using React Markdown and presents the retrieved citations separately.

The integration was tested with:

- Wheat weed management questions.
- Tomato disease-related questions.
- Potato disease-related questions.
- General agricultural questions.
- English, Tamil, Hindi and Kannada queries.

---

## 14. Testing and Verification

The following major components have been tested:

| Component | Verification |
|---|---|
| ChromaDB connection | Passed |
| Agricultural vector records | 189 records verified |
| Context builder | Passed |
| Gemini integration | Passed |
| Live RAG pipeline | Passed |
| Crop-specific retrieval | Passed for Tomato, Potato and Wheat |
| Multilingual retrieval | Passed for all four languages |
| Multilingual answer generation | Tested in all four languages |
| FastAPI endpoints | Tested |
| Firebase registration and login | Tested |
| Frontend-backend integration | Tested |
| Markdown answer formatting | Tested |
| Question validation | Tested |
| Loading and error handling | Implemented and tested |

### Important Test Commands

Run these commands from the project root:

```cmd
python -m rag_pipeline.test_context_builder
python -m rag_pipeline.test_live_rag_pipeline
python -m rag_pipeline.test_multilingual_rag
python -m rag_pipeline.test_language_config
```

Use the project's virtual environment when executing the commands.

---

## 15. Environment Configuration

The backend requires a Gemini API key configured through the project's `.env` file.

The frontend requires the backend URL in `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Firebase web application configuration must also be configured in `frontend/src/lib/firebase.js`.

**Security:** Do not commit `.env`, `.env.local`, API keys, passwords or other private credentials to GitHub.

---

## 16. Current Project Scope and Limitations

- The indexed agricultural knowledge base currently contains 189 approved Tomato, Potato and Wheat chunks.
- Rice and government scheme datasets remain excluded from retrieval until their review and approval requirements are satisfied.
- Crop-specific retrieval is implemented for Tomato, Potato and Wheat.
- Four-language support is implemented, but generated translations and agricultural terminology should still be reviewed for accuracy.
- The voice feature is currently a placeholder and does not yet provide complete voice input/output functionality.
- Firebase authentication is implemented on the frontend. Server-side Firebase ID token verification for protected backend endpoints remains a security improvement to implement.
- Agricultural recommendations, particularly pesticide and fertilizer applications, should be verified against current official guidance, product labels and local agricultural experts.

---

## 17. Project Outcome

The Smart Farming Assistant has progressed from an agricultural vector knowledge base into an integrated multilingual AI-powered agricultural guidance application.

The completed implementation combines:

- Verified agricultural knowledge retrieval.
- Semantic vector search using ChromaDB.
- Retrieval-Augmented Generation.
- Gemini-based answer generation.
- English, Tamil, Hindi and Kannada support.
- Crop-specific agricultural retrieval.
- FastAPI backend services.
- Next.js farmer-facing frontend.
- Firebase-based user authentication.
- Source citations and formatted responses.

The project establishes a foundation for delivering accessible, multilingual and evidence-grounded agricultural guidance to farmers.
