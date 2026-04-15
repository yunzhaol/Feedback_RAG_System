"""
Quick test script to validate the entire pipeline.
Tests each component to ensure everything is working.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "src"))

from config import Config
import pandas as pd


def test_config():
    """Test configuration."""
    print("\n" + "="*60)
    print("🧪 TEST 1: Configuration")
    print("="*60)
    
    try:
        print(f"✅ Project root: {Config.PROJECT_ROOT}")
        print(f"✅ Data directory: {Config.DATA_DIR}")
        print(f"✅ OpenAI API key: {'Set' if Config.OPENAI_API_KEY else 'Not set'}")
        print(f"✅ Supported apps: {list(Config.SUPPORTED_APPS.keys())}")
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


def test_data_collection():
    """Test if data collection modules can be imported."""
    print("\n" + "="*60)
    print("🧪 TEST 2: Data Collection Modules")
    print("="*60)
    
    try:
        from data_collection.scrape_app_reviews import AppReviewScraper
        from data_collection.scrape_reddit import RedditScraper
        print("✅ App review scraper imported")
        print("✅ Reddit scraper imported")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False


def test_preprocessing():
    """Test preprocessing modules."""
    print("\n" + "="*60)
    print("🧪 TEST 3: Preprocessing Modules")
    print("="*60)
    
    try:
        from preprocessing.clean_data import FeedbackCleaner
        from preprocessing.sentiment_analysis import SentimentAnalyzer
        from preprocessing.generate_embeddings import EmbeddingGenerator
        
        # Test sentiment analyzer
        analyzer = SentimentAnalyzer(method='vader')
        test_text = "This app is amazing!"
        result = analyzer.analyze_text(test_text)
        
        print("✅ Data cleaner imported")
        print("✅ Sentiment analyzer working")
        print(f"   Test: '{test_text}' → sentiment: {result['sentiment_score']:.3f}")
        
        # Test embedding generator
        print("⏳ Testing embedding generator...")
        embedder = EmbeddingGenerator(method='sentence-transformers')
        embedding = embedder.embed_text(test_text)
        print(f"✅ Embedding generator working (dimension: {len(embedding)})")
        
        return True
    except Exception as e:
        print(f"❌ Preprocessing error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_vector_db():
    """Test vector database functionality."""
    print("\n" + "="*60)
    print("🧪 TEST 4: Vector Database")
    print("="*60)
    
    try:
        import faiss
        print("✅ FAISS installed")
        
        # Check if any indices exist
        found_indices = []
        for company in ['spotify', 'notion', 'uber']:
            index_path = Config.EMBEDDINGS_DIR / company / "index.faiss"
            if index_path.exists():
                found_indices.append(company)
        
        if found_indices:
            print(f"✅ Found indices for: {', '.join(found_indices)}")
        else:
            print("⚠️  No vector databases found yet")
            print("   Run: python src/retrieval/build_vector_db.py")
        
        return True
    except ImportError:
        print("❌ FAISS not installed")
        print("   Install: pip install faiss-cpu")
        return False


def test_query_system():
    """Test query system if data is available."""
    print("\n" + "="*60)
    print("🧪 TEST 5: Query System")
    print("="*60)
    
    try:
        from generation.query_system import QuerySystem
        
        # Find first available company
        available_company = None
        for company in ['spotify', 'notion', 'uber']:
            index_path = Config.EMBEDDINGS_DIR / company / "index.faiss"
            if index_path.exists():
                available_company = company
                break
        
        if available_company:
            print(f"⏳ Testing with {available_company}...")
            qs = QuerySystem(available_company, use_llm=False)
            
            # Test search
            test_query = "What are users saying?"
            results = qs.search(test_query, top_k=5)
            
            print(f"✅ Query system working")
            print(f"   Test query: '{test_query}'")
            print(f"   Results: {len(results)} feedback items")
            
            return True
        else:
            print("⚠️  No vector databases available")
            print("   Build database first: python src/retrieval/build_vector_db.py")
            return False
    
    except Exception as e:
        print(f"❌ Query system error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streamlit_imports():
    """Test if Streamlit app can be imported."""
    print("\n" + "="*60)
    print("🧪 TEST 6: Streamlit App")
    print("="*60)
    
    try:
        import streamlit
        print("✅ Streamlit installed")
        
        app_path = Path(__file__).parent.parent / "streamlit_app" / "app.py"
        if app_path.exists():
            print("✅ Streamlit app file exists")
            print(f"   Run: streamlit run {app_path}")
        else:
            print("❌ Streamlit app file not found")
        
        return True
    except ImportError:
        print("❌ Streamlit not installed")
        print("   Install: pip install streamlit")
        return False


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*60)
    print("🚀 RUNNING SYSTEM TESTS")
    print("="*60)
    
    tests = [
        ("Configuration", test_config),
        ("Data Collection", test_data_collection),
        ("Preprocessing", test_preprocessing),
        ("Vector Database", test_vector_db),
        ("Query System", test_query_system),
        ("Streamlit", test_streamlit_imports)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    
    print(f"\nPassed: {passed_tests}/{total_tests}")
    
    if passed_tests == total_tests:
        print("\n🎉 ALL TESTS PASSED!")
        print("\nYou're ready to:")
        print("1. Collect data: python src/data_collection/collect_all.py")
        print("2. Preprocess: python src/preprocessing/pipeline.py")
        print("3. Build index: python src/retrieval/build_vector_db.py")
        print("4. Run app: streamlit run streamlit_app/app.py")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")


if __name__ == "__main__":
    run_all_tests()
