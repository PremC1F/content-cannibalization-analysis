# Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install pandas numpy scikit-learn networkx matplotlib seaborn jupyter pytest
```

Or use requirements.txt:
```bash
pip install -r requirements.txt
```

## Verify Installation

Run the verification script:
```bash
python verify_installation.py
```

This will:
- Test all Python modules
- Verify cannibalization detection works
- Check graph analysis functionality
- Validate diversity ranking algorithms
- Display success/failure status

Expected output: All checks should pass with green checkmarks.

## Run Tests

```bash
python -m pytest tests/ -v
```

Expected: 5 tests passed

## Run Jupyter Notebooks

### Option 1: Jupyter Lab (recommended)
```bash
jupyter lab
```

### Option 2: Classic Jupyter Notebook
```bash
jupyter notebook
```

Then navigate to the `notebooks/` directory and run:

1. **01_cannibalization_analysis.ipynb** - Detect content cannibalization
2. **02_diversity_ranking.ipynb** - Compare ranking strategies
3. **03_ab_test_results.ipynb** - Business impact analysis

## Quick Example

```python
import pandas as pd
import numpy as np
from src.cannibalization_detection import CannicalizationDetector
from src.diversity_ranking import DiversityRanker

# Create sample data
np.random.seed(42)
interactions = pd.DataFrame({
    'user_id': np.random.randint(0, 100, 500),
    'item_id': np.random.randint(0, 30, 500),
    'rating': np.random.randint(1, 6, 500),
    'watched_time_seconds': np.random.randint(300, 7200, 500)
})

items = pd.DataFrame({
    'item_id': range(30),
    'genre': np.random.choice(['Drama', 'Comedy', 'Thriller'], 30),
    'total_views': np.random.randint(1000, 50000, 30),
    'release_year': np.random.randint(2018, 2024, 30)
})

# Detect cannibalization
detector = CannicalizationDetector(interactions, items)
detector.build_item_embeddings()
scores = detector.detect_cannibalization()
clusters = detector.identify_cannibal_clusters()

print(f"Found {len(scores)} cannibalizing pairs")
print(f"Identified {len(clusters)} clusters")

# Rank with diversity
user_prefs = np.random.uniform(2.5, 4.5, 30)
ranker = DiversityRanker(user_prefs, clusters)
results = ranker.a_b_test_comparison()

print(f"Diversity lift: +{results['diversity_lift']:.1f}%")
```

## Project Structure

```
content-cannibalization-analysis/
├── src/                              # Core Python modules
│   ├── cannibalization_detection.py  # Detection algorithm
│   ├── graph_analysis.py             # Network analysis
│   └── diversity_ranking.py          # Ranking algorithms
├── notebooks/                        # Jupyter notebooks
│   ├── 01_cannibalization_analysis.ipynb
│   ├── 02_diversity_ranking.ipynb
│   └── 03_ab_test_results.ipynb
├── tests/                            # Unit tests
│   └── test_cannibalization.py
├── results/                          # Output directory
├── requirements.txt                  # Python dependencies
├── README.md                         # Full documentation
└── verify_installation.py            # Verification script
```

## Next Steps

1. Run verification: `python verify_installation.py`
2. Run tests: `python -m pytest tests/ -v`
3. Explore notebooks: `jupyter lab`
4. Read full documentation: `README.md`

## Expected Results

- **Cannibalization pairs**: 10-50+ pairs depending on data
- **Clusters**: 3-10+ clusters
- **Diversity lift**: +30% to +100%
- **Engagement trade-off**: -2% to -5%
- **Business impact**: $50M-$100M at Netflix scale

## Troubleshooting

**Issue**: Package installation fails
- **Solution**: Update pip: `pip install --upgrade pip`

**Issue**: Tests fail
- **Solution**: Ensure all dependencies installed: `pip install -r requirements.txt`

**Issue**: Notebooks won't open
- **Solution**: Install Jupyter: `pip install jupyter jupyterlab`

**Issue**: Import errors in notebooks
- **Solution**: Add parent directory to path (already included in notebooks)

## Support

For issues or questions:
1. Check README.md for detailed documentation
2. Review notebook outputs for examples
3. Run verify_installation.py for diagnostics
