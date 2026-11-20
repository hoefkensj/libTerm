#!/usr/bin/env python
import dataclasses
import termios
from collections import namedtuple
from copy import deepcopy
from dataclasses import dataclass, field
from enum import IntEnum

from libTerm.components.enums import Ansi, Move
from libTerm.modules.class_context import Context
from libTerm.modules.class_coord import Coord




class IOFlag(IntEnum):
	IFLAG  = 0
	OFLAG  = 1
	CFLAG  = 2
	LFLAG  = 3
	ISPEED = 4
	OSPEED = 5
	CC     = 6


@dataclass()
class SymbolSet(namedtuple('Symbolset', ['LTC','RTC','VL','HL','LBC','RBC','TT','BT','LT','RT','LBT','RBT','LBB','RBB'])):
	__module__ = None
	__qualname__='SymbolSet'
	LTC: str = field(default=' ')
	RTC: str = field(default=' ')
	VL: str = field(default=' ')
	HL: str = field(default=' ')
	LBC: str = field(default=' ')
	RBC: str = field(default=' ')
	TT: str = field(default=' ')
	BT: str = field(default=' ')
	LT: str = field(default=' ')
	RT: str = field(default=' ')
	LBT: str = field(default=' ')
	RBT: str = field(default=' ')
	LBB: str = field(default=' ')
	RBB: str = field(default=' ')

	def __new__(cls, LTC=None, RTC=None, VL=None, HL=None, LBC=None, RBC=None, TT=None ,BT=None,LT=None,RT=None,LBT=None,RBT=None,LBB=None,RBB=None):
		# Pull default values from dataclass field definitions when arguments are omitted (None)
		df = getattr(cls, '__dataclass_fields__', None)
		def _d(name):
				f = df.get(name) if df else None
				return f.default if (f is not None and getattr(f, 'default', None) is not dataclasses.MISSING) else None

		LTC = LTC if LTC is not None else _d('LTC')
		RTC = RTC if RTC is not None else _d('RTC')
		VL = VL if VL is not None else _d('VL')
		HL = HL if HL is not None else _d('HL')
		LBC = LBC if LBC is not None else _d('LBC')
		RBC = RBC if RBC is not None else _d('RBC')
		TT = TT if TT is not None else _d('TT')
		BT = BT if BT is not None else _d('BT')
		LT = LT if LT is not None else _d('LT')
		RT = RT if RT is not None else _d('RT')
		LBT = LBT if LBT is not None else _d('LBT')
		RBT = RBT if RBT is not None else _d('RBT')
		LBB = LBB if LBB is not None else _d('LBB')
		RBB = RBB if RBB is not None else _d('RBB')
		return super(SymbolSet, cls).__new__(cls, LTC, RTC, VL, HL, LBC, RBC, TT, BT, LT, RT,LBT,RBT,LBB,RBB)
	def __getattr__(s, item):
		return {**s._asdict()}.get(item)
	def keys(s):
		return {**s._asdict()}.keys()
	def __dict__(s):
		dct={}
		for attr in dir(s):
			if not attr.startswith('_'):
				dct[attr] = getattr(s, attr)
		return dct


class FixedSet(dict):
	def __init__(s,*a,**k):
		s._list=[]
		s._defaults = k.pop('defaults',{})
		s._missing=k.get('fallback')
		for i,key in enumerate(a):
			s.add(key)
			if i+1 <= len(s._defaults):
				s.__setitem__(key,s._defaults[i])
			elif len(s._defaults)==1:
				s.__setitem__(key,deepcopy(s._defaults[0]))
		if k:
			for key in k:
				s.add(key)
				s.__setitem__(key,k.get(key))

	def add(s,key):
		s._list+=[key]
		super().__setitem__(key,None)
	def __setitem__(s, key, value):
		if not key in s._list:
			return ''
		else:
			super().__setitem__(key,value)
	def __getitem__(s, key):
		if not key in s._list:
			return ''
		else:
			return super().__getitem__(key)
	def __getattr__(s, key):
		if key.startswith('_'):
			val=super().__getattr__(key)
		else:
			val=s.__getitem__(key)
		return val

	def __dir__(s):
		return sorted(set(super().__dir__()) | {
			key for key in s._list if isinstance(key, str) and key.isidentifier()
		})

	def __setattr__(s, key, value):
		if key.startswith('_'):
			super().__setattr__(key,value)
		elif key in s._list:
			super().__setitem__(key,value)
		else:
			raise AttributeError


class Border:
	Ansi=Ansi
	def __init__(s,**k):
		s._ctx=k.get('ctx',Context(k.get('term')))
		s._parent=k.get('parent')
		s._sym=k.get('symbols',k.get('syms',SymbolSet()))
		s._size=None
		s._location=None
		s._width=None
		s._title=None
		s._subtitle=None
		s._status=None
		s._line=0

	@property
	def MIDS(s): return s.mid*(s.size.y-2)
	@property
	def HLS(s): return '{HL}'*(s.size.x-2)

	@property
	def sym(s): return s._sym
	@sym.setter
	def sym(s,syms): s._sym=syms

	@property
	def top(s): return s.location.ansi+'{MKUP}'+s.header+s.Ansi.RESET

	@property
	def dat(s): return '{MKUP}'+s.sym.VL+Ansi.RESET+Move.RIGHT(s._width-2)+'{MKUP}'+s.sym.VL+Ansi.RESET
	@property
	def dats(s): return [*[s.dat]*(s.size.y-2)]

	@property
	def mid(s): return	[s.location.ansi+Move.DOWN(l+1)+line for l,line in enumerate(s.dats)]

	@property
	def bot(s): return s.location.ansi+Move.DOWN(s.size.y-1)+'{MKUP}'+s.footer+Ansi.RESET
	@property
	def title(s):return s._title
	@title.setter
	def title(s,text):	s._title=text

	@property
	def subtitle(s):return  s._subtitle
	@subtitle.setter
	def subtitle(s,text):	s._subtitle=text

	@property
	def status(s): return s._status
	@status.setter
	def status(s,text): s._status=text

	@property
	def header(s):
		string=s.sym.LTC+s.sym.HL
		if s._title is not None:
			string+= s.sym.RBT + s.title
			if s._subtitle is not None:
				string+= s.sym.HL + s._subtitle
			string+= s.sym.LBT
		string=string[:s.size.x].ljust(s.size.x-1,s.sym.HL)+s.sym.RTC
		s._width=len(string)
		return string
	@property
	def footer(s):
		string=s.sym.HL+s.sym.RBC
		if s.status is not None:
			string= s.sym.RBB+s.status + s.sym.LBB +string
		string=s.sym.LBC+string.rjust(s.size.x-1,s.sym.HL)
		s._width=len(string)
		return string


	@property
	def size(s):
		s._size=s._parent.size
		if s._size.y < 3:
			s._size =  Coord(s._size.x,3)
		if s._size.x < 3 :
			s._size =  Coord(s._size.x,3)
		return s._size
	@size.setter
	def size(s,value):
		s._size=value

	def __str__(s):
		return ''.join([s.top,*s.mid,s.bot])

if __name__ =='__main__':
	from libTerm import Term
	brd=Border(term=Term(),symbols=SymbolSet(*'╭╮│─╰╯┬┴├┤┌┐└┘'))
	brd.title='test'
	brd.subtitle='ikkel'
	brd.size=Coord(50,10)
	brd.location=Coord(5,5)
	brd.status="demo"
	print(str(brd).format(MKUP='\x1b[33m'))