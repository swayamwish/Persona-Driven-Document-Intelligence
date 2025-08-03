Methodology: A Persona-Driven Semantic Analysis Pipeline
Our approach is a lightweight, offline, and CPU-optimized information retrieval pipeline designed to intelligently extract and prioritize document sections based on a user's specific context. It moves beyond simple keyword matching by leveraging semantic search, which allows the system to understand the meaning and intent behind both the user's request and the document content. The entire process is self-contained, ensuring it meets strict performance and resource constraints.

The pipeline operates in four main stages:

1. Intelligent Document Parsing and Chunking:
   The first step is to deconstruct the unstructured PDFs into meaningful, analyzable chunks. We use the efficient PyMuPDF library for this. Instead of naive page-splitting, our system employs a robust heuristic-based parser. It analyzes the document's structure by identifying font sizes and styles to distinguish between headings and body text. This allows it to create semantically coherent sections (e.g., "Coastal Adventures," "Falafel," "Fill in interactive forms") which are far more effective for analysis than arbitrary pages. This intelligent chunking is the foundation for the system's high relevance scores.

2. Contextual Query Formulation:
   To provide the system with the richest possible context, the user's persona and job_to_be_done are concatenated into a single, descriptive query string (e.g., "As a Food Contractor, I need to prepare a vegetarian buffet-style dinner menu..."). This combined query is then converted into a high-dimensional vector embedding.

3. Semantic Ranking with Sentence-Transformers:
   At the core of our system is the all-MiniLM-L6-v2 sentence-transformer model. This model is ideal for our use case due to its compact size (under 90MB), high performance on CPUs, and powerful semantic capabilities. It converts both the user's query and each document chunk into 384-dimensional vectors. We then calculate the cosine similarity between the query vector and each chunk's vector. A higher similarity score indicates greater relevance. The sections from all documents are then ranked based on these scores to produce the final importance_rank.

4. Adaptive Sub-section Analysis:
   For the top 5 most relevant sections, we perform a more granular analysis. Our system uses an adaptive strategy for this final step. It inspects the persona and job description for keywords (like "food," "recipe," or "menu").

If such keywords are found, it triggers a specialized function designed to extract recipe-like information (ingredients, instructions).

Otherwise, it performs a more general query-focused extractive summarization, identifying and pulling out the sentences within the section that are most semantically similar to the user's original query.

This multi-stage, adaptive pipeline ensures that the final output is not only relevant but also tailored to the specific nature of the user's task.
