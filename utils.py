# utils.py

import fitz  # PyMuPDF
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import re
from collections import Counter

def get_refined_text(section_content: str, query_embedding: np.ndarray, model: SentenceTransformer, top_k: int = 3) -> str:
    """
    Performs generic, query-focused extractive summarization on a section's content.
    """
    sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?|\!)\s', section_content)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]

    if not sentences:
        return section_content[:700]

    sentence_embeddings = model.encode(sentences, convert_to_tensor=False, batch_size=64)
    similarities = cosine_similarity(query_embedding.reshape(1, -1), sentence_embeddings)[0]
    top_indices = sorted(np.argsort(similarities)[-top_k:][::-1])
    refined_text = " ".join([sentences[i] for i in top_indices])
    return refined_text

def get_refined_recipe(section_content: str, section_title: str) -> str:
    """
    A specialized function to extract recipe-like text (ingredients, instructions).
    """
    try:
        normalized_content = ' '.join(section_content.split())
        match = re.search(re.escape(section_title), normalized_content, re.IGNORECASE)
        if match:
            start_index = match.end()
            return normalized_content[start_index:start_index+500].strip()
    except Exception:
        pass
    return section_content[:700]

def parse_document_sections(doc_path: str) -> list:
    """
    Parses a PDF document to extract sections using a robust and efficient heuristic.
    This version creates slightly larger, more coherent chunks to improve speed.
    """
    doc = fitz.open(doc_path)
    sections = []
    
    font_sizes = Counter()
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            if b['type'] == 0:
                for l in b["lines"]:
                    for s in l["spans"]:
                        font_sizes[round(s['size'])] += 1
    
    if not font_sizes:
        doc.close()
        return []

    body_size = font_sizes.most_common(1)[0][0]
    
    current_title = "Introduction"
    current_content = ""
    current_page = 1

    for page_num, page in enumerate(doc):
        blocks = page.get_text("blocks") # Get text blocks with paragraph structure
        for b in blocks:
            block_text = b[4].strip()
            if not block_text:
                continue

            # Simple heuristic: A short block of text might be a heading.
            # This is less granular but faster than font analysis per span.
            if len(block_text.split()) < 10 and not block_text.endswith('.'):
                if current_content.strip():
                    sections.append({"title": current_title, "content": current_content.strip(), "page_number": current_page})
                
                current_title = block_text
                current_content = ""
                current_page = page_num + 1
            else:
                current_content += block_text + "\n"

    if current_content.strip():
        sections.append({"title": current_title, "content": current_content.strip(), "page_number": current_page})

    doc.close()
    return sections
