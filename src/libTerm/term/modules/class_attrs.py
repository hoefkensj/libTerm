#!/usr/bin/env python
import termios

# Indices for termios list.
IFLAG = 0;OFLAG = 1;CFLAG = 2;LFLAG = 3;ISPEED = 4;OSPEED = 5;CC = 6
TCSAFLUSH = termios.TCSAFLUSH;ECHO = termios.ECHO;ICANON = termios.ICANON
VMIN = 6;VTIME = 5


class TermAttrs:
	def __init__(s,**k):
		s._term=k.get('term')
		s.stack=[]
		s.active=[]
		s.init=[]
		s.staged=[]
		s.attrs={}
		if s._term.tty.isatty:
			s.__startup__()
		# for attr in zip(IOFlag.)
		#
		#
		#
		# IFLAG:1280,
		# 		 OFLAG:5,
		# 		 CFLAG:983231,
		# 		LFLAG:35387,
		# 		ISPEED:15,
		# 		 OSPEED:15,
		# 		  CC:'[b'\x03',
		# 		   b'\x1c',
		# 		   b'\x7f',
		# 		   b'\x15',
		# 		   b'\x04',
		# 		   b'\x00',
		# 		   b'\x01',
		# 		   b'\x00',
		# 		   b'\x11',
		# 		   b'\x13',
		# 		   b'\x1a',
		# 		   b'\x00',
		# 		   b'\x12',
		# 		   b'\x0f',
		# 		   b'\x17',
		# 		   b'\x16',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00',
		# 		   b'\x00']]}
	def __startup__(s):
		s.active=s.get()
		s.init=list([*s.active])
		s.stack+= [list(s.active)]

	def get(s):
		return termios.tcgetattr(s._term.tty.input.fileno())

	def set(s,attr,when=TCSAFLUSH):
		termios.tcsetattr(s._term.tty.input.fd,when,attr)

	def setcbreak(s,when=TCSAFLUSH):
		"""Put terminal into cbreak mode."""
		# this code was lifted from the tty module and adapted for being a method
		s.stage()
		# Do not echo characters; disable canonical input.
		s.staged[LFLAG] &= ~(ECHO | ICANON)
		# POSIX.1-2017, 11.1.7 Non-Canonical Mode Input Processing,
		# Case B: MIN>0, TIME=0
		# A pending read shall block until MIN (here 1) bytes are received,
		# or a signal is received.
		s.staged[CC] = list(s.staged[CC])
		s.staged[CC][VMIN] = 1
		s.staged[CC][VTIME] = 0
		s.set(s.staged, when)
		s.update(s.get())

	def setraw(s, when=TCSAFLUSH):
		"""Put terminal into raw mode."""
		from termios import IGNBRK,BRKINT,IGNPAR,PARMRK,INPCK,ISTRIP,INLCR,IGNCR,ICRNL,IXON,IXANY,IXOFF,OPOST,PARENB,CSIZE,CS8,ECHO,ECHOE,ECHOK,ECHONL,ICANON,IEXTEN,ISIG,NOFLSH,TOSTOP
		s.stage()
		# Clear all POSIX.1-2017 input mode flags.
		# See chapter 11 "General Terminal Interface"
		# of POSIX.1-2017 Base Definitions.
		s.staged[IFLAG] &= ~(IGNBRK | BRKINT | IGNPAR | PARMRK | INPCK | ISTRIP | INLCR | IGNCR | ICRNL | IXON | IXANY | IXOFF)
		# Do not post-process output.
		s.staged[OFLAG] &= ~OPOST
		# Disable parity generation and detection; clear character size mask;
		# let character size be 8 bits.
		s.staged[CFLAG] &= ~(PARENB | CSIZE)
		s.staged[CFLAG] |= CS8
		# Clear all POSIX.1-2017 local mode flags.
		s.staged[LFLAG] &= ~(ECHO | ECHOE | ECHOK | ECHONL | ICANON | IEXTEN | ISIG | NOFLSH | TOSTOP)
		# POSIX.1-2017, 11.1.7 Non-Canonical Mode Input Processing,
		# Case B: MIN>0, TIME=0
		# A pending read shall block until MIN (here 1) bytes are received,
		# or a signal is received.
		s.staged[CC] = list(s.staged[CC])
		s.staged[CC][VMIN] = 1
		s.staged[CC][VTIME] = 0
		s._update_(when)

	def _update_(s, when=TCSAFLUSH):
		s.set(s.staged, when)
		s.update(s.get())

	def stage(s):
		s.staged=list(s.active)

	def update(s,new=None):
		if new is None:
			new=s.staged
		s.stack+=[list(s.active)]
		s.active=new
		s.staged=None

	def restore(s):
		if s.stack:
			s.staged=s.stack.pop()
		return s.staged

	@property
	def echo(s):
		s._echo=s.active[LFLAG] & ECHO != 0
		return s._echo

	@echo.setter
	def echo(s, enable=False):
		s.stage()
		s.staged[3] &= ~ECHO
		if enable:
			s.staged[3] |= ECHO
		s._update_()
		s._echo=enable

	@property
	def canonical(s):
		s._canon = s.active[LFLAG] & ICANON != 0
		return s._canon

	@canonical.setter
	def canonical(s, enable=True):
		s.stage()
		s.staged[3] &= ~ICANON
		if enable:
			s.staged[3] |= ICANON
		s._update_()
		s._canon=enable
