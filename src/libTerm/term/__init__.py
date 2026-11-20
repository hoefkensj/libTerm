#!/usr/bin/env python
import os

if os.name == 'posix':
	from libTerm.term.posix import Term
elif os.name == 'nt':
	from libTerm.term.winnt import Term
else:
	from libTerm.term.mock import Term

__all__ = ['Term']





