"""Zero-dependency Python client and CLI for Doubao Seed-TTS 2.0."""
from .client import DEFAULT_RESOURCE, DEFAULT_SPEAKER, TTSError, synthesize

__all__ = ["synthesize", "TTSError", "DEFAULT_SPEAKER", "DEFAULT_RESOURCE"]
__version__ = "0.1.0"
