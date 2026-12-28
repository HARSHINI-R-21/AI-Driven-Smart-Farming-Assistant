"""
RAG Context Builder Module
Project: AI-Driven Smart Farming Assistant with Multilingual Guidance

This module provides a reusable, production-ready context preparation function that formats
raw ChromaDB retrieval results into structured, traceable evidence blocks for a future
LLM-based Retrieval-Augmented Generation (RAG) pipeline.

Key Capabilities:
1. Native ChromaDB Dict Ingestion: Supports raw ChromaDB query output structures (including nested lists).
2. Complete Source Traceability: Preserves chunk ID, crop, topic, publication source, and PDF page numbers.
3. Safe Metadata Fallbacks: Gracefully handles missing, partial, or None metadata values without crashing.
4. Empty Result Protection: Safely handles empty queries, zero matches, or None inputs.
5. Budget & Context Limiting: Enforces chunk count limits (`max_chunks`) and character length bounds (`max_chars`).
6. Structured Outputs: Returns a RAGContext dataclass with both formatted text and structured citation objects.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union


@dataclass
class Citation:
    """Represents source traceability metadata for an individual evidence chunk."""
    rank: int
    chunk_id: str
    crop: str
    topic: str
    source: str
    source_pdf_page: Union[int, str]
    section: Optional[str] = None
    distance: Optional[float] = None

    def to_citation_line(self) -> str:
        """Formats citation as a clean bibliographic reference."""
        page_info = f", Page {self.source_pdf_page}" if self.source_pdf_page not in ("N/A", "0", 0, None) else ""
        return f"[{self.chunk_id}] {self.crop} - {self.topic} | Source: {self.source}{page_info}"


@dataclass
class RAGContext:
    """Container for prepared RAG context, citations, and metadata."""
    context_text: str
    citations: List[Citation] = field(default_factory=list)
    chunk_count: int = 0
    total_characters: int = 0
    is_truncated: bool = False

    def __str__(self) -> str:
        return self.context_text

    def get_chunk_ids(self) -> List[str]:
        return [c.chunk_id for c in self.citations]


def format_rag_context(
    query_results: Optional[Dict[str, Any]],
    max_chunks: Optional[int] = None,
    max_chars: Optional[int] = None,
    include_distance: bool = False,
    empty_fallback: str = "No relevant agricultural knowledge found in the knowledge base."
) -> RAGContext:
    """
    Transforms raw ChromaDB query results into a structured, LLM-ready context block.

    Args:
        query_results: Dictionary returned by ChromaDB collection.query(...) containing
                       'ids', 'documents', 'metadatas', and optionally 'distances'.
        max_chunks: Maximum number of retrieved chunks to include in the context.
        max_chars: Maximum character length budget for the final context string.
        include_distance: Whether to include cosine distance metric in chunk headers.
        empty_fallback: Message returned if no valid results are present.

    Returns:
        RAGContext: Dataclass containing the formatted context string, structured citations,
                    and chunk counts.
    """
    # Guard against None or empty dictionary
    if not query_results or not isinstance(query_results, dict):
        return RAGContext(
            context_text=empty_fallback,
            citations=[],
            chunk_count=0,
            total_characters=len(empty_fallback),
            is_truncated=False
        )

    # Extract primary arrays
    ids_raw = query_results.get("ids", [])
    docs_raw = query_results.get("documents", [])
    metas_raw = query_results.get("metadatas", [])
    dists_raw = query_results.get("distances", [])

    # ChromaDB query returns nested lists [[...]] for single queries.
    # Unwrap outer list if nested.
    ids = ids_raw[0] if ids_raw and isinstance(ids_raw[0], list) else ids_raw
    docs = docs_raw[0] if docs_raw and isinstance(docs_raw[0], list) else docs_raw
    metas = metas_raw[0] if metas_raw and isinstance(metas_raw[0], list) else metas_raw
    dists = dists_raw[0] if dists_raw and isinstance(dists_raw[0], list) else dists_raw

    # Ensure list types
    ids = list(ids) if ids is not None else []
    docs = list(docs) if docs is not None else []
    metas = list(metas) if metas is not None else []
    dists = list(dists) if dists is not None else []

    num_records = min(len(ids), len(docs))
    if num_records == 0:
        return RAGContext(
            context_text=empty_fallback,
            citations=[],
            chunk_count=0,
            total_characters=len(empty_fallback),
            is_truncated=False
        )

    formatted_chunks: List[str] = []
    citations: List[Citation] = []
    current_char_count = 0
    is_truncated = False

    for idx in range(num_records):
        rank = idx + 1

        # Check max_chunks limit
        if max_chunks is not None and len(citations) >= max_chunks:
            is_truncated = True
            break

        # Safe extraction of chunk ID and document text
        chunk_id = str(ids[idx]).strip() if idx < len(ids) and ids[idx] else f"CHUNK_{rank:03d}"
        doc_text = str(docs[idx]).strip() if idx < len(docs) and docs[idx] is not None else ""
        metadata = metas[idx] if idx < len(metas) and isinstance(metas[idx], dict) else {}
        distance_val = dists[idx] if idx < len(dists) and dists[idx] is not None else None

        # Safe metadata extraction with default fallbacks
        crop = str(metadata.get("crop") or "Unspecified Crop").strip()
        topic = str(metadata.get("topic") or "General Agriculture").strip()
        source = str(metadata.get("source") or "Official Agricultural Advisory").strip()
        section = metadata.get("section")
        section_str = str(section).strip() if section not in (None, "") else None

        raw_page = metadata.get("source_pdf_page")
        if raw_page in (None, "", 0, "0"):
            page_str = "N/A"
        else:
            page_str = str(raw_page).strip()

        # Build structured citation object
        citation = Citation(
            rank=rank,
            chunk_id=chunk_id,
            crop=crop,
            topic=topic,
            source=source,
            source_pdf_page=page_str,
            section=section_str,
            distance=float(distance_val) if distance_val is not None else None
        )

        # Build clear, LLM-parseable evidence block
        header_lines = [
            f"[EVIDENCE CHUNK {rank} | ID: {chunk_id}]",
            f"Crop: {crop} | Topic: {topic}",
            f"Source: {source} (PDF Page: {page_str})"
        ]
        if section_str:
            header_lines[2] += f" | Section: {section_str}"

        if include_distance and distance_val is not None:
            header_lines.append(f"Cosine Distance: {distance_val:.4f}")

        block_lines = [
            "---",
            "\n".join(header_lines),
            "Content:",
            doc_text,
            f"[END CHUNK {rank} | ID: {chunk_id}]",
            "---"
        ]
        chunk_block = "\n".join(block_lines)

        # Context character length budget check
        delimiter_overhead = 2 if formatted_chunks else 0
        projected_length = current_char_count + len(chunk_block) + delimiter_overhead

        if max_chars is not None and projected_length > max_chars:
            # If no chunks added yet and this single chunk is too long, truncate it
            if not formatted_chunks:
                available_chars = max(100, max_chars - 40)
                truncated_text = doc_text[:available_chars] + " ... [Content truncated to meet context limit]"
                block_lines[3] = truncated_text
                chunk_block = "\n".join(block_lines)
                formatted_chunks.append(chunk_block)
                citations.append(citation)
            is_truncated = True
            break

        formatted_chunks.append(chunk_block)
        citations.append(citation)
        current_char_count += len(chunk_block) + delimiter_overhead

    final_context = "\n\n".join(formatted_chunks)

    return RAGContext(
        context_text=final_context,
        citations=citations,
        chunk_count=len(citations),
        total_characters=len(final_context),
        is_truncated=is_truncated
    )


def format_citations_markdown(citations: List[Citation]) -> str:
    """Formats a list of citations into a Markdown list suitable for LLM references."""
    if not citations:
        return "No citations available."
    lines = ["### Referenced Sources & Evidence:"]
    for c in citations:
        lines.append(f"- **[{c.chunk_id}]** *{c.crop} - {c.topic}*: {c.source} (Page {c.source_pdf_page})")
    return "\n".join(lines)


def build_rag_prompt(
    question: str,
    context: Union[RAGContext, str],
    system_instruction: Optional[str] = None
) -> str:
    """
    Constructs an LLM prompt combining farmer question, retrieved context,
    and grounding guidelines.
    """
    context_str = str(context)
    default_instruction = (
        "You are an AI-Driven Smart Farming Assistant. Provide practical, accurate agricultural advice "
        "strictly grounded in the provided Evidence Chunks. Cite the source Chunk IDs (e.g., [WHEAT_027]) "
        "where appropriate. If the context does not contain sufficient details to answer, state this clearly."
    )
    instruction = system_instruction or default_instruction

    prompt_parts = [
        "================================================================================",
        "SYSTEM INSTRUCTIONS:",
        instruction,
        "================================================================================",
        "RETRIEVED AGRICULTURAL CONTEXT:",
        context_str,
        "================================================================================",
        "FARMER QUESTION:",
        question.strip(),
        "================================================================================",
        "GROUNDED ASSISTANT ANSWER:"
    ]
    return "\n\n".join(prompt_parts)
