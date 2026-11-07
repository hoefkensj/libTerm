#!/usr/bin/env python

from libTerm import Ansi
from libTerm.components.structs import SymbolSet, FixedSet , Border
from libTerm.modules import Coord
from libTerm.components.enums import DrawState
from abc import ABCMeta, abstractmethod
import asyncio


class FrameBase(metaclass=ABCMeta):
	STATE=DrawState
	_symset = FixedSet('current','box', 'test', 'default', 'clearframe', 'user')
	_prop = FixedSet('title', 'subtitle','border')
	_flags = FixedSet('framestate','drawstate')
	_mkup = FixedSet('active', 'default', 'focus', defaults=[FixedSet('bg', 'fg', 'reset', 'unset')])

	def __init__(s,ctx=None,*a, **k):
		s.name = k.get('name', k.get('frm'))
		s._ctx= ctx
		s._term = ...
		s._location = ...
		s._size = ...

		s._flags.framestate = FixedSet('focus', 'hidden')
		s._flags.drawstate = DrawState(0)
		s._location = ...
		s._size = ...
	@property
	@abstractmethod
	def location(s):...

	@location.setter
	@abstractmethod
	def location(s,value):...

	@property
	@abstractmethod
	def size(s):...

	@size.setter
	@abstractmethod
	def size(s,value):...


# s=FixedSet('test', 'ikkel', 'zzz')
# s.test='sss'
# s['zzz']='best'
# # s.bbb='llk'
# print(repr(s))
# print(s._list)

tpl= FixedSet('line', 'border', 'buffer', 'borders', 'clear', 'test')
tpl.line='{{XY}}{BG}{FG}{{LINE}}'
tpl.border= FixedSet('top', 'mid', 'bot')
tpl.border.top='{{{XY}}}{{BG}}{{FG}}{LTC}{HLS}{RTC}{{RESET}}'
tpl.border.mid= ['{{XYL}}{MKUP}{VL}{{RESET}}', '{{XYR}}{MKUP}{VL}{{RESET}}', ]
tpl.border.bot= lambda width :'{{{XY}}}{{MKUP}}{{LBC}}{HLS}{{RBC}}{{{RESET}}}'.format(HLS='{HL}'*(width - 2))
# tpl.borders[1] =
# symset.box = ' ─━│┃┄┅┆┇┈┉┊┋┌┍┎┏┐┑┒┓└┕┖┗┘┙┚┛├┝┞┟┠┡┢┣┤┥┦┧┨┩┪┫┬┭┮┯┰┱┲┳┴┵┶┷┸┹┺┻┼┽┾┿╀╁╂╃╄╅╆╇╈╉╊╋╌╍╎╏═║╒╓╔╕╖╗╘╙╚╛╜╝╞╟╠╡╢╣╤╥╦╧╨╩╪╫╬╭╮╯╰╱╲╳╴╵╶╷╸╹╺╻╼╽╾╿▀▁▂▃▄▅▆▇█▉▊▋▌▍▎▏▐░▒▓▔▕ ▖▗▘▙▚▛▜▝▞▟■□▢▣▤▥▦▧▨▩▪▫▬▭▮▯▰▱'
# symset.default = SymbolSet(*'╭╮│─╰╯┬┴├┤┌┐└┘')
# symset.clearframe = SymbolSet()
# symset.test = SymbolSet(*'++|-++++++++++')


