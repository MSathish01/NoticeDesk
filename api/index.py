import sys
from pathlib import Path

# Add repo root and backend directory to Python path for Vercel serverless runtime
ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"

for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from backend.main import app  # noqa: E402, F401
