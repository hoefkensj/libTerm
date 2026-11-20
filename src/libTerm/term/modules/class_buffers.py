#!/usr/bin/env python
class TermBuffers:
	from libTerm.components.enums import Buffer,Ansi
	BUFFER=Buffer
	ANSI=Ansi
	def __init__(s,**k):
		s.term=k.get('term')
		s._buffer=None
		s._name=None
		s._buffer=s.BUFFER.NONE

	def bufDefault(s):
		s._buffer=s.BUFFER.DEFAULT
		s.ANSI.DEFBUF()
	def bufAlternate(s):
		s._buffer=s.BUFFER.ALTERNATE
		s.ANSI.ALTBUF()

	@property
	def buffer(s):
		return s._buffer
	@property
	def name(s):
		return '.'.join([s.buffer.__class__.__name__, s._buffer.name])
	@buffer.setter
	def buffer(s,buffer):
		s.set(buffer)

	def set(s,buffer=None):
		if buffer==0:
			s.bufDefault()
		elif buffer==s.BUFFER.SWITCH:
			s.switch()
		elif buffer==s.BUFFER.DEFAULT:
			s.bufDefault()
		elif buffer==s.BUFFER.ALTERNATE:
			s.bufAlternate()
		return s._buffer

	def switch(s):
		if s._buffer==s.BUFFER.DEFAULT:
			s.bufAlternate()
		if s._buffer==s.BUFFER.ALTERNATE:
			s.bufDefault()
