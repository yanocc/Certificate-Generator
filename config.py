from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"
LOGS_DIR = BASE_DIR / "logs"

NAMES_FILE = ASSETS_DIR / "names.docx"
TEMPLATE_FILE = ASSETS_DIR / "CERT-EDULEAD-2026.pdf"