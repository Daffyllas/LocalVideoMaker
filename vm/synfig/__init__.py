"""Synfig: our own geometry, animated on somebody else's timeline.

Nothing in this package draws a character. The geometry, the colours, the
line weight and the face all come out of style_sketch/horizontal.py, which
remains the only thing in this app that knows how to draw. What is here
turns that into a Synfig document, runs Synfig on it, and hands the frames
back to the same pipeline that has always encoded them.
"""
from . import sif, adapter, plan          # noqa: F401
