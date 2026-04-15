# Universal RAG Feedback Intelligence System

A Retrieval-Augmented Generation (RAG) system that transforms unstructured user feedback into grounded, explainable insights.

## 🎯 Project Overview

This system enables organizations to query their user feedback (app reviews, social media posts, support tickets) using natural language and receive evidence-backed insights. Unlike traditional sentiment dashboards, it provides **grounded explanations** with direct quotes from real users.

**Key Features:**
- 🔍 Semantic search with metadata filtering (date, version, platform, sentiment)
- 🤖 LLM-powered insight generation with strict grounding requirements
- 📊 Multi-company support (works across different products/domains)
- 🎨 Interactive Streamlit interface
- ✅ Comprehensive evaluation framework

## 📁 Project Structure

```
feedback-rag-system/
├── data/                          # Data storage
│   ├── raw/                       # Raw scraped data
│   ├── processed/                 # Cleaned & preprocessed data
│   └── embeddings/                # Vector database files
├── src/                           # Source code
│   ├── data_collection/           # Scrapers for app reviews
│   ├── preprocessing/             # Cleaning, sentiment, embeddings
│   ├── retrieval/                 # Vector DB and search logic
│   ├── generation/                # LLM integration & prompting
│   └── evaluation/                # Metrics and test queries
├── notebooks/                     # Jupyter notebooks for exploration
├── streamlit_app/                 # Streamlit web interface
├── config/                        # Configuration files
├── tests/                         # Unit tests
└── docs/                          # Documentation
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key (for embeddings & generation)
- 8GB+ RAM (for vector database)

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd feedback-rag-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

2. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=your-api-key-here
```

### Usage

#### 1. Collect Data

```bash
# Collect reviews for all three companies
python src/data_collection/collect_all.py

# Or collect individually
python src/data_collection/scrape_app_reviews.py --app spotify --platform both
python src/data_collection/scrape_app_reviews.py --app notion --platform both
python src/data_collection/scrape_reddit.py --subreddit Notion
```

#### 2. Preprocess Data

```bash
# Run full preprocessing pipeline
python src/preprocessing/pipeline.py

# This will:
# - Clean and deduplicate data
# - Extract sentiment scores
# - Generate embeddings
# - Store in vector database
```

#### 3. Run Streamlit App

```bash
streamlit run streamlit_app/app.py
```

Access the app at `http://localhost:8501`

#### 4. Run Evaluation

```bash
# Run all evaluations
python src/evaluation/run_evaluation.py

# Generate evaluation report
python src/evaluation/generate_report.py
```

## 📊 Sample Queries

Try these queries in the Streamlit app:

- "What are users complaining about regarding crashes?"
- "Show positive feedback about the new UI"
- "What issues appeared after version 2.3?"
- "Why did sentiment drop in the last month?"
- "What do users like most about the app?"

## 🧪 Evaluation

The system includes three evaluation tiers:

1. **Retrieval Quality**: Relevance@k, coverage, cross-company consistency
2. **Generation Quality**: Citation accuracy, hallucination detection, pattern identification
3. **Baseline Comparisons**: vs keyword search, pure LLM, sentiment dashboard

Run full evaluation:
```bash
python src/evaluation/run_evaluation.py --all
```

## 📝 Development Timeline

- **Weeks 5-6**: Data collection & preprocessing ✅
- **Weeks 7-8**: RAG system core implementation
- **Weeks 9-10**: Evaluation & refinement
- **Week 11**: Streamlit app & cross-domain analysis
- **Week 12**: Final report & presentation

## 🛠️ Tech Stack

- **Language**: Python 3.10+
- **Embeddings**: OpenAI text-embedding-ada-002
- **Vector DB**: FAISS (local) / ChromaDB (persistent)
- **LLM**: GPT-3.5-turbo / GPT-4
- **Interface**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Sentiment Analysis**: HuggingFace Transformers

## 📖 Documentation

See `docs/` directory for:
- System architecture
- API documentation
- Evaluation methodology
- Deployment guide

## 🤝 Contributing

This is an academic research project for COMPSCI 9647 at Western University.

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- COMPSCI 9647: Unstructured Data Analytics
- Western University
- OpenAI API for embeddings and generation

## 📧 Contact

For questions or feedback, please open an issue or contact [your email].

---

**Note**: This system is designed for research and educational purposes. Always respect user privacy and terms of service when collecting data.
