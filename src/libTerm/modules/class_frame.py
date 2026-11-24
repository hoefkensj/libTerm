#!/usr/bin/env python
import asyncio
from abc import ABCMeta, abstractmethod
from asyncio import Event

from libTerm.components.enums import Ansi as ansi
from libTerm.components.enums import DrawState
from libTerm.components.rgbcolor import ColorSet
from libTerm.components.structs import Border, FixedSet, SymbolSet
from libTerm import Coord
from libTerm.term import Term


class FrameBase(metaclass=ABCMeta):

	_term= Term()


	State=DrawState
	_symset = FixedSet('current','box', 'test', 'default','bold','double', 'erase', 'user')
	_prop = FixedSet('title', 'subtitle','border')
	_flags = FixedSet('framestate','drawstate','event')
	_mkup = FixedSet('active', 'default', 'focus', defaults=[FixedSet('bg', 'fg', 'reset', 'unset')])
	_border = FixedSet('current','frame', 'erase')
	_tpl = FixedSet('mkup',)

	_queue = FixedSet('draw')

	def __init__(s,ctx=None,*a, **k):
		s.name = k.get('name', k.get('frm'))
		s._ctx= ctx
		s._location = ...
		s._size = ...

		s._flags.event =  FixedSet(
			'sizeCHanged','locationChanged',	'framestateChanged',
				'drawstateChanged',defaults=[Event()])
		s._flags.framestate = FixedSet('focus', 'hidden')
		s._flags.drawstate = DrawState(0)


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
	@property
	@abstractmethod
	def border(s): ...
	@border.setter
	@abstractmethod
	def border(s,value): ...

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
		s._symset.default=SymbolSet(*'╭╮│─╰╯┬┴├┤┌┐└┘')
		s._symset.bold=SymbolSet(*'┏┓┃━┗┛┳┻┣┫┏┓┗┛')
		s._symset.double=SymbolSet(*'╔╗║═╚╝╦╩╠╣╔╗╚╝')
		s._symset.erase=SymbolSet()
		s._queue.draw=[]

		s._tpl= FixedSet('frameborder','mkup')
		# s._mkup.DEFAULT=FixedSet('BH', 'FG', 'RESET', 'UNSET')
		# s._mkup.FOCUS=FixedSet('BH', 'FG', 'RESET', 'UNSET')

		s._border.frame=Border(ctx=ctx,parent=s,symbols=s._symset.default)
		s._border.erase=Border(ctx=ctx,parent=s,symbols=s._symset.erase)
		s._border.current=None
		s._flags.framestate.hidden=False
		s._flags.framestate.focus=False
		s.lines={}
		s.displays={}
		s.display=None
		s.location=k.get('location',Coord(1,1))
		s._setsize=k.get('size')
		s.size=k.get('size')

		s._tpl.mkup='{MOD}{FG}{BG}'

		s._mkup.default = ColorSet(fg=ColorSet.Color(0, 0, 255))
		s._mkup.active = ColorSet(fg=ColorSet.Color(0, 255,0))
		s._mkup.focus = ColorSet(fg=ColorSet.Color(0, 0, 255))

	@property
	def location(s): return s._location

	@location.setter
	def location(s,value):
		if (coord:=Coord(value)) != s._location:
			s._location=coord
			s._border.frame.location=s._location
		for disp in s.displays:
			s.displays[disp].location=s._location
	@property
	def size(s):
		if s._size is None:
			s._size=s._term.size.xy
		if s._size.y < 3:
			s._size =  Coord(s._size.x,3)
		if s._size.x < 3:
			s._size = Coord( 3,s._size.y)
		if s.location.x+s._size.x > s._term.size.xy.x:
			x=(s.location.x + s._size.x)-s._term.size.xy.x
			s._size=Coord(x,s._size.y)
		if s.location.y + s._size.y > s._term.size.xy.y:
			y = (s.location.y + s._size.y) - s._term.size.xy.y
			s._size = Coord(s._size.x, y)


		return s._size

	@size.setter
	def size(s,value):
		s._size=value
		s._queue.draw+=[s._border.erase]
		for disp in s.displays:
			s.displays[disp].size=s._size-Coord(2,2)


	def _resize_border(s):
		erase_old=str(s._border.erase)
		s._border.erase.size=s.size
		s._border.frame.size=s.size
		border_new=str(s._border.frame)
		return erase_old.format(MKUP=s.mkup)+border_new.format(MKUP=s.mkup)

	@property
	def border(s):
		if s._border.current is None:
			s._border=s._border.frame

		return s._border.current
	def _build(s):
		for l,line in enumerate(s.size.y):
			LL=s._symset.current.VL
			RR=s._symset.current.VL
			if l==0:
				LL=s._symset.current.TLC
				RR=s._symset.current.TRC
			if l==s.size.y-1:
				LL=s._symset.current.BLC
				RR=s._symset.current.BRC

			XYL=Coord(s.location.y+l,s.location.x)
			XR=Coord(s.location.y+l,s.location.x+s.size.x)
			s._lst.frameborder+=[s._tpl.frameborder.format(XYL=XYL,XR=XR,MKUP=s.mkup,L=LL,R=RR,RESET=ansi.RESET)]
	def _erase(s):
		opts=s._flags['MKUP']['ACTIVE']
		locx=s.location.x
		locy=s.location.y
		s._lst['erase'][1] =s._tpl['CLEAR'][1].format(XY=s.location, **opts)
		j=0
		for i in range(2,s.size.y-1):
			XYL=s.location + Coord(0, i - 1)
			XYR=s.location + Coord(s.size.x-1,i-1)
			p1=s._tpl['CLEAR'][2].format(XYL=XYL, **opts)
			p2=s._tpl['CLEAR'][3].format(XYR=XYR, **opts)
			s._lst['erase'][i]=(p1 + p2)
			j=i
		s._lst['erase'][j + 1] = s._tpl['CLEAR'][4].format(XY=s.location + Coord(0, j), **opts)
		s.frame=''.join(s._lst['erase'].values())
		s._str['erase']= ''.join(s._lst['erase'].values())
	def _test(s):
		opts=s._flags['MKUP']['ACTIVE']
		locx=s.location.x
		locy=s.location.y
		s._lst['test'][1] =s._tpl['TEST'][1].format(XY=s.location, **opts)
		j=0
		for i in range(2,s.size.y-1):
			XYL=s.location + Coord(0, i - 1)
			XYR=s.location + Coord(s.size.x-1,i-1)
			p1=s._tpl['TEST'][2].format(XYL=XYL, **opts)
			p2=s._tpl['TEST'][3].format(XYR=XYR, **opts)
			s._lst['test'][i]=(p1 + p2)
			j=i
		s._lst['test'][j + 1] = s._tpl['TEST'][4].format(XY=s.location + Coord(0, j), **opts)
		s.frame=''.join(s._lst['test'].values())
		s._str['test']= ''.join(s._lst['test'].values())




	def _eraseFrame(s):
		print(s._str['test'], end='', flush=True)
	def _testFrame(s):
		print(s._str['test'], end='', flush=True)

	def _makeTitle(s):
		nosep=''
		if isinstance(s.name,str):
			noprefix=s.name.lstrip('frm')
			nosep=noprefix.lstrip('_')
		return nosep
	@property
	def focus(s):
		return s._flags.framestate.focus
	@focus.setter
	def focus(s,val):
		s._flags.framestate.focus=val
		s.draw()
	@property
	def mkup(s):
		s._mkup.active=s._mkup.default
		if s._flags.framestate.focus:
			s._mkup.active=s._mkup.focus
		if s._flags.framestate.active:
			s._mkup.active=s._mkup.active
		return s._mkup.active.ansi

	def show(s,val=True):
		s._hidden=not val
		for disp in s.displays:
			s.displays[disp].show(val)
		s._state=2
		s.draw()


	async def adraw(s):
		if 	s._flags['asyncdraw'].is_set():
			await s._flags['asyncdone'].wait()
			s._flags['asyncdone'].eraseframe()
			return
	def drawqueue(s):
		loop=asyncio.get_running_loop()

	def checkflag(s,flag):
		if flag == s.State.INIT:
			s._flags.drawstate-=s.State.INIT

	def draw(s):
		for item in s._queue.draw:
			print(item,end='',flush=True)
		for disp in s.displays:
			s.displays[disp].draw()







		# if s._state==0:
		#
		# elif s._state==1:
		# 	s._eraseFrame()
		# 	s._makeFrame()
		# elif s._state==2:
		# 	s._wipeFrame()
		# 	s._makeFrame()
		# if not s._hidden:
		# 	for disp in s.displays:
		# 		s.displays[disp].state=s._state
		# 		s.displays[disp].draw()
		# 	s._drawFrame()
		# 	s._state=3

	def addDisplay(s,name,disp,select=True):
		did=len(s.displays)+1
		s.displays[did]=disp(ctx=s._ctx, parent=s, name=name)
		s.selectDisplay(did)
		return s.displays[did]
	def addMenu(s,menu,**opts):
		# fg = Color(0, 196, 196)
		# mycolors = ColorSet(fg=fg)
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
		s._flags['drawstate']^=s.State.WIPE
		s.location=s.location+location
		s.draw()

	def h_resize(s,val):
		s._flags['drawstate']^=s.State.WIPE
		s.size=Coord(s.size.x+val,s.size.y)
		s.draw()

	def v_resize(s,val):
		s._flags['drawstate']^=s.State.WIPE
		s.size = Coord(s.size.x, s.size.y + val)
		s.draw()



class FrameSet:

	def newFrame(s,term=None,name=None,location=Coord(1,1),size=Coord(80,5),display=None,linenrs=True,border=True):
		framename='frm_'+name.lstrip('frm_')
		s.__setattr__(framename,Frame())



if __name__=='__main__':
	from libTerm.modules.class_context import Context
	ctx=Context()
	ctx.addFrame(name='frm_First',
					  location=Coord(10,10),
					  size=Coord(Term().size.xy.x//2 or 80,Term().size.xy.y//2 or 10),
					  )
	# ctx.addFrame(name='frm_Second',
	# 				  location=Coord(20,10),
	# 				  size=Coord(15 ,10),
	# 				  )

	# from time import sleep
	# i=0
	# while i <20:
	# 	i+=1
	# 	sleep(0.2)
	# 	ctx.frame.h_resize(-1)

