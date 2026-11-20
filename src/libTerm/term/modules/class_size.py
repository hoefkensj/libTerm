#!/usr/bin/env python
import asyncio
from abc import ABCMeta, abstractmethod
from os import get_terminal_size

class TermSize(metaclass=ABCMeta):
	from libTerm.modules.class_coord import EditCoord as Coord
	def __new__(cls, **k):
		if cls is TermSize:
			if k.get('term').tty.output.isatty:
				cls=LiveTermSize
			else:
				cls=FixedTermSize
		return super().__new__(cls)
	def __init__(s, **k):
		s.term = k.get('term')
		s._timestamp=None
		s._livestamp=None
		s._timestamps=[]
		s._size = None


		s.history={}
		s.changing=False
		s.changed=asyncio.Event()

	@property
	@abstractmethod
	def size(s):...


class LiveTermSize(TermSize):
	def __init__(s,**k):
		super().__init__(**k)
		s._fps=k.get('fps', 2)
		s._period= 1000*(s._fps**-1)
		s._oldsize=None
		s._rawsize=None
		s._livesize=None
		s.time=None

	@property
	def xy(s):
		return s.getsize()

	@property
	def size(s):
		s._rawsize=[*list(get_terminal_size())]
		s._size=s.COORD(*s._rawsize)
		return s._size

	def getsize(s):
		s._rawsize=[*list(get_terminal_size())]
		s._size=s.Coord(*s._rawsize)
		return s._size


class FixedTermSize(TermSize):
	def __init__(s,**k):
		super().__init__(**k)
		s._fixedsize=k.get('fixedsize',s.Coord(k.get('cols',80),k.get('rows',24)))
	def fixsize(s,size):
		s._fixedsize=size

	@property
	def size(s):
		s._size=s.COORD(*s._fixedsize)
		return s._size

	@property
	def xy(s):
		return s.getsize()

	def getsize(s):
		s._size=s._fixedsize
		return s._size
