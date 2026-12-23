#!/usr/bin/env python
import asyncio
from abc import ABCMeta, abstractmethod

from libTerm.components.enums import DrawState, Move
from libTerm.components.rgbcolor import ColorSet, RGBColor as Color
from libTerm.components.structs import FixedSet,ViewRange,TemplateString

from libTerm import Term,Coord,Ansi


# class LineDisplay:
# 	def __init__(s, ctx, pkg, location, size):
# 		s.ctx = ctx
# 		# s.pkg=pkg
# 		s.loc = location
# 		s.size = size
# 		s.build()
# 		s.tpl_line = '\x1b[{Y};{X}H{MKUP}{LINE}\x1b[m'
# 		s.linetpl = ''
# 		s.mkup = '\x1b[38;2;160;160;160m'
# 		s.tpl_lines = []
# 		s._scroll = False
# 		s._wrap = False  # were there any wraps
# 		s._wordwrap = False  # True to enable wrapping
# 		s.viewrange = (-s.size.y, -s.size.y + s.size.y)
# 		s.viewshift = 0
# 		s.linecount = 0
# 		s.lines = []
# 		s.data = []
# 		s.buffer = None
# 		s.update()
# 		s.m = 0
#
#
# 	def scroll(s, val):
# 		if not s._scroll:
# 			last = len(s.data)
# 			first = last - s.size.y
# 			s.viewrange = (first, last)
# 			s._scroll = True
# 		first, last = s.viewrange
# 		first += val
# 		last += val
# 		s.viewrange = (first, last)
# 		for l, line in enumerate(s.data[first:last]):
# 			print(s.linetpl.format(Y=s.loc.y + l, LINE=s.crop(line)), end='', flush=True)
# 		if s._scroll:
# 			if s.viewrange[1] == s.linecount:
# 				s._scroll = False
# 				s.update()
#
#
# 	def shift(s, val):
# 		if not s._shift:
# 			s.viewshift = 0
# 			s._shift = True
# 		s.viewshift += val
# 		for line, tpl in zip(s.data[-s.size.y:], s.tpl_lines):
# 			print(tpl.format(LINE=s.crop(line)), end='', flush=True)
#
#
# 	def control(s, key):
# 		if key == '\x1b[B':
# 			s.scroll(1)
# 		elif key == '\x1b[A':
# 			s.scroll(-1)
#
#
# 	def crop(s, line):
# 		if len(line) >= s.size.x:
# 			while len(line) > (s.size.x - 4):
# 				line = line[s.viewshift:-4 + s.viewshift]
# 			line += '\x1b[{G}G\x1b[38;2;64;192;64m⟫\x1b[m'.format(G=s.loc.x + s.size.x - 2)
# 		else:
# 			line = line.ljust(s.size.x).rjust(s.size.x)
# 		return line
#
#
# 	def build(s):
# 		s.linetpl = s.tpl_line.format(Y='{Y}', X=s.loc.x, LINE='{LINE}', MKUP=s.mkup)
#
#
# 	def append(s, line):
# 		if s.linecount < s.size.y:
# 			s.data[s.linecount] = line.rstrip('\n')
# 		else:
# 			s.data.append(line.rstrip('\n'))
# 		s.linecount += 1
# 		s.update()
#
#
# 	def update(s):
# 		if not s._scroll:
# 			for l, line in enumerate(s.data[s.viewrange[1]:s.viewrange[0]]):
# 				print(s.linetpl.format(Y=s.loc.y + s.size.y - l, LINE=s.crop(line)), end='', flush=True)
#

class Markup():
	def __init__(s,name):
		s.name=name
	def set(s,property,value):
		s.__setattr__(property,value)

	def get(s,*props):
		return '\x1b['+';'.join([s.__getattribute__(prop) for prop in props])+'m'


		

