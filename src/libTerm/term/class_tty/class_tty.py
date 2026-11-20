#!/usr/bin/env python
import os
import pty
import subprocess
import sys


class VirtTTY:
	def __init__(s,**k):
		s.term=k.get('term')
		s.fdin=None
		s.fdout=None
		s.in_name=None
		s.out_name=None
		s.proc=None
		s.makepty()
		s.spawnshell()
		s.input=os.fdopen(s.fdin,'rb',0)
		s.output=os.fdopen(s.fdout,'wb',0)

	def makepty(s):
		s.fdin, s.fdout = pty.openpty()
		s.in_name = os.ttyname(s.fdin)
		s.out_name = os.ttyname(s.fdout)

	def spawnshell(s):
		s.proc = subprocess.Popen(
			['/bin/bash'],
			stdin=s.fdin,
			stdout=s.fdout,
			stderr=s.fdout,
			close_fds=True
		)
		# os.close(s.fdout)
	def close(s):
		# Terminate the shell
		os.write(s.fdin, b'exit\n')
		s.proc.wait()
		os.close(s.fdin)
	def cleanup(s):
		# Clean up
			os.close(s.fdin)
			os.close(s.fdout)
	# print("Shell Output:", output.decode().strip())


class RealTTY:
	def __init__(s,**k):
		s.term = k.get('term')
		s.fdin = sys.stdin.fileno()
		s.fdout = sys.stdout.fileno()
		s.in_name = os.ttyname(s.fdin)
		s.out_name = os.ttyname(s.fdout)
		s.input	=	sys.stdin
		s.output = sys.stdout


class TermTty:

	def __init__(s,**k):
		s._term=k.get('term')
		from .class_input import Input
		from .class_output import Output
		# s.virtual=VirtTTY(term=s.term)
		# if s.outistty and s.inistty:
		# 	s.tty = RealTTY(term=s.term)
		# else:
		# 	s.tty = s.virtual
		s.input=Input(term=s._term,tty=s)
		s.output=Output(term=s._term,tty=s)


	@property
	def isatty(s):
		return s.input.isatty and s.output.isatty

	def query(s,query):
		s.output.write(query)
		return s.input.read()
