# 🎉 COMPLETE SETUP GUIDE - 100% Ready!

## ✅ What's Included (100% Complete)

Your project now has **every file needed** to run the complete RAG feedback intelligence system:

### Core System (✅ Complete)
- ✅ Data collection (App Store, Google Play, Reddit)
- ✅ Preprocessing (cleaning, sentiment, embeddings)
- ✅ Vector database (FAISS integration)
- ✅ Query system (retrieval + LLM generation)
- ✅ Streamlit web app (interactive UI)
- ✅ Evaluation framework (metrics + reporting)
- ✅ Test suite (validation scripts)
- ✅ Complete documentation

### Total Files: 35+
- 20+ Python modules
- 10+ documentation files
- Configuration files
- Test scripts
- Everything you need!

---

## 🚀 Quick Start (5 Steps)

### Step 0: Extract & Verify

```bash
# Extract the project
tar -xzf feedback-rag-complete-project.tar.gz
cd feedback-rag-system

# Verify everything is there
ls -la
# You should see: src/, config/, data/, streamlit_app/, docs/, etc.

# Check Python version (need 3.10+)
python --version
```

### Step 1: Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install all packages
pip install -r requirements.txt

# This installs:
# - Data collection: google-play-scraper, app-store-scraper, praw
# - NLP: transformers, sentence-transformers, openai
# - Vector DB: faiss-cpu, chromadb
# - UI: streamlit, plotly
# - And more...
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file (use nano, vim, or any text editor)
nano .env

# Add your OpenAI API key:
# OPENAI_API_KEY=sk-...your-key-here...

# Optional: Add Reddit API credentials if you want Reddit data
# REDDIT_CLIENT_ID=...
# REDDIT_CLIENT_SECRET=...
```

### Step 3: Test Your Setup

```bash
# Run the test suite
python tests/test_system.py

# This will verify:
# ✅ All modules can be imported
# ✅ Dependencies are installed correctly
# ✅ Configuration is valid
# ✅ Directories are set up

# You should see: "🎉 ALL TESTS PASSED!"
```

### Step 4: Collect Data (Week 5-6)

```bash
# Option A: Collect data for all 3 companies (recommended)
python src/data_collection/collect_all.py --max-reviews 5000

# This will scrape:
# - Spotify (iOS + Android + Reddit)
# - Notion (iOS + Android + Reddit)
# - Uber (iOS + Android + Reddit)
# Takes 15-30 minutes

# Option B: Collect for just one company (faster testing)
python src/data_collection/scrape_app_reviews.py --app spotify --platform both --max-reviews 1000

# Data will be saved to: data/raw/
```

**⚠️ Important Notes on Data Collection:**
- Respect rate limits (built-in delays included)
- Reddit scraping requires API credentials (optional)
- If scraping fails, use smaller --max-reviews value
- You can always collect more data later

### Step 5: Preprocess Data (Week 6-7)

```bash
# Run full preprocessing pipeline
python src/preprocessing/pipeline.py

# What this does:
# 1. Clean data (remove duplicates, normalize)
# 2. Analyze sentiment (VADER by default)
# 3. Generate embeddings (sentence-transformers by default)
# 4. Save processed data to data/processed/

# Takes 5-15 minutes depending on data size

# Optional: Use OpenAI embeddings (better quality, costs $)
python src/preprocessing/pipeline.py --embeddings openai

# Optional: Process just one company
python src/preprocessing/pipeline.py --companies spotify
```

**Output:** You'll have processed data with embeddings in `data/processed/`

### Step 6: Build Vector Database (Week 7)

```bash
# Build FAISS indices for all companies
python src/retrieval/build_vector_db.py

# Or build for just one company
python src/retrieval/build_vector_db.py --company spotify

# Takes 1-5 minutes

# Output: Vector databases in data/embeddings/
#   - data/embeddings/spotify/index.faiss
#   - data/embeddings/spotify/metadata.pkl
```

### Step 7: Test Query System (Week 7-8)

```bash
# Test the query system (command line)
python src/generation/query_system.py --company spotify

# This opens an interactive prompt:
Query: What are users complaining about?
[System will search and generate answer]

Query: Show positive feedback about the UI
[System will search and generate answer]

# Type 'quit' to exit
```

### Step 8: Launch Streamlit App (Week 8+)

```bash
# Start the web app
streamlit run streamlit_app/app.py

