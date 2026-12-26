"""Write app/docs/visualization_data_sources.md from the variable catalogue (so the doc cannot drift from the code).

    .venv/bin/python app/tools/make_viz_docs.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.core.circuit import mapping_markdown  # noqa: E402
from app.core.variables import data_sources_markdown  # noqa: E402

OUT = ROOT / "app" / "docs" / "visualization_data_sources.md"
OUT_CIRCUIT = ROOT / "app" / "docs" / "circuit_animation_mapping.md"

if __name__ == "__main__":
    OUT.write_text(data_sources_markdown() + "\n")
    OUT_CIRCUIT.write_text(mapping_markdown() + "\n")
    print(f"wrote {OUT}")
    print(f"wrote {OUT_CIRCUIT}")
