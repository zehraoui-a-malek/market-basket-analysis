import os
from pathlib import Path

RANDOM_SEED = 42

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "raw"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def _resolve_dataset_path():
    """Find the raw dataset without depending on the caller's working directory."""
    env_path = os.environ.get("MBA_DATASET")
    candidates = []
    if env_path:
        candidates.append(Path(env_path).expanduser())
    candidates.extend([
        DATA_DIR / "Online Retail.xlsx",
        DATA_DIR / "retaildf.xlsx",
    ])
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]


PATH = _resolve_dataset_path()
