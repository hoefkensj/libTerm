#!/usr/bin/env python

from libTerm import Coord

a=Coord(1,1)
print(type(a))
if isinstance(a,Coord):
	print('True')
else:
	print('False')
b=6
print(type(b))
if isinstance(b,int):
	print('True')
else:
	print('False')
