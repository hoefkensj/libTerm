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
	def formatdict(s):
		fd={}
		for key in s.keys():
			if isinstance(getattr(s,key),FixedSet):
				kv=getattr(s,key).formatdict()
			else:
				kv={key.upper():getattr(s,key)}
			fd={**fd,**kv}
		return fd

class TemplateString(dict):
	def __init__(s,templatestring,**k):
		s._keys=[]
		s._string=templatestring
		s._kwargs=k
		for key in s._keysfromstring():
			setattr(s,key,k.get(key))
	def __setitem__(s, key, value):
		if key in s._keys:
			super().__setitem__(key,value)
	def __getitem__(s, key):
		val=key.upper()
		if key in s._keys:
			val=super().__getitem__(key)
			if val is None:
				val='{'+key.upper()+'}'
		return val
	def __getattr__(s, key):
		if key.startswith('_'):
			val=super().__getattribute__(key)
		else:
			val=s.__getitem__(key)
		return val

	def __dir__(s):
		return sorted(set(super().__dir__()) | {
			key for key in s._keys if isinstance(key, str) and key.isidentifier()
		})

	def __setattr__(s, key, value):
		if key.startswith('_'):
			super().__setattr__(key,value)
		elif key in s._keys:
			super().__setitem__(key,value)
		else:
			raise AttributeError
	def _keysfromstring(s):
		key=''
		keys=[]
		inkey=False
		for i,char in enumerate(s._string):
			if char=='{' :
				inkey=not inkey
			elif char == '}' and inkey:
				fullkey=key
				keys+=[fullkey.casefold()]
				key=''
				inkey=False
			else:
				if inkey:
					key+=char
		s._keys=keys
		return keys
	def __str__(s):
		return s._string.format(**s.__dict__())
	def __dict__(s):
		dct={}
		for key in s._keys:
				dct[key.upper()] = s.__getitem__(key)
		return dct
	def __call__(s):
		string=str(s._string)
		return TemplateString(string,**s._kwargs)
	def format(s,**k):
		return str(s).format(**k)
class Border:
	Ansi=Ansi
	def __init__(s,ctx=None,parent=None,**k):
		s._ctx=ctx
		s._parent=parent
		s._sym=k.get('symbols',k.get('syms',SymbolSet()))
		s._size=None

		s._title=None
		s._subtitle=None
		s._status=None
		s._len_title=0
		s._len_subtitle=0
		s._len_status=0
		s._line=0
		s.title=k.get('title','')
		s.subtitle=k.get('subtitle','')
		s.status=k.get('status','')

	@property
	def MIDS(s): return s.mid*(s.size.y-2)
	@property
	def HLS(s): return '{HL}'*(s.size.x-2)

	@property
	def sym(s): return s._sym
	@sym.setter
	def sym(s,syms): s._sym=syms

	@property
	def top(s): return '{MKUP}'+s.header+s.Ansi.RESET

	@property
	def dat(s): return '{MKUP}'+s.sym.VL+Ansi.RESET+Move.RIGHT(s.size.x-2)+'{MKUP}'+s.sym.VL+Ansi.RESET
	@property
	def dats(s): return [*[s.dat]*(s.size.y-2)]

	@property
	def mid(s): return	[Move.DOWN(1)+Move.LEFT(s.size.x)+line for l,line in enumerate(s.dats)]


	@property
	def bot(s): return Move.DOWN(1)+Move.LEFT(s.size.x)+'{MKUP}'+s.footer+Ansi.RESET
	@property
	def title(s):
		ret='{MKUP_TITLE}'+s._title+Ansi.RESET
		if s._len_title==0:
			ret = ''
		return ret
	@title.setter
	def title(s,text):
		s._len_title=len(text)
		s._title=text

	@property
	def subtitle(s):
		ret ='{MKUP_SUBTITLE}'+s._subtitle+Ansi.RESET
		if s._len_subtitle==0:
			ret=''
		return  ret
	@subtitle.setter
	def subtitle(s,text):
		s._len_subtitle=len(text)
		s._subtitle=text

	@property
	def status(s):
		ret ='{MKUP_STATUS}'+s._status+Ansi.RESET
		if s._len_status==0:
			ret=''
		return  ret
	@status.setter
	def status(s,text):
		s._len_status = len(text)
		s._status=text

	@property
	def header(s):
		lenhead=0
		tmpstring=s.sym.LTC+(s.sym.HL*(s.size.x))+s.sym.RTC
		# string=s.sym.LTC+s.sym.HL
		titles=''
		if s._len_title!=0:
			titles+= s.sym.RBT +s.title
			if s._len_subtitle != 0:
				titles+='{MKUP}:' + s.subtitle
				lenhead = s._len_title + s._len_subtitle + 3
			titles+='{MKUP}'+ s.sym.LBT


		string=tmpstring[:2]+titles+'{MKUP}'+tmpstring[lenhead+4:]

		return string
	@property
	def footer(s):
		lenfoot=0
		tmpstring=s.sym.LBC+(s.sym.HL*(s.size.x))+s.sym.RBC
		foot=''
		if s._len_status!=0:
			foot+= s.sym.RT +s.status
			lenfoot = s._len_status + 4
			foot+='{MKUP}'+ s.sym.LT


		string=tmpstring[:2]+foot+'{MKUP}'+tmpstring[lenfoot+4:]
		return string


	@property
	def size(s):
		ret=s._parent.size
		if s._size is not None:
			ret=s._size
		return ret
	@size.setter
	def size(s,value):
		s._size=value

	def __str__(s):
		return ''.join([s.top,*s.mid,s.bot])

class ViewRange():
	def __init__(s,start,size):
		s._start=start
		s._size=size
		s._stop=start+size-1
		s._end=s._stop
	@property
	def size(s):
		s._size=s._stop-s._start
		return s._size
	@size.setter
	def size(s,newsize):
		s._size=newsize
	def shift(s,value=1):
		if (s._start+value) >= 0:
			s._start+=value
			s._stop+=value
	def grow(s,value=1):
		if s._stop+value <= s._end:
			s._stop+=value
	@property
	def start(s):
		return s._start
	@start.setter
	def start(s,val):
		if val >= 0:
			s._start=val
			s._stop=val+s.size-1

	@property
	def stop(s):
		stop=s._stop
		if s._stop>s._end:
			stop=s._end
		return stop
	@stop.setter
	def stop(s,val):
		start=val-s.size
		if start >= 1:
			s._stop=val
			s._start=val-s.size
		else:
			s._stop=val
			s._start=1

	@property
	def end(s):
		return s._end
	@end.setter
	def end(s,val):
		s._end=val

	def __call__(s):
		return list(range(s.start,s.stop))

	def __str__(s):
		return f'ViewRange({s.start},{s.stop})'
