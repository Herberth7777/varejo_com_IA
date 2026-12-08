"""Ponto de entrada para o aplicativo dedicado no PythonAnywhere."""

import os
import sys
from pathlib import Path

base = Path.home() / "varejocomia_hub"
os.environ["HUB_DATA_DIR"] = str(base / "dados")
os.environ["HUB_ENV_FILE"] = str(base / ".env")
sys.path.insert(0, str(base / "projeto" / "hub_web"))

from app import criar_app

application = criar_app()