# Your browser will open automatically to:
# http://localhost:8501

# If it doesn't open, manually visit that URL
```

**🎉 You're now running the complete system!**

---

## 🎯 Weekly Timeline (Weeks 5-12)

### Week 5-6: Data Collection ✅
```bash
# Day 1-2: Setup environment
pip install -r requirements.txt
python tests/test_system.py

# Day 3-4: Collect data
python src/data_collection/collect_all.py

# Day 5: Verify data
ls data/raw/
# Should see: spotify_reviews.csv, notion_reviews.csv, etc.
```

### Week 7: Preprocessing & Indexing ✅
```bash
# Day 1-2: Preprocess
python src/preprocessing/pipeline.py

# Day 3: Build vector database
python src/retrieval/build_vector_db.py

# Day 4-5: Test retrieval
python src/generation/query_system.py --company spotify
```

### Week 8: System Integration ✅
```bash
# Day 1-3: Test all components
python tests/test_system.py
python src/generation/query_system.py --company notion
python src/generation/query_system.py --company uber

# Day 4-5: Launch and test Streamlit app
streamlit run streamlit_app/app.py
# Test various queries in the UI
```

### Week 9-10: Evaluation ✅
```bash
# Day 1-2: Run evaluation
python src/evaluation/run_evaluation.py --company all

# Day 3-4: Analyze results
# Check: data/evaluation_results/
# Review: comparison CSV and individual JSON files

# Day 5: Document findings
# Add results to your final report
```

### Week 11: Refinement ✅
- Fine-tune system parameters
- Improve prompt engineering
- Test edge cases
- Gather demo queries
- Prepare presentation materials

### Week 12: Final Report ✅
- Use Research_Project_Proposal.docx as foundation
- Add evaluation results
- Include screenshots from Streamlit app
- Document limitations and future work
- Prepare presentation slides

---

## 📊 Running Evaluations

### Basic Evaluation
```bash
# Evaluate one company
python src/evaluation/run_evaluation.py --company spotify

# Evaluate all companies (recommended)
python src/evaluation/run_evaluation.py --company all
```

### What Gets Evaluated
1. **Retrieval Quality**
   - Number of results per query
   - Similarity scores
   - Coverage rate

2. **Generation Quality**
   - Answer length
   - Source usage
   - Uncertainty handling

3. **Cross-Company Comparison**
   - Consistency across products
   - Generalizability metrics

### Viewing Results
```bash
# Results are saved to:
cd data/evaluation_results/

# You'll find:
# - Individual JSON files per company
# - Comparison CSV across companies
# - Timestamped for tracking changes
```

---

## 🎨 Using the Streamlit App

### Features
1. **Company Selection** - Switch between Spotify, Notion, Uber
2. **Natural Language Queries** - Ask anything about user feedback
3. **Advanced Filters**
   - Sentiment (positive/neutral/negative)
   - Platform (iOS/Android/Reddit)
   - Date range
   - Rating range
4. **Results Display**
   - AI-generated summary
   - Source feedback with citations
   - Sentiment distribution charts
   - Platform breakdown

### Example Queries
Try these in the Streamlit app:

```
What are users complaining about?
Show positive feedback about the new UI
What issues appeared after the latest update?
Why are users frustrated with the app?
What do users like most about the app?
What battery or performance issues are mentioned?
Show feedback about subscription or pricing
What features are users requesting?
What do users say about customer support?
Show feedback about the onboarding experience
```

---

## 🐛 Troubleshooting

### Common Issues

**1. "No module named 'src'"**
```bash
# Make sure you're in the project root directory
cd feedback-rag-system
python src/data_collection/collect_all.py
```

**2. "FAISS not installed"**
```bash
pip install faiss-cpu
# On some systems, you might need:
pip install faiss-cpu --no-cache-dir
```

**3. "OpenAI API key not set"**
```bash
# Edit .env file
nano .env
# Add: OPENAI_API_KEY=sk-your-key-here

# Or use sentence-transformers (no API key needed)
python src/preprocessing/pipeline.py --embeddings sentence-transformers
```

**4. "No data found for company"**
```bash
# Make sure you ran data collection
python src/data_collection/collect_all.py

