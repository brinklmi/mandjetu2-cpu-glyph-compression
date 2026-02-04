"""
Mandjetu 2.0 — CPU-Based Glyph Compression Demonstrator

Compresses 10,000+ GPU telemetry metrics into ~20 glyphs with early fracture detection.
Runs entirely on CPU (no GPU dependency) for BlueField-4 DPU deployment.

Modules:
- glyph_compressor: 72 GPUs × 140 metrics → 20 glyph states
- fracture_detector: Identifies fractures 6-18h before failure
- synthetic_telemetry: Generates realistic GPU data with fracture injection
- economics_calculator: Estimates incident savings and ROI
"""

__version__ = "2.0.0"
__author__ = "Scroll-LD OS / CodeWeaver"
__witness__ = "🐞 Khepri"

from .glyph_compressor import compress_telemetry_to_glyphs
from .fracture_detector import detect_fractures
from .synthetic_telemetry import generate_baseline_telemetry, inject_fracture
from .economics_calculator import calculate_incident_cost, generate_roi_report

__all__ = [
    'compress_telemetry_to_glyphs',
    'detect_fractures',
    'generate_baseline_telemetry',
    'inject_fracture',
    'calculate_incident_cost',
    'generate_roi_report',
]
