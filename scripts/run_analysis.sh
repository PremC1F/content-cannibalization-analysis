#!/bin/bash

# Content Intelligence Platform - Analysis Runner
# This script runs the complete analysis pipeline

echo "=========================================="
echo "Content Intelligence Platform"
echo "Analysis Pipeline Runner"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt --quiet

echo ""
echo "=========================================="
echo "Step 1: Running Tests"
echo "=========================================="
python -m pytest tests/ -v

echo ""
echo "=========================================="
echo "Step 2: Generating Embeddings"
echo "=========================================="
python -c "
from src.embedder import ContentEmbedder
import numpy as np

embedder = ContentEmbedder()
titles = ['Stranger Things', 'The Crown', 'Breaking Bad']
descriptions = ['Supernatural mystery', 'Royal drama', 'Crime thriller']
genres = ['Sci-Fi', 'Drama', 'Drama']

print('Generating embeddings...')
embeddings = embedder.embed_content(titles, descriptions, genres)
print(f'✓ Generated embeddings: {embeddings.shape}')
"

echo ""
echo "=========================================="
echo "Step 3: Cannibalization Detection"
echo "=========================================="
python -c "
from src.cannibalization_detector_v2 import CannicalizationDetectorV2
import numpy as np

embeddings = np.random.randn(30, 384)
metadata = [{'title': f'Content {i}', 'genre': 'Drama', 'total_views': 10000} for i in range(30)]

detector = CannicalizationDetectorV2(embeddings, metadata)
pairs = detector.detect_cannibalizing_pairs(threshold=0.6)
clusters = detector.identify_cannibal_clusters(threshold=0.6)
impact = detector.quantify_impact()

print(f'✓ Detected {len(pairs)} cannibalizing pairs')
print(f'✓ Identified {len(clusters)} clusters')
print(f'✓ Estimated revenue impact: \${impact[\"estimated_lost_revenue\"]:,.0f}')
"

echo ""
echo "=========================================="
echo "Step 4: Diversity Ranking"
echo "=========================================="
python -c "
from src.diversity_ranking import DiversityRanker
import numpy as np

np.random.seed(42)
preferences = np.random.uniform(2.5, 4.5, 30)
clusters = [
    {'cluster_id': i, 'items': list(range(i*10, (i+1)*10)), 'cluster_size': 10}
    for i in range(3)
]

ranker = DiversityRanker(preferences, clusters)
results = ranker.ab_test_comparison()

print(f'✓ Engagement trade-off: {results[\"engagement_tradeoff_pct\"]:.2f}%')
print(f'✓ Diversity lift: {results[\"diversity_lift_pct\"]:.2f}%')
"

echo ""
echo "=========================================="
echo "Analysis Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Start API: python -m uvicorn src.app:app --reload"
echo "  2. Run notebooks: jupyter lab"
echo "  3. Test endpoints: bash scripts/test_endpoints.sh"
echo ""