class TemplateSet(FixedSet):
	def __init__(s,):
		s._gen=['mkup','xy','mkup','mods','lpad','rpad','ctrl']
		s._ctrls=['sel','foc','pic','cnf']
		s._keys=['prefix','suffix','string','num','data',]

		strs = {}
		for key in s._keys:
			strs[key]={}
			for ctrl in s.ctrls:
				strs[key][ctrl]='{}{}{}'.format(f'{{{ctrl.upper()}}}',f'{{{key.upper()}}}',f'{{ENDMKUP}}')
			setattr(s,key,string)

		def tpl(key):
			s._keys.get(key)

	def apply_mkup(s,item,markup=None):
		if markup=='all'|markup is None:
			for mkup in s.markups:
				item=s.apply_mkup(item,mkup)
			else:
				item=s.markups[markup].format(data=item)
		return item
	def apply_ctrl(s,item,control=None):
		if control=='all'| control is None:
			for ctrl in s.markups:
				item=s.apply_control(item,ctrl)
			else:
				item=s.controls[control].format(data=item)
		return item



	# def enable(s,):
	def __str__(s):                                                                                                                                                                                    
		return '{LOC}{CTRL}{PREFIX}{DATA}{SUFFIX}{END}'.format(**s)
	def __dict__(s):
		return {'LOC':s.location,
		'CTRL':s.control,
		'PREFIX':s.markup+s.prefix+s.demarkup,
		'DATA':s.markup+s.data+s.demarkup,
		'SUFFIX':s.markup+s.suffix+s.demarkup,
		'END':s.end	}

# class Preset(FixedSet):
# 	def __init__(s,*a,**k):
# 		super.__init__()
#
# preset_color.default=Preset(
# **{
# 	'line'            :   ColorSet(fg=Color(192,192,192)),
# 	'linenr'          :   ColorSet(fg=Color(192,192,192)),
# 	'gutter'          :   ColorSet(bg=Color(64,64,64)),
# 	'selectedline'    :   ColorSet(bg=Color(64,64,64)),
# 	'editline'        :   ColorSet(bg=Color(64,64,64)),
# 	'bullet'          :   ColorSet(fg=Color(192,192,192)),
# })
#
# tpl_line.default=TemplateSet(
# **{
# 	'loc'             :   '{XY}' ,
# 	'ctrl'            :   '{MODS}' ,
# 	'prefix'          :   '{MKUP}{LPAD}{{PREFIX}}{RPAD}{END}' ,
# 	'line'            :   '{MKUP}{LPAD}{{LINE}}{RPAD}{END}' ,
# 	'suffix'          :   '{MKUP}{LPAD}{{SUFFIX}}{RPAD}{END}' ,
# 	'end'             :   '{RESET}' ,
# })
#
#








mods = '{SEL}{FOC}{PIC}{CNF}'
mkup = '{FG}{BG}{HL}{UL}'


