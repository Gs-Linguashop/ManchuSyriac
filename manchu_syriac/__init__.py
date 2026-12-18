"""Standalone Foholon conversion for Möllendorff Latin."""
from .readings import explain_text, load_preferences, transcribe, transcribe_text
from .spelling import explain_word, transcribe_word

__version__ = "0.1.0"
__all__ = ["transcribe", "transcribe_word", "transcribe_text", "explain_word",
           "explain_text", "load_preferences"]