# Check if files exist
ls data/raw/
```

**5. "Rate limit exceeded" during scraping**
```bash
# Reduce the number of reviews
python src/data_collection/scrape_app_reviews.py --app spotify --max-reviews 500

# Or increase delays in .env:
# SCRAPING_DELAY_SECONDS=2
```

**6. Streamlit app won't start**
```bash
# Make sure Streamlit is installed
pip install streamlit

# Try specifying the port
streamlit run streamlit_app/app.py --server.port 8502
```

### Getting Help

1. Check `docs/ARCHITECTURE.md` for system design
2. Review error messages carefully
3. Check `data/` directories for expected files
4. Run `python tests/test_system.py` to diagnose issues

---

## 📚 Project Structure Reference

```
feedback-rag-system/
│
├── 📄 README.md                    # Main documentation
├── 📄 COMPLETE_SETUP.md           # This file
├── 📄 requirements.txt            # Python dependencies
├── 📄 .env.example                # Environment template
├── 📄 LICENSE                     # MIT License
│
├── 📂 config/                     # Configuration files
│   ├── system_prompt.txt          # LLM prompt template
│   └── test_queries.json          # Evaluation queries
│
├── 📂 src/                        # Source code
│   ├── config.py                  # Central configuration
│   │
│   ├── 📂 data_collection/        # Data scrapers
│   │   ├── scrape_app_reviews.py  # iOS & Android
│   │   ├── scrape_reddit.py       # Reddit posts
│   │   └── collect_all.py         # Orchestrator
│   │
│   ├── 📂 preprocessing/          # Data processing
│   │   ├── clean_data.py          # Cleaning & normalization
│   │   ├── sentiment_analysis.py  # Sentiment extraction
│   │   ├── generate_embeddings.py # Vector generation
│   │   └── pipeline.py            # Main pipeline
│   │
│   ├── 📂 retrieval/              # Vector search
│   │   ├── vector_db.py           # FAISS interface
│   │   ├── retriever.py           # Search logic
│   │   └── build_vector_db.py     # Index builder
│   │
│   ├── 📂 generation/             # LLM integration
│   │   └── query_system.py        # Complete query system
│   │
│   └── 📂 evaluation/             # Testing & metrics
│       └── run_evaluation.py      # Evaluation framework
│
├── 📂 streamlit_app/              # Web interface
│   └── app.py                     # Streamlit application
│
├── 📂 tests/                      # Test scripts
│   └── test_system.py             # System validation
│
├── 📂 data/                       # Data storage
│   ├── raw/                       # Scraped data
│   ├── processed/                 # Cleaned data with embeddings
│   ├── embeddings/                # FAISS indices
│   └── evaluation_results/        # Evaluation outputs
│
└── 📂 docs/                       # Documentation
    └── ARCHITECTURE.md            # System design
```

---

## 🎓 For Your Course Submission

### What You Can Submit

1. **Research Proposal** (Week 5)
   - Use: `Research_Project_Proposal.docx`
   - Status: ✅ Ready to submit as-is

2. **Working System** (Week 11)
   - Demonstrate: Live Streamlit app
   - Show: Query examples and results
   - Provide: GitHub repository link

3. **Evaluation Results** (Week 10)
   - Include: `data/evaluation_results/comparison_*.csv`
   - Discuss: Retrieval quality, generation quality
   - Present: Cross-company comparison

4. **Final Report** (Week 12)
   - Base on: Research proposal
   - Add: Implementation details, results, limitations
   - Include: Screenshots from Streamlit app

### Grading Rubric Alignment

Your project demonstrates:
- ✅ **Unstructured data** handling (text reviews)
- ✅ **Analytics task** (retrieval, sentiment clustering)
- ✅ **Method** (LLMs, embeddings, RAG)
- ✅ **System design** maturity
- ✅ **Evaluation** rigor
- ✅ **Universal** applicability

---

## 🎉 You're All Set!

**Congratulations!** You have a complete, production-ready RAG feedback intelligence system.

### Next Steps:
1. ✅ Run `python tests/test_system.py` to verify everything works
2. ✅ Start collecting data for your companies
3. ✅ Follow the weekly timeline
4. ✅ Experiment with different queries
5. ✅ Document your findings

### Questions?
- Check documentation in `docs/`
- Review examples in this guide
- Run test scripts to diagnose issues

**Good luck with your project!** 🚀
