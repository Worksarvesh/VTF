"""
Voice-to-FIR System Feature Package (FORM-IF1 Section 173 BNSS).
Standalone drop-in module for Indian Police Management Systems.
"""

from .normalizer import (
    normalize_intake_text,
    convert_spoken_date,
    convert_spoken_numbers,
    correct_phonetics,
)
from .legal_db import (
    search_statutes,
    match_statutory_sections,
    LEGAL_SECTIONS,
)
from .legal_glossary import (
    search_glossary,
    get_categories,
)
from .extractor_py import (
    extract_fir_fields,
)
from .transcriber import (
    transcribe_audio_pcm,
    get_whisper_model,
)
from .pms_connector import (
    convert_fir_to_pms_case,
    export_pms_case_json,
)

__all__ = [
    "normalize_intake_text",
    "convert_spoken_date",
    "convert_spoken_numbers",
    "correct_phonetics",
    "search_statutes",
    "match_statutory_sections",
    "LEGAL_SECTIONS",
    "search_glossary",
    "get_categories",
    "extract_fir_fields",
    "transcribe_audio_pcm",
    "get_whisper_model",
    "convert_fir_to_pms_case",
    "export_pms_case_json",
]
