#!/usr/bin/env python
import asyncio
from libTerm import Term,Coord

async def resizer(ctx):
	i=0
	while i <200:
		i+=1
		await asyncio.sleep(0)
		ctx.frm_First.h_resize(+5)

async def Flasher(ctx):
	i = 0
	while True:
		i += 1
		await asyncio.sleep(5)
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


	# loop = asyncio.new_event_loop()
	# asyncio.set_event_loop(loop)
	ctx.addFrame(name='frm_First',
					  location=Coord(15,5),
					  size=Coord(25 , 10),
				 	title='first',
				 subtitle='frm',
				 	status=''
					  )
	ctx.frame.focus=False
	from libTerm.modules.class_display import LineDisplay
	did=ctx.frame.addDisplay(name='line',disp=LineDisplay,)
	ctx.frame.print('test')
	# ctx.frame.draw()
	loop=ctx.loop

	loop.create_task(ctx.frame.asyncdraw(),name='framedraw')
	# ctx.frm_First.location=Coord(45,5)
	# ctx.frm_First.size=Coord(80,5)
	ctx.frame.focus=True
	loop.create_task(resizer(ctx),name='resize')
	loop.create_task(Flasher(ctx),name='flasher')
	ctx.frame.focus=False
	loop.run_forever()
	# ctx.addFrame(name='frm_Second',
	# 				  location=Coord(20,10),
	# 				  size=Coord(15 ,10),
	# 				  )



