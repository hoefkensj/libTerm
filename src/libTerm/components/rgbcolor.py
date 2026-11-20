#!/usr/bin/env python
"""Colour primitives.

The implementation lives in :mod:`libTerm.modules.class_colors`; this module
keeps the historical ``libTerm.components.rgbcolor`` import path available and
gives the rest of the package one canonical place to import colours from.
"""
from libTerm.modules.class_colors import (
	ColorPalette,
	ColorSet,
	Colors,
	RGBColor,
)

Color = RGBColor

__all__ = [
	'RGBColor',
	'Color',
	'ColorSet',
	'ColorPalette',
	'Colors',
]
