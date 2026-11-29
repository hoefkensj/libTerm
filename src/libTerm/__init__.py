


from libTerm.components.enums import Buffer as Buffers
from libTerm.components.enums import Move as Moves
from libTerm.components.enums import Mode as Modes
from libTerm.components.enums import Ansi
from libTerm.modules.class_coord import EditCoord as Coord

from libTerm.modules.class_colors import Colors
from libTerm.glob import _Term
_term=_Term()
Term=lambda:_term()