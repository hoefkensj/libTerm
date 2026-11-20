#!/usr/bin/env python
from libTerm import Ansi


class TermColors:



	def __init__(s, **k):
		s._term = k.get('term')
		s._specs = {'_fg': Ansi.COLFG, '_bg': Ansi.COLBG,'swap':7,'unswap':27}
		s._ansi_a = '\x1b[{spec}m'
		s._swapped=False
		s._fg = None
		s._bg = None
		s._colors=None



	def _postinit(s):
		if s._term.tty.isatty:
			s._update_()


	def _update_(s):
		s._colors={'fg': s.fg, 'bg': s.bg}

	def swap(s):
		swap=(7*(not s._swap))+(27*(s._swap))
		s._swap= not s._swap
		return '\x1b[{SWAP}m'.format(SWAP=swap)

	def invert(s):
		return '\x1b[{SWAP}m'.format(SWAP=7)

	def revert(s):
		return '\x1b[{SWAP}m'.format(SWAP=27)

	@property
	def fg(s):
		s._fg = s._term.tty.input.query(s._specs['_fg'])
		return s._fg
	@property
	def bg(s):
		s._bg = s._term.tty.input.query(s._specs['_bg'])
		return s._bg
	@fg.setter
	def fg(s,buffer):
		s.setfg(buffer)

	@bg.setter
	def bg(s, color):
		s.setbg(color)


	def setfg(s,color):
		s._fg=color
		print(color.ansifg,end='',flush=True)

	def setbg(s,color):
		s._bg=color
		print(color.ansibg,end='',flush=True)
	@property
	def colorset(s):
		from libTerm import Colors
		Colors.Set(fg=s.fg,bg=s.bg)