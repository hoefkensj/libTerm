#!/usr/bin/env python


if __name__ == '__main__':
	import atexit
	# print('done')

	from libTerm import Term
	def ExitProcedure(t):
		# t.ANSI.cls()
		t.mode = t.MODE.DEFAULT
		t.buffer = t.BUFFER.DEFAULT
	# print('done')

	t=Term()
	# print('done')

	t.mode=t.MODE.CONTROL
	# t.buffer = t.BUFFER.ALTERNATE
	# print('done')
	# t.ANSI.cls()
	# print('done')

	atexit.register(ExitProcedure,t)
	# print('done')

	main(t)

