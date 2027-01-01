"""Crypto kiosk warning intervention simulation (synthetic, stdlib only).

The simulation compares four warning arms (``ARMS``) across four synthetic
personas (``PERSONAS``) under stated assumptions. It is not evidence about
human behaviour; see ``docs/protocol.md`` for the study design and the
ethics/IRB gate that would be required to measure behaviour.
"""

__version__ = "0.1.0"

ARMS = ("A", "B", "C", "D")
PERSONAS = (
    "coached_scam_victim",
    "uncoached_scam_victim",
    "legitimate_buyer",
    "legitimate_urgent",
)

__all__ = ["ARMS", "PERSONAS", "__version__"]
