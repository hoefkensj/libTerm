#!/usr/bin/env python
from abc import ABCMeta
from collections import namedtuple
from dataclasses import dataclass, field


class BaseCoord(metaclass=ABCMeta):
	__module__ = None
	__qualname__='Coord'

	def __new__(s, *a, **k):
		return EditCoord(*a, **k)
	def __init__(s,*a,**k):
		s._x = ...
		s._y = ...

@dataclass(frozen=True)
class Coord(namedtuple('Coord', ['x', 'y'])):
	__module__ = None
	__qualname__='Coord'
	_x: int = field(default=0)
	_y: int = field(default=0)

	def __str__(s):
		return f'\x1b[{s.y};{s.x}H'

	def __repr__(s):
		return f'{s.__class__.__name__}({s.x}, {s.y})'

	def __len__(s):
		return 2

	def __iter__(s):
		yield s.x
		yield s.y

	def __getitem__(s, index):
		value=None
		if isinstance(index, int):
			value=(((index == 0)*s.x)+((index == 1)*s.y))
		elif isinstance(index, str):
			value = (((index.casefold() == 'x') * s.x) + ((index.casefold() == 'y') * s.y))
		if value is None:
			raise KeyError('index must be int 0 or 1 or str "x" or "y" ')
		return value

	def __add__(s, other):
		if isinstance(other,Coord):
			x=s.x+other.x
			y=s.y+other.y
		elif isinstance(other,complex):
			x=s.x+other.real
			y=s.y+other.imag
		elif isinstance(other, list|tuple|set):
			x=s.x+other[0]
			y=s.y+other[1]

		elif isinstance(other,str):
			return f'{s.__str__()}{other}'
		else:
			raise TypeError(f'cannot add {type(s)} to {type(other)}{{EXTRA}}')

		return Coord(x, y)

	def __eq__(s,other):
		error=lambda :f'cannot compare {type(s)} to {type(other)}'
		if isinstance(other,Coord):
			result=(s.x==other.x)*(s.y==other.y)
		elif isinstance(other,complex):
			result=(s.real==other.real)*(s.imag==other.imag)
		elif isinstance(other,tuple):
			if len(other)!=2:
				raise error().format(EXTRA=f' of length {len(other)}')
			result=(s.x==other[0])*(s.y==other[1])
		elif isinstance(other,list):
			if len(other)!=2:
				raise TypeError(error().format(EXTRA=f' of length {len(other)}'))
			result=(s.x==other[0])*(s.y==other[1])
		elif isinstance(other,set):
			if len(other)!=2:
				raise TypeError(error().format(EXTRA=f' of length {len(other)}'))
			result=(s.x==other[0])*(s.y==other[1])
		else:
			raise TypeError(error().format(EXTRA=''))
		return result

	def __complex__(s):
		return complex(real=s._x,imag=s._y)

	def __matmul__(s,other):
		if isinstance(other,Coord):
			x=s.x*other.x
			y=s.y*other.y
		elif isinstance(other,complex):
			x=s.x*other.real
			y=s.y*other.imag
		elif isinstance(other, (list, tuple, set)):
			x=s.x*other[0]
			y=s.y*other[1]
		else:
			raise TypeError(f'cannot multiply {type(s)} by {type(other)}')
		return Coord(x, y)
	def __mul__(s,other):
		if isinstance(other,Coord):
			x=s.x*other.x
			y=s.y*other.y
		elif isinstance(other,complex):
			x=s.x*other.real
			y=s.y*other.imag
		elif isinstance(other, (list, tuple, set)):
			x=s.x*other[0]
			y=s.y*other[1]
		else:
			raise TypeError(f'cannot multiply {type(s)} by {type(other)}')
		return Coord(x, y)

	def __sub__(s,other):
		if isinstance(other,Coord):
			x=s.x-other.x
			y=s.y-other.y
		elif isinstance(other,complex):
			x=s.x-other.real
			y=s.y-other.imag
		elif isinstance(other, (list, tuple, set)):
			x=s.x-other[0]
			y=s.y-other[1]
		else:
			raise TypeError(f'cannot subtract {type(other)} from {type(s)}')
		return Coord(x, y)

	def __truediv__(s, other):
		x=s.x/other
		y=s.y/other
		x=int(x) if int(x)==x else x
		y=int(y) if int(y)==y else y
		return Coord(x,y)

	def __floordiv__(s, other):
		x=s.x//other
		y=s.y//other
		return Coord(x,y)

	@property
	def real(s):
		return s.x

	@property
	def imag(s):
		return s.y

	def keys(s):
		return ('x', 'y')

	@property
	def xy(s) -> tuple[int, int]:
		return (s.x, s.y)
	@property
	def y(s):
		return s._y
	@property
	def x(s):
		return s._x
	@property
	def X(s):
		return s.x
	@property
	def Y(s):
		return s.y
	@property
	def ansi(s):
		return f'\x1b[{s.y};{s.x}H'

	def getquadrant(s):
		if s.x >= 0 and s.y >= 0:
			return 1
		elif s.x < 0 and s.y > 0:
			return 2
		elif s.x < 0 and s.y < 0:
			return 3
		elif  s.x > 0 and s.y < 0:
			return 4
	def inquadrants(s,*n):
		#21
		#34
		quads={
			1:s.x>=0 and s.y>=0,
			2:s.x<0 and s.y>0,
			3:s.x<0 and s.y<0,
			4:s.x>0 and s.y<0
		}
		return tuple(quads[q] for q in quads if quads[q] is True)

