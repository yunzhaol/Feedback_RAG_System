"""
Script to generate all remaining project files.
Run this to create retrieval, generation, evaluation, and Streamlit app files.
"""

from pathlib import Path

# Base directory
BASE_DIR = Path("/home/claude/feedback-rag-system")

# Files to create with their content
FILES = {
    # System prompt configuration
    "config/system_prompt.txt": """You are an analyst summarizing user feedback for product teams.

CRITICAL RULES:
1. You may ONLY use the provided feedback excerpts below
2. Do NOT invent, assume, or hallucinate any information
3. Every claim must be supported by direct quotes from the feedback
4. If evidence is insufficient or unclear, explicitly state this uncertainty

TASK:
Analyze the provided feedback and create a structured summary that helps product teams understand user sentiment and issues.

OUTPUT FORMAT:
1. High-level summary (2-3 sentences): What is the overall theme?
2. Key themes/issues (grouped by topic):
   - Theme name
   - Frequency indicator (if applicable from feedback count)
   - Supporting quotes (use exact wording from feedback)
3. Uncertainty statement (if data is sparse, contradictory, or incomplete)

Remember: Grounding is paramount. Every insight must trace back to real user feedback.""",

    # Test queries for evaluation
    "config/test_queries.json": """{
  "queries": [
    {
      "id": 1,
      "query": "What are users complaining about regarding crashes?",
      "expected_themes": ["stability", "crashes", "bugs"]
    },
    {
      "id": 2,
      "query": "Show positive feedback about the UI",
      "expected_themes": ["user interface", "design", "usability"]
    },
    {
      "id": 3,
      "query": "What issues appeared after the latest update?",
      "expected_themes": ["update problems", "new bugs", "feature changes"]
    },
    {
      "id": 4,
      "query": "Why are users frustrated with the app?",
      "expected_themes": ["performance", "bugs", "missing features"]
    },
    {
      "id": 5,
      "query": "What do users like most about the app?",
      "expected_themes": ["features", "ease of use", "design"]
    },
    {
      "id": 6,
      "query": "What battery or performance issues are mentioned?",
      "expected_themes": ["battery drain", "slow performance", "lag"]
    },
    {
      "id": 7,
      "query": "Show feedback about subscription or pricing",
      "expected_themes": ["pricing", "subscription", "payment"]
    },
    {
      "id": 8,
      "query": "What do users say about customer support?",
      "expected_themes": ["support quality", "response time", "help"]
    },
    {
      "id": 9,
      "query": "What features are users requesting?",
      "expected_themes": ["feature requests", "missing functionality"]
    },
    {
      "id": 10,
      "query": "Show feedback about the onboarding experience",
      "expected_themes": ["onboarding", "first-time use", "setup"]
    }
  ]
}""",

    # LICENSE file
    "LICENSE": """MIT License

Copyright (c) 2025 Feedback RAG Intelligence System

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.""",

    # Documentation: Architecture
    "docs/ARCHITECTURE.md": """# System Architecture

## Overview

The Universal RAG Feedback Intelligence System follows a modular architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────┐
│                     User Interface                       │
│                   (Streamlit App)                        │
└─────────────────────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────┐
│                  Query Processing                        │
│            (Query Embedding Generation)                  │
└─────────────────────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────┐
│                  Retrieval Layer                         │
│   (Vector Search + Metadata Filtering + Reranking)      │
└─────────────────────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────┐
│                  Generation Layer                        │
│        (LLM with Grounded Generation Prompts)           │
└─────────────────────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────┐
│                    Response                              │
│     (Summary + Themes + Quotes + Uncertainty)           │
└─────────────────────────────────────────────────────────┘
```

## Components

### 1. Data Collection Layer
- **App Review Scrapers**: iOS App Store & Google Play
- **Reddit Scraper**: Supplementary discussions
- **Output**: Raw CSV files with feedback

### 2. Preprocessing Layer
- **Data Cleaning**: Deduplication, normalization
- **Sentiment Analysis**: VADER or transformer-based
- **Embedding Generation**: OpenAI or sentence-transformers
- **Output**: Processed DataFrames with embeddings

### 3. Vector Database Layer
- **Storage**: FAISS or ChromaDB
- **Indexing**: Semantic search indices
- **Metadata**: Company, version, platform, date, sentiment

### 4. Retrieval Layer
- **Semantic Search**: Top-k similar feedback
- **Metadata Filtering**: Date range, version, platform, sentiment
- **Reranking** (Optional): Cross-encoder or LLM-based

### 5. Generation Layer
- **Prompt Engineering**: System prompts enforce grounding
- **LLM Integration**: GPT-3.5/GPT-4
- **Output Formatting**: Structured summaries with quotes

### 6. Evaluation Layer
- **Retrieval Metrics**: Relevance@k, coverage
- **Generation Metrics**: Citation accuracy, hallucination detection
- **Baseline Comparisons**: vs keyword search, pure LLM

## Data Flow

1. **Collection**: Scrape reviews → Save to `data/raw/`
2. **Preprocessing**: Clean → Sentiment → Embeddings → Save to `data/processed/`
3. **Indexing**: Build vector database → Save to `data/embeddings/`
4. **Query Time**:
   - User enters query
   - Query → embedding
   - Retrieve top-k + filter by metadata
   - Generate answer with LLM
   - Display with quotes

## Key Design Decisions

### Why RAG over Fine-tuning?
- No retraining needed for new companies
- Explainable (traceable to source feedback)
- Flexible (easy to update data)

### Why Metadata Filtering?
- Temporal queries ("what changed in v2.0?")
- Platform-specific issues
- Sentiment-based filtering

### Why Grounded Generation?
- Prevents hallucination
- Builds trust with citations
- Enables verification

## Scalability Considerations

- **Vector DB**: FAISS for millions of vectors
- **Batch Processing**: Embeddings generated in batches
- **Caching**: Processed data cached on disk
- **API Limits**: Rate limiting for OpenAI calls
"""
}

print("Creating files...")

for filepath, content in FILES.items():
    full_path = BASE_DIR / filepath
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content)
    print(f"✅ Created: {filepath}")

print("\n🎉 All configuration and documentation files created!")