class Frame(FrameBase):
	"""
	a line display that is framed of in size , and can be used to
	print lines to. it fills the linebuffer untill full and then
	starts autoscrolling new prints. it allows for scrolling back up
	and down, by default lines are not wrapped but cropped , the cropped
	charakters can be accessed in scroll mode by moving the viewport right

	"""

	STATE=DrawState

	def __init__(s,ctx=None,**k):
		super().__init__(ctx=ctx,**k)
		s._symset.default=SymbolSet(*'╭╮│─╰╯┬┴├┤┌┐└┘')
		s._border=Border(symbols=s._symset.default)
		s._str= FixedSet('frameborder', 'clearborder', 'wipeframe')
		s._lst= FixedSet('frameborder', 'clearborder', 'wipeframe')
		s._tpl= FixedSet('frameborder','mkup')
		# s._mkup.DEFAULT=FixedSet('BH', 'FG', 'RESET', 'UNSET')
		# s._mkup.FOCUS=FixedSet('BH', 'FG', 'RESET', 'UNSET')

		s._flags.framestate.hidden=False
		s._flags.framestate.focus=False
		s.lines={}
		s.displays={}
		s.display=None
		s.location=k.get('location',Coord(1,1))
		s._setsize=k.get('size')
		s.size=k.get('size')

		s._str.frameborder= '' #string to print the frameborder whole
		s._str.clearborder= '' # string to print ' ' over the frame border
		s._str.wipeframe= '' # string to print to wipe the frame and its border

		s._lst.wipeframe={}
		s._lst.frameborder={}
		s._lst.clearborder={}


		s._tpl.mkup='{MOD}{FG}{BG}'

	@property
	def location(s): return s._location
	@location.setter
	def location(s,value):
		s._location=Coord(value)
		s._border.location=s._location
		for disp in s.displays:
			s.displays[disp].location=s._location
	@property
	def size(s):
		if s._size is None:
			s._size=s._term.size.xy
		if s._size.y < 3:
			s._size =  Coord(s._size.x,3)
		return s._size
	@size.setter
	def size(s,value):
		s._size=value
		s._border.size=s.size
		for disp in s.displays:
			s.displays[disp].size=s._size-Coord(2,2)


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
			s._lst.frameborder+=[s._tpl.frameborder.format(XYL=XYL,XR=XR,MKUP='',L=LL,R=RR,RESET=ansi.RESET)]

	def _clear(s):
		opts=s._flags['MKUP']['ACTIVE']
		locx=s.location.x
		locy=s.location.y
		s._lst['clear'][1] =s._tpl['CLEAR'][1].format(XY=s.location, **opts)
		j=0
		for i in range(2,s.size.y-1):
			XYL=s.location + Coord(0, i - 1)
			XYR=s.location + Coord(s.size.x-1,i-1)
			p1=s._tpl['CLEAR'][2].format(XYL=XYL, **opts)
			p2=s._tpl['CLEAR'][3].format(XYR=XYR, **opts)
			s._lst['clear'][i]=(p1 + p2)
			j=i
		s._lst['clear'][j + 1] = s._tpl['CLEAR'][4].format(XY=s.location + Coord(0, j), **opts)
		s.frame=''.join(s._lst['clear'].values())
		s._str['clear']= ''.join(s._lst['clear'].values())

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



	def _drawFrame(s):
		print(s._str['frame'], end='', flush=True)
	def _clearFrame(s):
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
		if s._flags.framestate.focus:
			s._mkup.active=s._mkup.focus

		return s._mkup.active
	def show(s,val=True):
		s._hidden=not val
		for disp in s.displays:
			s.displays[disp].show(val)
		s._state=2
		s.draw()


	async def adraw(self):
		if 	s._flags['asyncdraw'].is_set():
			await s._flags['asyncdone'].wait()
			s._flags['asyncdone'].clearframe()
			return
	def drawqueue(s):
		loop=asyncio.get_running_loop()

	def checkflag(s,flag,):
		if flag == s.STATE.INIT:
			s._flags.drawstate-=s.STATE.INIT

	def draw(s):
		draw=s.STATE
		INIT=draw.INIT
		WIPE=draw.WIPE
		CLEAR=draw.CLEAR
		DEFAULT=draw.DEFAULT


		if s.checkflag(INIT):
			print('init')
			s._build()
			s._clear()
			s._test()
			s.setflag(draw.DRAW)
			s.setflag(draw.DEFAULT)

		if s.checkflag(draw.DEFAULT,clear=False):
			if s.checkflag(draw.START,new=draw.INIT):
				s.raw()

		print('4')

		s._flags['asyncdraw'].set()

		if draw.DEFAULT in s.drawflag:
			print('DEFAULT')

			if checkflag(draw.WIPE,draw.DRAW):
				pstate()
				s._testFrame()
				# s._makeFrame()
			if checkflag(draw.CLEAR,draw.DRAW):
				pstate()
				s._clearFrame()
				# s._makeFrame()
			if checkflag(draw.UPDATE,draw.DRAW):
				pstate()
				# s.update_buffers()
				# forcedraw()
			if checkflag(draw.BUILD,draw.DRAW):
				s._build()
				pstate()

			if checkflag(draw.REBUILD,draw.DRAW) :
				s._clear()
				s._build()
				pstate()
			if checkflag(draw.REDRAW):
				pass

		if checkflag(draw.DRAW) :
			pstate()
			if not s._flags['hidden']:
				s._drawFrame()
				for disp in s.displays:
					s.displays[disp].draw()
			s.clearframeflag(draw.DRAW)
		s._flags['asyncdraw'].clearframe()







		# if s._state==0:
		#
		# elif s._state==1:
		# 	s._clearFrame()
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
		s._flags['drawstate']^=s.STATE.WIPE
		s.location=s.location+location
		s.draw()

	def h_resize(s,val):
		s._flags['drawstate']^=s.STATE.WIPE
		s.size=Coord(s.size.x+val,s.size.y)
		s.draw()

	def v_resize(s,val):
		s._flags['drawstate']^=s.STATE.WIPE
		s.size = Coord(s.size.x, s.size.y + val)
		s.draw()



class FrameSet:

	def newFrame(s,term=None,name=None,location=Coord(1,1),size=Coord(80,5),display=None,linenrs=True,border=True):
		framename='frm_'+name.lstrip('frm_')
		s.__setattr__(framename,Frame())

frm=Frame()