class DisplayBase(metaclass=ABCMeta):
	Ansi=Ansi
	_term= Term()
	_prop = FixedSet(lgut=True,rgut=True, lnrs=True, wrap=False,scroll=True,shift=True)
	_flags = FixedSet('initialized', 'displaystate', 'contentstate', 'changed')
	_flags.changed = FixedSet('visible','size', 'location', 'displaystate', 'drawstate','data', defaults=[asyncio.Event()])
	_flags.displaystate = FixedSet('focus', 'hidden', 'active', defaults=[False])
	_flags.contentstate = FixedSet('overflow', 'scroll', 'shift', defaults=[False])

	_mkup = FixedSet('active', 'current','default', 'selected', defaults=[
				FixedSet('line', 'linenr', 'gutter', 'bullet', 'selectedline', 'editline' )])
	_opts = FixedSet('numbers', 'gutter', 'bullets', 'gutters', 'hidden', 'wrap', 'scroll', defaults=[False])
	_symset = FixedSet(bullets='⟪«‹… …›»⟫')
	_templates = FixedSet('default', defaults=[
					FixedSet('line', 'lgutter','rgutter','lspacer','rspacer','lpad','rpad', 'mods', 'mkup')])
	_buffers=FixedSet('print','line','clear',defaults=[{}])
	_data=FixedSet(lines={},idx=0,count=0,longest=0)


	def __init__(s, ctx=None, parent=None,*a, **k):
		s.name = k.get('name', k.get('frm'))
		s._ctx= ctx
		s._parent=parent
		s._location = Coord(0,0)
		s._size = Coord(0,0)
		s._queue_draw=[]
		s._queue_event=asyncio.Event()
		s._drawcount=0

		s.limits={}
		s._location=None
		s._size=None
		s._count={}

	@property
	def ctx(s):
		return s._ctx

	@property
	def loop(s):
		return s.ctx.loop

	@property
	def drawqueue(s):
		while s._queue_draw:
			yield s._queue_draw.pop(0)

	@drawqueue.setter
	def drawqueue(s, item):
		s._queue_draw += [item]
		s._queue_event.set()


	@property
	def location(s):
		s._location=s._parent.location+Coord(1,1)
		return s._location

	@property
	def size(s):
		return s._parent.size-Coord(2,2)

	@property
	def focus(s):	return s._flags.displaystate.focus
	@focus.setter
	def focus(s,val):
		s._flags.displaystate.focus=val
		s._flags.changed.focus.set()

	@property
	def active(s):	return s._flags.displaystate.active
	@active.setter
	def active(s,val):
		s._flags.displaystate.active=val
		s._flags.changed.active.set()

	@property
	def show(s):	return not s._flags.displaystate.hidden
	@show.setter
	def show(s,val):
		s._flags.displaystate.hidden=val
		s._flags.changed.visible.set()

	@property
	def mkup(s):
		s._mkup.current=s._mkup.default
		if s._flags.displaystate.focus:
			s._mkup.current=s._mkup.focus
		if s._flags.displaystate.active:
			s._mkup.current = s._mkup.active
		return	s._mkup.current



	@property
	def drawqueue(s):
		while s._queue_draw:
			yield s._queue_draw.pop(0)
	@drawqueue.setter
	def drawqueue(s,item):
		s._queue_draw+=[item]
		s._queue_event.set()

	async def asyncdraw(s):
		print('asyncdraw')
		# await s._flags.initialized.wait()
		while True:
			await s._queue_event.wait()
			s.draw()
			s._queue_event.clear()

	def draw(s):
		printstring = ''
		s._drawcount += 1
		for i, item in enumerate(s.drawqueue):
			string = item.format(XY=s.location.ansi, **s.mkup)
			printstring += '{XY}{STR}'.format(XY=s.location.ansi, STR=string, **s.mkup)
		print(printstring.format(**s.mkup), end='', flush=True)