class EditCoord(BaseCoord):
	__module__ = None
	__qualname__='Coord'
	def __new__(s,*a,**k):
		_x=None
		_y=None
		if len(a) > 0 :
			if len(a) == 1:
				if isinstance(a[0], Coord):
					_x = a[0].x
					_y = a[0].y
				elif isinstance(a[0], (tuple, list, set)):
					_x = a[0][0]
					_y = a[0][1]
				elif isinstance(a[0], dict):
					_x = a[0].get('x',a[0].get('X',0))
					_y = a[0].get('y',a[0].get('Y',0))
				elif isinstance(a[0],complex):
					_x = int(a[0].real)
					_y = int(a[0].imag)
				elif isinstance(a[0], int|float):
					#check k first :
					if len(k) == 1:
						if any([k.get(x) for x in ['x','X','c','col']]):
							_y=a[0]
						elif any([k.get(y) for y in ['y','Y','r','row']]):
							_x=a[0]
					else:
						_x = a[0]
						_y = 0
				else:
					raise TypeError('Expected a Coord, tuple, list, set or dict of length 2, got {EXTRA}'.format(EXTRA=type(a[0])))
			elif len(a) == 2:
				if isinstance(a[0], int|float) and isinstance(a[1], int|float):
					_x = int(a[0])
					_y = int(a[1])
				else:
					raise TypeError('Expected two integers or floats, got {EXTRA}'.format(EXTRA=(type(a[0]), type(a[1]))))
			else:
				raise TypeError('Expected a Coord, tuple, list, set or dict of length 2, or two integers, got {EXTRA}'.format(EXTRA=a))

		if len(k) > 0 :
			if len(k) == 1:
				_x=k.get('x',k.get('X',k.get('c',k.get('col',_x))))
				_y=k.get('y',k.get('Y',k.get('r',k.get('row',_y))))
			elif len(k)==2:
				_x=k.get('x',k.get('X',k.get('c',k.get('col',_x))))
				_y=k.get('y',k.get('Y',k.get('r',k.get('row',_y))))
			else:
				raise TypeError('Expected a Coord, tuple, list, set or dict of length 2, got {EXTRA}'.format(EXTRA=a))
		if _x is None:
			return lambda y : Coord(_x , y)
		elif _y is None:
			return lambda x : Coord(x , _y)
		return Coord(_x, _y)

# EditCoord.__new__() returns real Coord namedtuple instances, so make
# isinstance(x, EditCoord) / isinstance(x, libTerm.Coord) accept them too.
EditCoord.register(Coord)
