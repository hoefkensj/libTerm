#!/usr/bin/env python
from time import sleep

from libTerm import  Term,Buffers


def main(term):
	print(term.buffer)
	sleep(2)
	term.buffer=Buffers.ALTERNATE
	print(term.buffer)
	sleep(2)
	term.buffer=Buffers.DEFAULT
	print(term.buffer)
	sleep(2)


if __name__	== '__main__':
	t=Term()
	main(t)