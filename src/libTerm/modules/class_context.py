#!/usr/bin/env python
import asyncio
from libTerm.modules.class_coord import Coord


class Context:
	def __init__(s,term=None,loop=None,name=None,**k):
		s.name=name
		s._term=k.get('term')
		s._loop=loop
		s._frames={}
		s._spacefill=[]
		s._frameid=0
		s._idcount=0
		s._focusid=0
		s._show=False
		s._location=Coord(1,1)
		s._size=Coord(1,1)

		s.frame=None
		s._controls=None

		if s._loop is None:
			s._init_loop()
		if s._term is None:
			s._init_term()
		if s._controls is None:
			s._init_controls()

	def _init_loop(s):
		try:
			loop=asyncio.get_running_loop()
		except Exception as E:
			loop=asyncio.new_event_loop()
		s._loop=loop
	def _init_term(s):
		from libTerm import Term
		s._term=Term()

	def _init_controls(s):
		from libTerm.modules.class_controls import Controls
		s._controls=Controls(ctx=s)

	def _mkframeid(s):
		s._idcount += 1
		return s._idcount
	@property
	def loop(s):
		return s._loop
	@property
	def term(s):
		return s._term

	@property
	def control(s):
		return s._controls
	@control.setter
	def control(s,ctrl):
		s._controls.match(ctrl)



	def addFrame(s,**k):
		from libTerm.modules.class_frame import Frame
		fid=s._mkframeid()
		frm=Frame(ctx=s, **k)
		print('\x1b[1;50Hframesize:',repr(frm.size))
		s.__setattr__(k.get('name',f'frm{str(fid).capitalize()}'),frm)
		s._frames[fid]=frm
		if s._focusid==0:
			s.focusFrame(fid)
		frm.show=True
		return frm

	def focusFrame(s,frameid):
		frameid=frameid%(s._idcount+1)
		if s.frame is not None:
			s.frame.focus=False
		s.frame=s._frames.get(frameid)
		if frameid !=0:
			s.frame.focus=True
			s._frameid=frameid
		s._focusid=frameid

	def focusNext(s,*a):
		s.focusFrame(s._focusid+1)

	def show(s,state=True):
		s._show=state
		for f in s._frames:
			s._frames[f].show(state)

	def ExitProcedure(s):
		s.term.mode = s.term.MODE.DEFAULT
		s.term.buffer = s.term.BUFFER.DEFAULT

	def __enter__(s):
		print('enter')
		s.__startup__()

	def __startup__(s):
		# s.term.buffer = s.term.BUFFER.ALTERNATE
		if s.loop is None:
			s.loop=s._getLoop()
		s.loop.run_forever()

	def __exit__(s):
		pass

	def _getLoop(s):
		try:
			loop=asyncio.get_running_loop()
		except Exception:
			loop=asyncio.new_event_loop()
		return loop

