"""Interactive Bokeh backend for multimetricdiagram (optional extra: [bokeh])."""

from importlib.util import find_spec as _find_spec

if _find_spec('bokeh') is None:
    raise ImportError(
        'multimetricdiagram.bokeh requires bokeh>=3.3; '
        'install with: pip install multimetricdiagram[bokeh]'
    )

from . import taylor as taylor  # pylint: disable=useless-import-alias  # explicit re-export
from .figure import get_polar_figure, make_figure
from .markerstick import (
    BokehColorMap,
    BokehMarkerSticks,
    add_markerstick,
    add_markersticks,
    make_colormap,
    save,
)

__all__ = [  # noqa: RUF022 (kept in workflow order)
    'make_figure',
    'add_markersticks',
    'add_markerstick',
    'make_colormap',
    'save',
    'get_polar_figure',
    'BokehColorMap',
    'BokehMarkerSticks',
    'taylor',
]
