"""
Comprehensive verification script for Enhanced Content Intelligence Platform
Tests all new features: embeddings, semantic search, LLM analyzer, API
"""

import numpy as np
import sys
import os

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def test_embedder():
    """Test semantic embeddings module"""
    print_section("1. Testing Semantic Embeddings (ContentEmbedder)")
    
    try:
        from src.embedder import ContentEmbedder
        
        embedder = ContentEmbedder()
        print("✓ ContentEmbedder initialized")
        
        # Test embedding generation
        titles = ["Stranger Things", "The Crown", "Breaking Bad"]
        descriptions = ["Supernatural mystery", "Royal drama", "Crime thriller"]
        genres = ["Sci-Fi", "Drama", "Drama"]
        
        print("  Generating embeddings...")
        embeddings = embedder.embed_content(titles, descriptions, genres)
        print(f"✓ Generated embeddings: {embeddings.shape}")
        
        # Test similarity
        sim = embedder.semantic_similarity(embeddings[0], embeddings[1])
        print(f"✓ Semantic similarity working: {sim:.3f}")
        
        # Test top similar
        similar = embedder.get_top_similar(embeddings[0], top_k=3)
        print(f"✓ Top similar search working: {len(similar)} results")
        
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False

def test_semantic_search():
    """Test semantic search engine"""
    print_section("2. Testing Semantic Search Engine")
    
    try:
        from src.semantic_search import SemanticSearchEngine
        
        embeddings = np.random.randn(20, 384)
        metadata = [
            {"title": f"Content {i}", "genre": "Drama", "views": 1000*i}
            for i in range(20)
        ]
        
        engine = SemanticSearchEngine(embeddings, metadata)
        print("✓ SemanticSearchEngine initialized")
        
        # Test search
        results = engine.search_similar(embeddings[0], top_k=5)
        print(f"✓ Search working: {len(results)} results")
        
        # Test theme search
        theme_results = engine.search_by_theme("Drama", top_k=10)
        print(f"✓ Theme search working: {len(theme_results)} results")
        
        # Test competitor finding
        competitors = engine.find_competitors(content_id=0, top_k=5)
        print(f"✓ Competitor search working: {len(competitors)} results")
        
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False

def test_llm_analyzer():
    """Test LLM content analyzer"""
    print_section("3. Testing LLM Content Analyzer")
    
    try:
        from src.llm_analyzer import LLMContentAnalyzer
        
        analyzer = LLMContentAnalyzer()
        print("✓ LLMContentAnalyzer initialized")
        
        # Test analysis
        analysis = analyzer.analyze_content(
            "Stranger Things",
            "Supernatural mystery in small town"
        )
        print(f"✓ Content analysis working")
        print(f"  - Themes: {analysis['themes']}")
        print(f"  - Audiences: {analysis['audience_segments']}")
        print(f"  - Risk: {analysis['cannibalization_risk']}")
        
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False

def test_cannibalization_v2():
    """Test enhanced cannibalization detector"""
    print_section("4. Testing Enhanced Cannibalization Detector")
    
    try:
        from src.cannibalization_detector_v2 import CannicalizationDetectorV2
        
        embeddings = np.random.randn(30, 384)
        metadata = [
            {"title": f"Content {i}", "genre": "Drama", "total_views": 10000}
            for i in range(30)
        ]
        
        detector = CannicalizationDetectorV2(embeddings, metadata)
        print("✓ CannicalizationDetectorV2 initialized")
        
        # Test detection
        pairs = detector.detect_cannibalizing_pairs(threshold=0.6)
        print(f"✓ Detected {len(pairs)} cannibalizing pairs")
        
        # Test clustering
        clusters = detector.identify_cannibal_clusters(threshold=0.6)
        print(f"✓ Identified {len(clusters)} clusters")
        
        # Test impact
        impact = detector.quantify_impact()
        print(f"✓ Impact quantified: ${impact['estimated_lost_revenue']:,.0f}")
        
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False

def test_api_imports():
    """Test FastAPI application imports"""
    print_section("5. Testing FastAPI Application")
    
    try:
        from src.app import app
        print("✓ FastAPI app imported successfully")
        
        # Check routes
        routes = [route.path for route in app.routes]
        expected_routes = ['/health', '/semantic_search', '/cannibalization', '/ranking_comparison']
        
        for route in expected_routes:
            if route in routes:
                print(f"✓ Route {route} exists")
            else:
                print(f"✗ Route {route} missing")
                return False
        
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False

