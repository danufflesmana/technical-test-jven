"""
run_pipeline.py  –  Master runner for all 3 steps
===================================================
Run from the /src directory:
    python run_pipeline.py
"""

import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

steps = [
    ("Step 1/3 – Generating mock dataset", "generate_mock_data.py"),
    ("Step 2/3 – Applying filters (Part 1)", "part1_filter.py"),
    ("Step 3/3 – Classifying accounts (Part 2)", "part2_classify.py"),
]

for label, script in steps:
    print(f"\n{'='*55}")
    print(f"  {label}")
    print(f"{'='*55}")
    result = subprocess.run([sys.executable, script], capture_output=False)
    if result.returncode != 0:
        print(f"\n❌ Failed at: {script}")
        sys.exit(1)

print("\n✅ Pipeline complete! Check data/ and output/ directories.")
