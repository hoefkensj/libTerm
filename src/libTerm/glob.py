#!/usr/bin/env python

def IfInitialized(method):
	def ifinitialized(object,*a,**k):
		return method(object,*a,**k)
	return ifinitialized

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
called=0
def _Term():
	calls=0
	def _term(idx=[],reg=[],*a,**k):
		nonlocal calls
		calls+=1

		if len(reg) == 0:
			reg+=[TermReg()]
			idx+=[reg[0].new(*a,**k)]


		return reg[0].get(idx[0])
	return _term