def test_pytest_suite():
    """Run pytest test suite"""
    print_section("6. Running Pytest Test Suite")
    
    try:
        import pytest
        
        print("Running all tests...")
        exit_code = pytest.main([
            'tests/',
            '-v',
            '--tb=short',
            '-q'
        ])
        
        if exit_code == 0:
            print("✓ All pytest tests passed")
            return True
        else:
            print(f"✗ Some tests failed (exit code: {exit_code})")
            return False
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False

def test_integration():
    """Test full integration workflow"""
    print_section("7. Testing Full Integration Workflow")
    
    try:
        from src.embedder import ContentEmbedder
        from src.semantic_search import SemanticSearchEngine
        from src.cannibalization_detector_v2 import CannicalizationDetectorV2
        from src.diversity_ranking import DiversityRanker
        
        # Step 1: Generate embeddings
        embedder = ContentEmbedder()
        titles = ["Content A", "Content B", "Content C", "Content D", "Content E"]
        descriptions = ["Action movie", "Drama series", "Action thriller", "Comedy show", "Drama film"]
        genres = ["Action", "Drama", "Action", "Comedy", "Drama"]
        
        embeddings = embedder.embed_content(titles, descriptions, genres)
        print(f"✓ Step 1: Generated {embeddings.shape[0]} embeddings")
        
        # Step 2: Setup metadata
        metadata = [
            {"title": t, "genre": g, "views": 10000, "total_views": 10000}
            for t, g in zip(titles, genres)
        ]
        
        # Step 3: Semantic search
        search_engine = SemanticSearchEngine(embeddings, metadata)
        results = search_engine.search_similar(embeddings[0], top_k=3)
        print(f"✓ Step 2: Found {len(results)} similar items")
        
        # Step 4: Detect cannibalization
        detector = CannicalizationDetectorV2(embeddings, metadata)
        pairs = detector.detect_cannibalizing_pairs(threshold=0.5)
        clusters = detector.identify_cannibal_clusters(threshold=0.5)
        print(f"✓ Step 3: Detected {len(pairs)} pairs, {len(clusters)} clusters")
        
        # Step 5: Diversity ranking
        preferences = np.random.uniform(2.5, 4.5, len(embeddings))
        ranker = DiversityRanker(preferences, clusters)
        ranking = ranker.diversity_constrained_ranking(top_k=3, diversity_weight=0.3)
        print(f"✓ Step 4: Generated diversity ranking with {len(ranking)} items")
        
        # Step 6: A/B test
        ab_results = ranker.ab_test_comparison()
        print(f"✓ Step 5: A/B test completed")
        print(f"  - Engagement tradeoff: {ab_results['engagement_tradeoff_pct']:.2f}%")
        print(f"  - Diversity lift: {ab_results['diversity_lift_pct']:.2f}%")
        
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n" + "="*70)
    print("  CONTENT INTELLIGENCE PLATFORM - ENHANCED VERIFICATION")
    print("="*70)
    print("\nTesting all new features: embeddings, search, LLM, API, integration")
    
    results = []
    
    # Run all tests
    results.append(("Semantic Embeddings", test_embedder()))
    results.append(("Semantic Search", test_semantic_search()))
    results.append(("LLM Analyzer", test_llm_analyzer()))
    results.append(("Cannibalization V2", test_cannibalization_v2()))
    results.append(("FastAPI Application", test_api_imports()))
    results.append(("Pytest Suite", test_pytest_suite()))
    results.append(("Full Integration", test_integration()))
    
    # Summary
    print_section("VERIFICATION SUMMARY")
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:10s} {name}")
        if not passed:
            all_passed = False
    
    print("\n" + "="*70)
    if all_passed:
        print("✓✓✓ ALL ENHANCED FEATURES VERIFIED SUCCESSFULLY ✓✓✓")
        print("\nNext steps:")
        print("  1. Start API: python -m uvicorn src.app:app --reload")
        print("  2. Test endpoints: bash scripts/test_endpoints.sh")
        print("  3. Run notebooks: jupyter lab")
    else:
        print("✗✗✗ SOME FEATURES FAILED VERIFICATION ✗✗✗")
        print("\nCheck error messages above for details")
    print("="*70 + "\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
