# main.py

import os
import json
import argparse
import time
from datetime import datetime, timezone
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from utils import parse_document_sections, get_refined_text, get_refined_recipe

def main():
    parser = argparse.ArgumentParser(description="Persona-Driven Document Intelligence System")
    parser.add_argument("--docs_dir", type=str, required=True, help="Directory containing input PDF documents.")
    parser.add_argument("--input_json", type=str, required=True, help="Path to the JSON file defining the persona and job.")
    parser.add_argument("--output_file", type=str, required=True, help="Path to the output JSON file.")
    args = parser.parse_args()

    start_time = time.time()

    with open(args.input_json, 'r', encoding='utf-8') as f:
        input_data = json.load(f)
        persona = input_data.get("persona", {}).get("role", "")
        job_to_be_done = input_data.get("job_to_be_done", {}).get("task", "")

    if not persona or not job_to_be_done:
        print("Error: 'persona.role' and 'job_to_be_done.task' keys must be present in the input JSON.")
        return
    
    print("Loading embedding model...")
    model = SentenceTransformer("/app/local_model/all-MiniLM-L6-v2")


# Load from local path for offline use
    
    query = f"As a {persona}, I need to {job_to_be_done}."
    print(f"Generated Query: {query}")
    query_embedding = model.encode(query, convert_to_tensor=False)

    print(f"Processing documents in {args.docs_dir}...")
    all_sections = []
    doc_files = [f for f in os.listdir(args.docs_dir) if f.lower().endswith('.pdf')]

    for doc_name in doc_files:
        doc_path = os.path.join(args.docs_dir, doc_name)
        try:
            doc_sections = parse_document_sections(doc_path)
            for section in doc_sections:
                section['document'] = doc_name
                all_sections.append(section)
        except Exception as e:
            print(f"Could not process {doc_name}: {e}")

    if not all_sections:
        print("No sections could be extracted. Exiting.")
        return

    print("Generating embeddings for document sections...")
    section_contents = [sec['title'] + " " + sec['content'] for sec in all_sections]
    
    # --- PERFORMANCE OPTIMIZATION ---
    # Process in larger batches to speed up encoding on the CPU.
    section_embeddings = model.encode(
        section_contents, 
        convert_to_tensor=False, 
        show_progress_bar=True,
        batch_size=128 
    )
    
    print("Calculating relevance scores...")
    similarities = cosine_similarity(query_embedding.reshape(1, -1), section_embeddings)[0]

    for i, section in enumerate(all_sections):
        section['relevance_score'] = similarities[i]

    ranked_sections = sorted(all_sections, key=lambda x: x['relevance_score'], reverse=True)

    output = {
        "metadata": {
            "input_documents": doc_files,
            "persona": persona,
            "job_to_be_done": job_to_be_done,
            "processing_timestamp": datetime.now(timezone.utc).isoformat()
        },
        "extracted_sections": [],
        "subsection_analysis": []
    }

    top_n_for_output = min(len(ranked_sections), 5)

    for i, section in enumerate(ranked_sections[:top_n_for_output]):
        output["extracted_sections"].append({
            "document": section['document'],
            "section_title": section['title'],
            "importance_rank": i + 1,
            "page_number": section['page_number']
        })

    print("Performing adaptive sub-section analysis...")
    for section in ranked_sections[:top_n_for_output]:
        if "food" in persona.lower() or "menu" in job_to_be_done.lower() or "recipe" in job_to_be_done.lower():
             refined_text = get_refined_recipe(section['content'], section['title'])
        else:
             refined_text = get_refined_text(section['content'], query_embedding, model)

        output["subsection_analysis"].append({
            "document": section['document'],
            "refined_text": refined_text,
            "page_number": section['page_number']
        })
    
    os.makedirs(os.path.dirname(args.output_file), exist_ok=True)
    with open(args.output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=4)
    
    end_time = time.time()
    print(f"\nProcessing complete in {end_time - start_time:.2f} seconds.")
    print(f"Output saved to {args.output_file}")

if __name__ == "__main__":
    main()
