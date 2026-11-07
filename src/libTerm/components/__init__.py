#!/usr/bin/env python
from libTerm.components.base import Store,Selector,Context
from libTerm.modules.class_coord import Coord
from libTerm.components.rgbcolor import Colors
from libTerm.components.cursor import Cursor
from libTerm.components.enums import StoreStop,Buffer,Mode,Move,Ansi
from libTerm.components.input import Input
from libTerm.components.output import Output
from libTerm.components.structs import TermColors,TermAttrs,TermBuffers,TermModes,TermSize
Color=Colors.Color
ColorSet=Colors.Set
ColorPalette=Colors.Palette