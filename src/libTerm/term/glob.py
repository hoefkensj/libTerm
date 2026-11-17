#!/usr/bin/env python
from libTerm.term import Term as TermClass
# from libTerm.modules.class_context import Context
def value():
	if {**globals()}.get('Value') is None:
		globals()['Value']=0
	globals()['Value']+=1
	return

value()
print('\x1b[160G',globals()['Value'])


def Term():
	Term=TermClass()
	globals()['Term']=Term
	return Term
Term=Term()

