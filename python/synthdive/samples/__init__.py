"""Unified sample library integration: Splice local sync, Freesound API, and sampler slicing ops."""

from .catalog import SampleCatalog, SampleEntry, ensure_wav
from .freesound import FreesoundAdapter
from .sampler_ops import build_chopped_track, build_granular_instrument, detect_transients
from .splice import SpliceLocalIndexer, parse_sample_filename

__all__ = [
    "SampleCatalog",
    "SampleEntry",
    "ensure_wav",
    "SpliceLocalIndexer",
    "parse_sample_filename",
    "FreesoundAdapter",
    "detect_transients",
    "build_chopped_track",
    "build_granular_instrument",
]
