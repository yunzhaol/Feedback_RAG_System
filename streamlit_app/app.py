"""
Streamlit web application for Universal Feedback Intelligence System.
Interactive interface for querying user feedback across companies.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from config import Config
from generation.query_system import QuerySystem

# Page configuration
st.set_page_config(
    page_title="Feedback Intelligence System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .source-card {
        background-color: #ffffff;
        border: 1px solid #ddd;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<div class="main-header">🔍 Universal Feedback Intelligence System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Query user feedback using natural language across multiple products</div>', unsafe_allow_html=True)

# Sidebar - Company and Filters
st.sidebar.title("⚙️ Configuration")

# Company selection
company = st.sidebar.selectbox(
    "Select Company",
    options=['spotify', 'notion', 'uber'],
    format_func=lambda x: Config.SUPPORTED_APPS[x]['name'],
    help="Choose which company's feedback to query"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔧 Filters")

# Sentiment filter
sentiment_filter = st.sidebar.selectbox(
    "Sentiment",
    options=['all', 'positive', 'neutral', 'negative'],
    help="Filter feedback by sentiment"
)

# Platform filter
platform_filter = st.sidebar.selectbox(
    "Platform",
    options=['all', 'ios', 'android', 'reddit'],
    help="Filter by platform"
)

# Number of results
top_k = st.sidebar.slider(
    "Number of results",
    min_value=5,
    max_value=50,
    value=10,
    help="How many feedback items to retrieve"
)

# Date range filter
st.sidebar.markdown("#### 📅 Date Range")
use_date_filter = st.sidebar.checkbox("Enable date filtering")

if use_date_filter:
    # Default to last 6 months
    default_end = datetime.now()
    default_start = default_end - timedelta(days=180)
    
    date_start = st.sidebar.date_input(
        "Start date",
        value=default_start,
        max_value=default_end
    )
    
    date_end = st.sidebar.date_input(
        "End date",
        value=default_end,
        max_value=default_end
    )

# Rating filter
st.sidebar.markdown("#### ⭐ Rating Range")
use_rating_filter = st.sidebar.checkbox("Enable rating filtering")

if use_rating_filter:
    rating_range = st.sidebar.slider(
        "Rating range",
        min_value=1.0,
        max_value=5.0,
        value=(1.0, 5.0),
        step=0.5
    )

st.sidebar.markdown("---")

# Initialize query system
@st.cache_resource
def load_query_system(company_name):
    """Load and cache query system."""
    try:
        return QuerySystem(company_name, use_llm=True)
    except FileNotFoundError as e:
        st.error(f"⚠️ Vector database not found for {company_name}. Please run preprocessing and build the vector database first.")
        st.code(f"python src/retrieval/build_vector_db.py --company {company_name}")
        return None
    except Exception as e:
        st.error(f"❌ Error loading query system: {e}")
        return None

# Load system
with st.spinner(f"Loading {Config.SUPPORTED_APPS[company]['name']} data..."):
    qs = load_query_system(company)

if qs is None:
    st.stop()

# Show data statistics
stats = qs.get_statistics()

# Metrics row
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Feedback", f"{stats['total_feedback']:,}")

with col2:
    avg_sentiment = stats['avg_sentiment']
    sentiment_label = "Positive" if avg_sentiment > 0.1 else ("Negative" if avg_sentiment < -0.1 else "Neutral")
    st.metric("Avg Sentiment", f"{avg_sentiment:.2f}", sentiment_label)

with col3:
    date_range_str = f"{stats['date_range']['start']} to {stats['date_range']['end']}"
    st.metric("Date Range", date_range_str)

with col4:
    platforms = stats['platforms']
    platform_str = ", ".join([f"{k.upper()}: {v}" for k, v in platforms.items()])
    st.metric("Platforms", platform_str)

st.markdown("---")

# Main query interface
st.markdown("### 💬 Ask a Question")

# Example queries
with st.expander("📝 Example Queries"):
    st.markdown("""
    - What are users complaining about regarding crashes?
    - Show positive feedback about the new UI
    - What issues appeared after the latest update?
    - Why are users frustrated with the app?
    - What do users like most about the app?
    - What battery or performance issues are mentioned?
    - Show feedback about subscription or pricing
    - What features are users requesting?
    """)

# Query input
query = st.text_input(
    "",
    placeholder="e.g., What are users complaining about?",
    help="Enter your question about user feedback"
)

# Search button
search_clicked = st.button("🔍 Search", type="primary", use_container_width=True)

if search_clicked and query:
    # Build filters
    filters = {}
    
    if sentiment_filter != 'all':
        filters['sentiment'] = sentiment_filter
    
    if platform_filter != 'all':
        filters['platform'] = platform_filter
    
    if use_date_filter:
        filters['date_range'] = (str(date_start), str(date_end))
    
    if use_rating_filter:
        filters['min_rating'] = rating_range[0]
        filters['max_rating'] = rating_range[1]
    
    # Execute query
    with st.spinner("🔍 Searching and analyzing feedback..."):
        result = qs.generate_answer(query, top_k=top_k, filters=filters)
    
    # Display results
    st.markdown("---")
    st.markdown("### 📊 Analysis")
    
    # Answer
    st.markdown("#### 💡 Summary")
    st.markdown(result['answer'])
    
    st.markdown("---")
    
    # Sources
    st.markdown(f"#### 📚 Source Feedback ({result['num_sources']} items)")
    
    if result['sources']:
        # Sentiment distribution chart
        sentiments = [s['sentiment'] for s in result['sources']]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Show sources
            for i, source in enumerate(result['sources'], 1):
                with st.expander(
                    f"[{i}] {source['platform'].upper()} | "
                    f"Rating: {source['rating'] if source['rating'] else 'N/A'} | "
                    f"{source['date']} | "
                    f"Sentiment: {source['sentiment']:.2f}"
                ):
                    st.write(source['text'])
                    st.caption(f"Similarity: {source['similarity']:.3f}")
        
        with col2:
            # Sentiment distribution
            st.markdown("##### Sentiment Distribution")
            
            sentiment_counts = {
                'Positive': sum(1 for s in sentiments if s > 0.1),
                'Neutral': sum(1 for s in sentiments if -0.1 <= s <= 0.1),
                'Negative': sum(1 for s in sentiments if s < -0.1)
            }
            
            fig = go.Figure(data=[
                go.Pie(
                    labels=list(sentiment_counts.keys()),
                    values=list(sentiment_counts.values()),
                    marker=dict(colors=['#2ecc71', '#95a5a6', '#e74c3c'])
                )
            ])
            fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig, use_container_width=True)
            
            # Platform distribution
            st.markdown("##### Platform Distribution")
            platform_counts = {}
            for source in result['sources']:
                platform = source['platform']
                platform_counts[platform] = platform_counts.get(platform, 0) + 1
            
            fig2 = go.Figure(data=[
                go.Bar(
                    x=list(platform_counts.keys()),
                    y=list(platform_counts.values()),
                    marker=dict(color='#3498db')
                )
            ])
            fig2.update_layout(
                height=250,
                margin=dict(l=0, r=0, t=0, b=0),
                xaxis_title="Platform",
                yaxis_title="Count"
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    else:
        st.info("No sources found matching your criteria.")
    
    # Filters applied
    if filters:
        with st.expander("🔧 Filters Applied"):
            st.json(filters)

elif search_clicked and not query:
    st.warning("⚠️ Please enter a query")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9rem;">
    Universal RAG Feedback Intelligence System | COMPSCI 9647 | Western University
</div>
""", unsafe_allow_html=True)
