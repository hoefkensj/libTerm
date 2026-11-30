#!/usr/bin/env python
import asyncio
from abc import ABCMeta, abstractmethod
from asyncio import Event

from libTerm.components.enums import Ansi as ansi
from libTerm.components.enums import DrawState
from libTerm.components.rgbcolor import ColorSet
from libTerm.components.structs import Border, FixedSet, SymbolSet
from libTerm import Coord
from libTerm.glob import IfInitialized
from libTerm.term import Term
from enum import IntFlag,auto
class Initialized(IntFlag):
	init      = 0
	framebase = 1
	borders   = auto()

class FrameBase(metaclass=ABCMeta):
	Init=Initialized
	Ansi=ansi
	_term= Term()



	_symset = FixedSet('current','box', 'test', 'default','bold','double', 'erase', 'user')
	_prop = FixedSet('title', 'subtitle','border')
	_flags = FixedSet('initialized','framestate','drawstate','event')
	_mkup = FixedSet('active', 'default', 'focus','titles', defaults=[FixedSet('bg', 'fg', 'reset', 'unset')])
	_border = FixedSet('frame', 'erase','backup')
	_tpl = FixedSet('mkup',)
	_str = FixedSet('border')


	def __init__(s,ctx=None,*a, **k):
		s.name = k.get('name', k.get('frm'))
		s._ctx= ctx
		s._location = Coord(0,0)
		s._size = Coord(0,0)
		s._loop = ...
		s._flags.event =  FixedSet(
			'sizeCHanged','locationChanged',	'framestateChanged',
				'drawstateChanged',defaults=[Event()])
		s._queue_draw=[]
		s._queue_event=asyncio.Event()
		s._flags.initialized=Initialized(0)
		s._flags.framestate = FixedSet('focus', 'hidden')
		s._flags.drawstate = DrawState(0)
		s._symset.default=SymbolSet(*'╭╮│─╰╯┬┴├┤┌┐└┘')
		s._symset.bold=SymbolSet(*'┏┓┃━┗┛┳┻┣┫┏┓┗┛')
		s._symset.double=SymbolSet(*'╔╗║═╚╝╦╩╠╣╔╗╚╝')
		s._symset.erase=SymbolSet(*'              ')
		s._str.border=FixedSet('backup','current','erase')
		s._str.border.backup=['']
		s._str.border.current=''
		s._drawcount=0
		s._flags.initialized+=s.Init.framebase

	@property
	def ctx(s):
		if s._ctx is None:
			from libTerm.modules.class_context import Context
			s._ctx=Context()
		return s._ctx
	@ctx.setter
	def ctx(s,ctx): s._ctx=ctx

	@property
	def loop(s): return s.ctx.loop
	@loop.setter
	def loop(s,aloop):
		s.ctx.loop=aloop
	@property
	@abstractmethod
	def location(s):...

	@location.setter
	@abstractmethod
	def location(s,value):...

	@property
	@abstractmethod
	def size(s): ...
	@size.setter
	@abstractmethod
	def size(s,value): ...

# s=FixedSet('test', 'ikkel', 'zzz')
# s.test='sss'
# s['zzz']='best'
# # s.bbb='llk'
# print(repr(s))
# print(s._list)

# tpl= FixedSet('line', 'border', 'buffer', 'borders', 'erase', 'test')
# tpl.line='{{XY}}{BG}{FG}{{LINE}}'
# tpl.border= FixedSet('top', 'mid', 'bot')
# tpl.border.top='{{{XY}}}{{BG}}{{FG}}{LTC}{HLS}{RTC}{{RESET}}'
# tpl.border.mid= ['{{XYL}}{MKUP}{VL}{{RESET}}', '{{XYR}}{MKUP}{VL}{{RESET}}', ]
# tpl.border.bot= lambda width :'{{{XY}}}{{MKUP}}{{LBC}}{HLS}{{RBC}}{{{RESET}}}'.format(HLS='{HL}'*(width - 2))
# tpl.borders[1] =
# symset.box = ' ─━│┃┄┅┆┇┈┉┊┋┌┍┎┏┐┑┒┓└┕┖┗┘┙┚┛├┝┞┟┠┡┢┣┤┥┦┧┨┩┪┫┬┭┮┯┰┱┲┳┴┵┶┷┸┹┺┻┼┽┾┿╀╁╂╃╄╅╆╇╈╉╊╋╌╍╎╏═║╒╓╔╕╖╗╘╙╚╛╜╝╞╟╠╡╢╣╤╥╦╧╨╩╪╫╬╭╮╯╰╱╲╳╴╵╶╷╸╹╺╻╼╽╾╿▀▁▂▃▄▅▆▇█▉▊▋▌▍▎▏▐░▒▓▔▕ ▖▗▘▙▚▛▜▝▞▟■□▢▣▤▥▦▧▨▩▪▫▬▭▮▯▰▱'
# symset.default = SymbolSet(*'╭╮│─╰╯┬┴├┤┌┐└┘')
# symset.eraseframe = SymbolSet()
# symset.test = SymbolSet(*'++|-++++++++++')


