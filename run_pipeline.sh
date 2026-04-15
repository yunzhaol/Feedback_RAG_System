#!/bin/bash
set -e
export PYTHONWARNINGS="ignore"

echo "========================================"
echo "  Feedback RAG System - Full Pipeline"
echo "========================================"

cd "$(dirname "$0")"
source ~/feedback-venv/bin/activate

echo ""
echo "[1/4] Collecting Android reviews..."
python src/data_collection/scrape_app_reviews.py --app spotify --platform android --max-reviews 2000
python src/data_collection/scrape_app_reviews.py --app notion --platform android --max-reviews 2000
python src/data_collection/scrape_app_reviews.py --app uber --platform android --max-reviews 2000

echo ""
echo "[2/4] Preprocessing..."
python src/preprocessing/pipeline.py --companies spotify notion uber

echo ""
echo "[3/4] Building vector database..."
python src/retrieval/build_vector_db.py

echo ""
echo "[4/4] Launching app — open http://localhost:8501 in your browser"
streamlit run streamlit_app/app.py
