"""Settings read from the environment."""

import os

MODEL = os.getenv("LC_MODEL", "google_genai:gemini-3.5-flash")