class Frame(FrameBase):
	"""
	a line display that is framed of in size , and can be used to
	print lines to. it fills the linebuffer untill full and then
	starts autoscrolling new prints. it allows for scrolling back up
	and down, by default lines are not wrapped but cropped , the cropped
	charakters can be accessed in scroll mode by moving the viewport right

	"""


	def __init__(s,ctx=None,**k):
		super().__init__(ctx=ctx,**k)
		s._tpl.mkup='{MOD}{{MKUP}}'
		s._mkup.default = ColorSet(fg=ColorSet.Color(192, 192, 192))
		s._mkup.active = ColorSet(fg=ColorSet.Color(0, 255,0))
		s._mkup.focus = ColorSet(fg=ColorSet.Color(0,255,  255))
		s._mkup.titles = s._tpl.mkup.format(MOD=s.Ansi.BOLD)
		# s._tpl= FixedSet('frameborder','mkup')

		s._setsize=k.get('size')
		s._flags.framestate.hidden=False
		s._flags.framestate.focus=False
		s.lines={}
		s.displays={}
		s.display=None


		s._location=k.get('location',Coord(1,1))
		s._size=k.get('size',Coord(1,1))
		s._border.frame=Border(ctx=ctx,parent=s,symbols=s._symset.default,**k)
		s._border.erase=Border(ctx=ctx,parent=s,symbols=s._symset.erase,**k)
		s._flags.initialized+=s.Init.borders
		s.size=k.get('size')


	@property
	def location(s): return s._location

	@location.setter
	def location(s,value):
		if isinstance(value,Coord):
			loc=s.location
			term=s.ctx.term.size.xy
			boundcheck=term-(loc+s._size)
			if any(quads:=boundcheck.inquadrants(2,3,4)):
				quad=boundcheck.getquadrant()
				value=(
						((quad==2)*Coord(x=(term.x-loc.x-1),y=value.y))+
						((quad==3)*Coord(x=(term.x-loc.x-1),y=(term.y-loc.y-1)))+
						((quad==4)*Coord(x=value.x,y=(term.y-loc.y-1)))
				)
		if (coord:=Coord(value)) != s._location:
			s._location=coord
			s._fulldraw()
	@property
	def size(s):
		if s._size is None:
			s._size=s._term.size.xy
		return s._size

	@size.setter
	def size(s,value):
		if isinstance(value,Coord):
			loc=s.location
			term=s.ctx.term.size.xy
			boundcheck=term-(loc+s._size)
			if any(quads:=boundcheck.inquadrants(2,3,4)):
				quad=boundcheck.getquadrant()
				value=(
						((quad==2)*Coord(x=(term.x-loc.x-1),y=value.y))+
						((quad==3)*Coord(x=(term.x-loc.x-1),y=(term.y-loc.y-1)))+
						((quad==4)*Coord(x=value.x,y=(term.y-loc.y-1)))
				)
		if (coord:=Coord(value)) != s._size:
			s._size=coord
			# print('\x1b[31;50Hframesize/value:', repr(s._size),repr(value))
			s._fulldraw()

	def _fulldraw(s):
		s.drawqueue=s.border()

		for d in s.displays:
			s.displays[d].draw()

	@property
	def drawqueue(s):
		while s._queue_draw:
			yield s._queue_draw.pop(0)
	@drawqueue.setter
	def drawqueue(s,item):
		s._queue_draw+=[item]
		s._queue_event.set()



	@property
	def focus(s):	return s._flags.framestate.focus
	@focus.setter
	def focus(s,val):
		s._fulldraw()
		s._flags.framestate.focus=val

	@property
	def mkup(s):
		s._mkup.active=s._mkup.default
		if s._flags.framestate.focus:
			s._mkup.active=s._mkup.focus
		if s._flags.framestate.active:
			s._mkup.active=s._mkup.active
		mkup={'MKUP':s._mkup.active.ansi,
			  'MKUP_TITLE':s._mkup.titles,
				  'MKUP_SUBTITLE':s._mkup.titles,
		'MKUP_STATUS':s._mkup.titles,
			  }
		return {k:mkup.get(k).format(**mkup) for k in mkup}
	@property
	def show(s):
		return not s._flags.hidden
	@show.setter
	def show(s,val=True):
		s._flags.framestate.hidden=not val
		s._fulldraw()
	async def asyncdraw(s):
		while True:
			while s.drawqueue:
				await s._queue_event.wait()
				s._queue_event.clear()
				s.draw()


	def draw(s):
		printstring=''
		s._drawcount+=1
		for i,item in enumerate(s.drawqueue):
			print(f'\x1b[1;1H{i}\x1b[1;200Hfames:;{s._drawcount}')
			string=item.format(XY=s.location.ansi, **s.mkup)
			printstring+='{XY}{STR}'.format(XY=s.location.ansi,STR=string,**s.mkup)
		print(printstring.format(**s.mkup), end='', flush=True)


	def addDisplay(s,name,disp,select=True):
		did=len(s.displays)+1
		s.displays[did]=disp(ctx=s._ctx, parent=s, name=name)
		s.selectDisplay(did)
		return s.displays[did]
	def addMenu(s,menu,**opts):
		did=len(s.displays) + 1
		s.displays[did]=menu(s, **opts)
		s.selectDisplay(did)

	def selectDisplay(s,n=1):
		s.display=s.displays.get(n)

	def print(s,line):
		s.display.print(line)

	def printto(s,display,line):
		s.displays[display].print(line)

	def move(s,location):
		s.location=s.location+location
	def h_resize(s,val):
		s.size=Coord(s.size.x+val,s.size.y)
	def v_resize(s,val):
		s.size = Coord(s._size.x, s._size.y + val)

	def border(s):
		# ret=s._str.border.backup or ''
		backup=s._str.border.backup.pop(0)
		s._str.border.backup=[]
		s._str.border.backup+=[str(s.location.ansi)+str(s._border.erase)]
		s._str.border.current=str(s.location.ansi)+str(s._border.frame).format(**s.mkup)

		return backup+s._str.border.current

class FrameSet:

	def newFrame(s,term=None,name=None,location=Coord(1,1),size=Coord(80,5),display=None,linenrs=True,border=True):
		framename='frm_'+name.lstrip('frm_')
		s.__setattr__(framename,Frame())

