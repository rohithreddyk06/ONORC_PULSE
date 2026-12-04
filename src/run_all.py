"""Run the full ONORC-PULSE final-review reproducibility pipeline."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
steps = [
    [sys.executable, "src/build_official_panel.py"],
    [sys.executable, "src/run_models.py"],
    [sys.executable, "src/verify_transcription.py"],
    [sys.executable, "src/run_final_robustness.py"],
    [sys.executable, "src/build_historical_context.py"],
    [sys.executable, "src/build_final_provenance_and_figures.py"],
    [sys.executable, "src/make_paper_figures.py"],
    [sys.executable, "src/test_final_pipeline.py"],
]
for i, command in enumerate(steps, 1):
    print(f"\n[{i}/{len(steps)}] {' '.join(command)}", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)
print("\nAll data, model, robustness, historical-context, figure and test steps completed.")
print("Compile the IEEE paper separately from report/ using the commands in README.md.")
