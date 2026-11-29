#!/usr/bin/env python
import sys
import unittest
from libTerm import Term
from libTerm import Coord
from libTerm.components.structs import Border,SymbolSet
import ast
from time import sleep



if __name__ =='__main__':
	from libTerm import Term
	class mockframe():
		def __init__(s):
			s.size=Coord(30,10)
			s.location=Coord(5,5)
	frm=mockframe()
	brd=Border(term=Term(),parent=frm,symbols=SymbolSet(*'╭╮│─╰╯┬┴├┤┌┐└┘'),title='tost')
	era=Border(term=Term(),parent=frm,symbols=SymbolSet(*'..............'))
	brd.subtitle='ikkel'
	brd.status="demo"
	print(Coord(5,5).ansi,str(brd).format(MKUP_SUBTITLE='\x1b[33m',MKUP_TITLE='\x1b[1;4m',MKUP='\x1b[33m'))
	print(Coord(5,5).ansi,str(era).format(MKUP_SUBTITLE='\x1b[33m',MKUP_TITLE='\x1b[1;4m',MKUP='\x1b[33m'))
	sleep(2)
	# frm.size=Coord(15,5)
	# print(Coord(5,5).ansi,str(brd).format(MKUP_SUBTITLE='\x1b[33m',MKUP_TITLE='\x1b[1;4m',MKUP='\x1b[33m'))
