#!/usr/bin/env python
from libTerm import Colors,Ansi
def main(term):
	print(Ansi.cls)
	print("Terminal colors:\n---------------------\n")
	print("Get terminal colors for the cursor char cell: ")
	print("Using Term().color:\n---------------------\n ")
	input()

	# print(f"ForeGround(fg)color: (@cursor location) :\x1b[50G {repr(term.colors._fg)}  # in 8bit RGB values ")
	# input()
	# print(f"\x1b[50G {term.colors.colors.fg.RGB4=}  # in 4 bit RGB values ")
	# print(f"BackGround(bg) color (@cursor location) :\x1b[50G {term.colors.bg.RGB16=} # in 16Bit RGB values")
	#
	# print(f"the properties (variables) are Color Objects.\n"
	# 	  f"They dont color things or do markup !\n"
	# 	  f"They just represent a color")
	# print(f"(in most common formats)" )
	# print('USE:\n----------')
	print('from libTerm import Colors\n')
	print(f'red=Colors.Color(255,0,0) :  {Colors.Color(255,0,0)=}')


	print(f'green=Colors.Color("#00FF00") :  {Colors.Color(0x00,0xFF,0x00)=}')
	#
	# print(f"{term.colors.bg=}")
	# print(f"{term.colors.bg=}")
	# print(f"{term.colors.fg=}")
	input()




if __name__ == '__main__':
	import atexit
	from libTerm import Term
	def ExitProcedure(t):
		Ansi.cls()
		t.mode = t.Modes.DEFAULT
		t.buffer = t.Buffers.DEFAULT
	t=Term()
	t.mode=t.Modes.CONTROL
	t.buffer = t.Buffers.ALTERNATE
	t.Ansi.cls()
	atexit.register(ExitProcedure,t)
	main(t)

