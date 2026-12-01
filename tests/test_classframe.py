#!/usr/bin/env python
import asyncio
from libTerm import Term,Coord

async def resizer(ctx):
	for _ in range(100):
		i=0;j=0;k=0;l=0
		while i <10:
			i+=1
			await asyncio.sleep(0.01)
			ctx.frm_First.h_resize(+1)
		while j <10:
			j+=1
			await asyncio.sleep(0.01)
			ctx.frm_First.v_resize(+1)
		while k<30:
			j+=1;k+=1
			await asyncio.sleep(0.05)
			ctx.frm_First.h_resize(+1)
			ctx.frm_First.v_resize(+1)
		while k<30:
			j+=1;k+=1
			await asyncio.sleep(0.05)
			ctx.frm_First.h_resize(-1)
			ctx.frm_First.v_resize(-1)

async def Flasher(ctx):
	i = 0
	while True:
		i += 1
		await asyncio.sleep(0.2)
		ctx.frame.focus=not ctx.frame.focus
		# print(repr(ctx.frame.size),i)
if __name__=='__main__':
	from libTerm.modules.class_context import Context
	# term=Term()
	# term.buffer=term.Buffers.ALTERNATE
	# term.mode=term.Modes.CTRL
	term=Term()
	term.mode=term.Modes.CONTROL
	term.buffer=term.Buffers.ALTERNATE
	ctx=Context(term=term)

	def frame(action,value):
		def function(*a):
			getattr(ctx.frame,action)(value)
		return function



	# loop = asyncio.new_event_loop()
	# asyncio.set_event_loop(loop)
	ctx.addFrame(name='frm_First',
				 location=Coord(15,5),
				 size=Coord(25 , 10),
				 title='first',
				 subtitle='frm',
				 status=''
				 )
	from libTerm.modules.class_display import LineDisplay
	ctx.frame.addDisplay(name='display1',disp=LineDisplay,)
	ctx.frame.focus=False
	loop=ctx.loop

	ctx.control.regkey('4',frame('move',Coord(-1,0)))
	ctx.control.regkey('6',frame('move',Coord(+1,0)))
	ctx.control.regkey('8',frame('move',Coord(0,-1)))
	ctx.control.regkey('2',frame('move',Coord(0,+1)))
	# ctx.frame.draw()
	did=ctx.frame.addDisplay(name='line',disp=LineDisplay,)
	ctx.frame.print('testteeee')

	# ctx.frm_First.location=Coord(45,5)
	# ctx.frm_First.size=Coord(80,5)
	ctx.frame.focus=True
	loop.create_task(ctx.frame.asyncdraw(),name='framedraw')
	# t1=loop.create_task(Flasher(ctx),name='flasher')
	# t2=loop.create_task(resizer(ctx),name='resize')



	ctx.frame.focus=False
	loop.run_forever()




# ctx.addFrame(name='frm_Second',
	# 				  location=Coord(20,10),
	# 				  size=Coord(15 ,10),
	# 				  )



