"""
Evaluation framework for the RAG feedback intelligence system.
Evaluates retrieval quality and generation quality.
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
from typing import Dict, List, Tuple
import sys
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent))
from config import Config
from generation.query_system import QuerySystem


class FeedbackRAGEvaluator:
    """Evaluate RAG system performance."""
    
    def __init__(self, company: str):
        """Initialize evaluator."""
        self.company = company
        self.query_system = QuerySystem(company, use_llm=True)
        
        # Load test queries
        self.test_queries = self._load_test_queries()
    
    def _load_test_queries(self) -> List[Dict]:
        """Load test queries from config."""
        queries_path = Config.CONFIG_DIR / "test_queries.json"
        
        if queries_path.exists():
            with open(queries_path, 'r') as f:
                data = json.load(f)
                return data.get('queries', [])
        
        # Default test queries if file doesn't exist
        return [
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
                "expected_themes": ["update problems", "new bugs"]
            }
        ]
    
    def evaluate_retrieval_quality(self, top_k: int = 10) -> Dict:
        """
        Evaluate retrieval quality metrics.
        
        Args:
            top_k: Number of results to retrieve per query
        
        Returns:
            Dictionary with retrieval metrics
        """
        print(f"\n{'='*60}")
        print(f"📊 EVALUATING RETRIEVAL QUALITY")
        print(f"{'='*60}\n")
        
        results = []
        
        for test_query in self.test_queries:
            query = test_query['query']
            print(f"Query: {query}")
            
            # Retrieve results
            retrieved = self.query_system.search(query, top_k=top_k)
            
            # Calculate metrics
            num_results = len(retrieved)
            avg_similarity = retrieved['similarity_score'].mean() if num_results > 0 else 0
            
            # Check sentiment distribution
            if 'sentiment_score' in retrieved.columns:
                sentiment_distribution = retrieved['sentiment_score'].describe()
            else:
                sentiment_distribution = None
            
            results.append({
                'query_id': test_query['id'],
                'query': query,
                'num_results': num_results,
                'avg_similarity': avg_similarity,
                'min_similarity': retrieved['similarity_score'].min() if num_results > 0 else 0,
                'max_similarity': retrieved['similarity_score'].max() if num_results > 0 else 0
            })
            
            print(f"  Results: {num_results}, Avg similarity: {avg_similarity:.3f}\n")
        
        # Aggregate metrics
        df_results = pd.DataFrame(results)
        
        summary = {
            'company': self.company,
            'num_queries': len(self.test_queries),
            'avg_results_per_query': df_results['num_results'].mean(),
            'avg_similarity_overall': df_results['avg_similarity'].mean(),
            'queries_with_results': (df_results['num_results'] > 0).sum(),
            'coverage_rate': (df_results['num_results'] > 0).mean() * 100
        }
        
        print(f"\n✅ Retrieval Evaluation Summary:")
        print(f"   Queries tested: {summary['num_queries']}")
        print(f"   Avg results per query: {summary['avg_results_per_query']:.1f}")
        print(f"   Avg similarity: {summary['avg_similarity_overall']:.3f}")
        print(f"   Coverage rate: {summary['coverage_rate']:.1f}%")
        
        return {
            'summary': summary,
            'detailed_results': results
        }
    
    def evaluate_generation_quality(self, top_k: int = 10) -> Dict:
        """
        Evaluate generation quality (grounding, hallucination).
        
        Args:
            top_k: Number of results to use for generation
        
        Returns:
            Dictionary with generation metrics
        """
        print(f"\n{'='*60}")
        print(f"💬 EVALUATING GENERATION QUALITY")
        print(f"{'='*60}\n")
        
        results = []
        
        for test_query in self.test_queries:
            query = test_query['query']
            print(f"Query: {query}")
            
            # Generate answer
            result = self.query_system.generate_answer(query, top_k=top_k)
            
            answer = result['answer']
            num_sources = result['num_sources']
            
            # Simple metrics
            answer_length = len(answer)
            contains_uncertainty = any(word in answer.lower() for word in [
                'unclear', 'insufficient', 'limited', 'uncertain', 'not enough'
            ])
            
            results.append({
                'query_id': test_query['id'],
                'query': query,
                'answer_length': answer_length,
                'num_sources_used': num_sources,
                'contains_uncertainty': contains_uncertainty,
                'answer_preview': answer[:200] + "..." if len(answer) > 200 else answer
            })
            
            print(f"  Answer length: {answer_length} chars")
            print(f"  Sources used: {num_sources}")
            print(f"  Contains uncertainty: {contains_uncertainty}\n")
        
        # Aggregate metrics
        df_results = pd.DataFrame(results)
        
        summary = {
            'company': self.company,
            'num_queries': len(self.test_queries),
            'avg_answer_length': df_results['answer_length'].mean(),
            'avg_sources_used': df_results['num_sources_used'].mean(),
            'queries_with_uncertainty': df_results['contains_uncertainty'].sum(),
            'uncertainty_rate': df_results['contains_uncertainty'].mean() * 100
        }
        
        print(f"\n✅ Generation Evaluation Summary:")
        print(f"   Queries tested: {summary['num_queries']}")
        print(f"   Avg answer length: {summary['avg_answer_length']:.0f} chars")
        print(f"   Avg sources used: {summary['avg_sources_used']:.1f}")
        print(f"   Uncertainty rate: {summary['uncertainty_rate']:.1f}%")
        
        return {
            'summary': summary,
            'detailed_results': results
        }
    
    def run_full_evaluation(self) -> Dict:
        """Run complete evaluation suite."""
        print(f"\n{'='*60}")
        print(f"🚀 RUNNING FULL EVALUATION: {self.company.upper()}")
        print(f"{'='*60}")
        
        timestamp = datetime.now().isoformat()
        
        # Run evaluations
        retrieval_results = self.evaluate_retrieval_quality()
        generation_results = self.evaluate_generation_quality()
        
        # Combine results
        full_results = {
            'company': self.company,
            'timestamp': timestamp,
            'retrieval': retrieval_results,
            'generation': generation_results
        }
        
        # Save results
        output_dir = Config.DATA_DIR / "evaluation_results"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_path = output_dir / f"{self.company}_evaluation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(output_path, 'w') as f:
            json.dump(full_results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {output_path}")
        
        return full_results


def evaluate_all_companies():
    """Evaluate all companies and create comparison report."""
    print("=" * 60)
    print("🎯 EVALUATING ALL COMPANIES")
    print("=" * 60)
    
    all_results = {}
    
    for company in ['spotify', 'notion', 'uber']:
        try:
            print(f"\n{'='*60}")
            print(f"Evaluating: {company.upper()}")
            print(f"{'='*60}")
            
            evaluator = FeedbackRAGEvaluator(company)
            results = evaluator.run_full_evaluation()
            all_results[company] = results
        
        except FileNotFoundError:
            print(f"⚠️  No data found for {company}, skipping...")
        
        except Exception as e:
            print(f"❌ Error evaluating {company}: {e}")
    
    # Create comparison summary
    if all_results:
        print(f"\n{'='*60}")
        print("📊 CROSS-COMPANY COMPARISON")
        print(f"{'='*60}\n")
        
        comparison_data = []
        
        for company, results in all_results.items():
            comparison_data.append({
                'Company': company.capitalize(),
                'Avg Results/Query': results['retrieval']['summary']['avg_results_per_query'],
                'Avg Similarity': results['retrieval']['summary']['avg_similarity_overall'],
                'Coverage %': results['retrieval']['summary']['coverage_rate'],
                'Avg Answer Length': results['generation']['summary']['avg_answer_length'],
                'Avg Sources Used': results['generation']['summary']['avg_sources_used']
            })
        
        df_comparison = pd.DataFrame(comparison_data)
        print(df_comparison.to_string(index=False))
        
        # Save comparison
        output_dir = Config.DATA_DIR / "evaluation_results"
        comparison_path = output_dir / f"comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df_comparison.to_csv(comparison_path, index=False)
        
        print(f"\n💾 Comparison saved to: {comparison_path}")
    
    print(f"\n{'='*60}")
    print("🎉 EVALUATION COMPLETE!")
    print(f"{'='*60}")


def main():
    """CLI entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Evaluate RAG system')
    parser.add_argument('--company', type=str,
                       choices=['spotify', 'notion', 'uber', 'all'],
                       default='all',
                       help='Company to evaluate')
    
    args = parser.parse_args()
    
    if args.company == 'all':
        evaluate_all_companies()
    else:
        evaluator = FeedbackRAGEvaluator(args.company)
        evaluator.run_full_evaluation()


if __name__ == "__main__":
    main()
