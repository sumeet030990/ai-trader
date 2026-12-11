# Entry point for `fastapi dev` / `fastapi run`. The real app lives in app/main.py.
from app.main import app

__all__ = ["app"]
