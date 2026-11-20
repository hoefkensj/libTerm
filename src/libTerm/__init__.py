


from libTerm.components.enums import Buffer as Buffers
from libTerm.components.enums import Move as Moves
from libTerm.components.enums import Mode as Modes
from libTerm.components.enums import Ansi
from libTerm.modules.class_coord import EditCoord as Coord

from libTerm.modules.class_colors import Colors
class TermReg:
	def __init__(s):
		s._registry={}
		s._active=0

	def new(s,*a,**k):
		from libTerm.term import Term as TermClass
		idx=len(s._registry)
		s._registry[idx]=TermClass(*a,**k)
		return idx

	@property
	def active(s):
		last=[*s._registry.keys()][-1]
		return last
	@property
	def term(s):
		return s._registry[s.active]

	def get(s,n):
		return s._registry.get(n)

def _Term(idx=[],reg=[],*a,**k):
	if len(reg) == 0:
		reg+=[TermReg()]
		idx+=[reg[0].new(*a,**k)]
		print(len(idx),len(reg))
	return reg[0].get(idx[0])

Term=lambda:_Term()