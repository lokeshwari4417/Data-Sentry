import pytest
import os
import sys

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.config import settings

# Force test SQLite database in memory or local test db
settings.DATABASE_URL = "sqlite+aiosqlite:///./test_datasentry.db"