from libTerm.components.templatefab import load_linedisplay
class LineDisplay(DisplayBase):
	"""
	a line display that is framed of in size , and can be used to
	print lines to. it fills the linebuffer untill full and then
	starts autoscrolling new prints. it allows for scrolling back up
	and down, by default lines are not wrapped but cropped , the cropped
	charakters can be accessed in scroll mode by moving the viewport right

	"""
	_prop = FixedSet('title', 'subtitle')
	def __init__(s,ctx=None,parent=None,**k):
		super().__init__(ctx=ctx,parent=parent,**k)
		s._viewrange = FixedSet('v', 'h', defaults=[ViewRange(1, 1)])
		s._mkup.default.line=ColorSet(bg=Color(0,0,0))
		s._mkup.default.gutter=ColorSet(bg=Color(64,64,64))
		s.ctx.loop.create_task(s.asyncdraw(),name='displaydraw')
		s.ctx.loop.create_task(s.queuelines(),name='queuelines')
		s._templates.default=TemplateString('{LGUTTER}{LSPACER}{DATA}{RSPACER}{RGUTTER}')
		s._templates.default.lgutter=TemplateString('{MKUP}{LGUTTER}{RESET}',reset=Ansi.RESET)
		s._templates.default.lspacer=TemplateString('{MKUP}{LSPACER}{RESET}',mkup='',reset=Ansi.RESET)
		s._templates.default.data=TemplateString('{MKUP}{DATA}{RESET}',reset=Ansi.RESET)
		s._templates.default.rspacer=TemplateString('{MKUP}{RSPACER}{RESET}',mkup='',rspacer='',reset=Ansi.RESET)
		s._templates.default.rgutter=TemplateString('{MKUP}{RGUTTER}{RESET}',mkup='',rgutter='',reset=Ansi.RESET)
		s._templates.default.lgutter.mkup=ColorSet(bg=Color(32,32,32),fg=Color(128,128,128)).ansi
		s._templates.default.data.mkup=ColorSet(bg=Color(0,0,0)).ansi
		s._templates.default.lgutter.lgutter='{LNR}. '
		s._templates.default.lspacer.lspacer=' '
		s._flags.changed.data.clear()

		# s._templates.default.lgutter= Color(132, 132, 132).ansibg + '{LGUTTER}' + Ansi.RESET

		s._initdisplay()


	def __len__(s):
		return s._data.idx

	def _initdisplay(s):
		display=s._templates.default()
		display.data=' '*(s.size.x-3)
		display.lgutter=''
		display.rgutter=''
		display.lspacer=''
		display.rspacer=''

		lines=[str(display) for line in range(s.size.y)]
		s.drawqueue=f'{Move.DOWN(1)}{Move.LEFT(s.size.x)}'.join(lines)

	@property
	def lines(s):
		return s._data.lines.values()

	def _printrange(s, xy):
		x={}
		y={}
		x['start']=s.location.x
		y['start']=s.location.y
		x['stop']=s.location.x+s.size.x
		y['stop']=s.location.y+s.size.y
		XY={'x':x,'y':y}

		return XY.get(xy)

	def printline(s,line):
		"""
		Prints/Appends a line to the display
		:param line: the string/line to append
		:return:
		"""


	def print(s,text):
		for line in text.split('\n'):
			if line != '':
				s.addline(line.replace("\n",''))

	# def initspace(s):
	# 	# s.printrng('y')
	#
	# 	line = s._buffers['print'][l]
	# 	wipe = ' ' * (s.size.x - 4)
	# 	xy = f'\x1b[{{Y}};{s.location.x}H'
	# 	ltpl = s._templates['default']['LINE']
	# 	mtpl = s._templates['default']['MKUP']
	#
	# 	if s.opts.hidden is False:
	# 		for l in range(1,s.size.y):
	# 			mkup = mtpl.format(FG='',  BG='',  UL='', HL='')
	# 			loc = ltpl['LOC'].format(XY=xy.format(Y=line))
	# 			prefix = ltpl['PREFIX'].format(LPAD='', RPAD='', MKUP=mkup)
	# 			suffix = ltpl['SUFFIX'].format(LPAD='', RPAD='', MKUP=mkup)
	#
	# 			print(line['LINE'].format(SEL='',LINE=wipe,LNR=gutter))



	def frame_fill(s, adjust):
		for l, idx in enumerate(s._data.lines, start=1):
			tpls = s._buffers['line'][l]
			line = s._data.lines.idx
			if s.opts.numbers:
				nr = f'{idx}. '.rjust(len(str(idx)) + 3)
				lnr = s._templates.default.gutter.number.format(NUM=nr)
				adjust = -len(nr)
			if not s.opts.wrap:
				line = line['crop'](adjust=adjust)
			
			s._buffers['print'][l] = [str(s._buffers['line'][l]['LOC'])]
			s._buffers['print'][l] += [tpls['LINE'].format(PREFIX=lnr, LINE=line, SUFFIX='')]

	def frame_autoscroll(s,adjust):
		for l in range(1, s.size.y + 1):
			tpls = s._buffers['line'][l]
			offset = s._viewrange['v'].start + l
			line = s._data.lines[offset]
			if s.opts.numbers:
				nr = f'{offset}. '.rjust(4)
				lnr = s._templates.default.gutter.number.format(NUM=nr)
				adjust = -len(nr)
			if not s.opts.wrap:
				line = line['crop'](adjust=adjust)
			s._buffers['print'][l] = [stdfr(s._buffers['line'][l]['LOC'])]
			s._buffers['print'][l] += [tpls['LINE'].format(PREFIX=lnr, LINE=line, SUFFIX='')]



	async def extendlines(s):
		for line in [*s._data.lines.values()]:
			if len(line) < s._data.longest:
				line.ljust( s._data.longest)
				# line.crop=s.crop(line.data)

	def wrap(s,line):
		# TODO: figure this out as it seems impossible with this setup
		def wrapped(adjust=0):

			save=ctx._term.cursor.quicksave
			load=ctx._term.cursor.quickload
			down=Move.DOWN
			maxw   = s._viewrange['h'].size
			start  = s._viewrange['h'].start
			stop   = s._viewrange['h'].stop+adjust+2
			ol = line.ljust(maxw).rjust(maxw)
			ll=[]
			while ol :
				ll+=[save()+ol[:maxw]+load()+down()]
				ol=ol[maxw:]


	# def crop(s,line):
	# 	def cropped(adjust=0):
	# 		cropping = False
	# 		clipping = False
	# 		nfix   = color(64,192,64).ansi.fg + '…' + '\x1b[39m'
	# 		maxw   = s._viewrange['h'].size
	# 		start  = s._viewrange['h'].start
	# 		stop   = s._viewrange['h'].stop+adjust+2
	# 		suffix = f' [{nfix}]' if len(line)>(maxw+adjust) else False
	# 		l      = line.ljust(maxw).rjust(maxw)[start:stop]
	# 		crop   = line.ljust(maxw).rjust(maxw)[stop:]
	# 		if crop.strip(' ')!='':
	# 			cropping=True
	# 		if start > 0:
	# 			clipping=True
	# 		if clipping:
	# 			l=nfix+l[:-1]
	# 		if cropping:
	# 			l=l[:-5]+suffix
	#
	# 		#
	# 		# if len(l)<s._viewrange['h'].size+adjust:
	# 		# 	l+=' '*(s._viewrange['h'].size+(adjust-len(l)))
	#
	# 		return l
	# 	return cropped

	def addline(s,line):
		s._data.idx+=1
		s._viewrange.v.end=s._data.idx
		s._data.lines[s._data.idx]=line
		if not s._flags.contentstate.overflow:
			s._viewrange.v.grow(1)
			s._flags.changed.data.set()
		else:
			s._viewrange.v.shift(1)
			s._flags.changed.data.set()

		if s._data.idx == s.size.y+1:
			s._flags.contentstate.overflow=True


	def scroll(s, val):
		v=val
		draw = s.STATE
		if not s._scroll:
			s._scroll = True
		if s._scroll:
			if s._viewrange['v'].stop+1 == s._data.idx:
				s._scroll = False
			elif s._viewrange['v'].start == 1:
				v=0
			elif val ==0:
				s._scroll= False
		s._viewrange['v'].shift(v)
		s.drawflag=draw.WIPE | draw.REBUILD | draw.DRAW
		s.draw()

	def shift(s,val):
		if not s._shift:
			s._shift = True
		s._viewrange['h'].shift(val)
		s.update_buffers()


	async def queuelines(s):
		while True:
			lines=[]
			await s._flags.changed.data.wait()
			for idx in s._viewrange.v():
				lnr=str(idx).rjust(len(str(s._viewrange.v.end)))
				s._templates.default.lgutter.lgutter = lnr
				data=str(s._data.lines[idx]).rstrip(' ')
				width = s.size.x - (len(lnr))-3

				if len(data)>width:
					s._templates.default.data.data=data[:width]+'…'
					s._templates.default.rgutter.mkup=Color(0,255,255).ansifg
					s._templates.default.rgutter.rgutter='»'
				else:
					s._templates.default.data.data=data.ljust(width,' ')
					s._templates.default.rgutter.mkup = Color(0, 255, 255).ansifg
					s._templates.default.rgutter.rgutter = ' '
				lines+=[str(s._templates.default)]

			printlines=f'{Move.DOWN(1)}{Move.LEFT(s.size.x)}'.join(lines)
			s.drawqueue=printlines


			s._flags.changed.data.clear()