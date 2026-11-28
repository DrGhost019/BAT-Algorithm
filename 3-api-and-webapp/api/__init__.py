"""FastAPI backend package for the Bat Algorithm x Diet Problem web demo."""

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
_CORE_ROOT = _REPO_ROOT / "2-core-and-experiments"
if _CORE_ROOT.exists() and str(_CORE_ROOT) not in sys.path:
    sys.path.insert(0, str(_CORE_ROOT))
