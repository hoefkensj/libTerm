#!/usr/bin/env python
class TermModes:
	from libTerm.components.enums import Mode
	Modes=Mode
	def __init__(s,term):
		s.term=term
		s.current=None

	@property
	def mode(s):
		return s.current
	@mode.setter
	def mode(s,mode):
		s.set(mode)

	def modeNormal(s):
		s.term.cursor.show(True)
		s.term.attr.echo = True
		s.term.attr.canonical = True
		s.term.attr.set(s.term.attr.init)
		s.term.buffer=s.term.Buffers.DEFAULT
		s.current = s.Modes.NORMAL
		s.term._mode = s.current

	def modeCtl(s):
		s.term.cursor.show(False)
		s.term.attr.echo = False
		s.term.attr.canonical = False
		s.current=s.Mode.CONTROL
		s.term._mode = s.current

	def set(s,mode=None):
		if s.term.tty.isatty:
			if mode is None:
				mode = s.current
			elif mode == s.Mode.NONE:
				pass
				# s.modeNormal()
			elif mode==s.Modes.NORMAL:
				s.modeNormal()
			elif mode==s.Modes.CONTROL:
				s.modeCtl()
			return s.current
