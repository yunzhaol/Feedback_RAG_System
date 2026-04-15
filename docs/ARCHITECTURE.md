# System Architecture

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
