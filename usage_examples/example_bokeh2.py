# Bokeh Ex 2: Interactive counterpart to Ex 4; near-surface and near-bottom temperature
# superposed on one diagram with custom styles, extra hover metadata (depth), and click-to-hide
# legend entries above the diagram.

"""Interactive Bokeh Ex 2, with synthetic data (example_data.py)."""

from example_data import (
    TempBottomMod,
    TempBottomObs,
    TempSurfaceMod,
    TempSurfaceObs,
    depth,
    stnslist,
)

import multimetricdiagram as mmd
from multimetricdiagram import bokeh as mmd_bokeh

surface = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)]
bottom = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempBottomMod, TempBottomObs)]

fig = mmd_bokeh.make_figure(title='Near-Surface and Near-Bottom Temperature')
mmd_bokeh.add_markersticks(
    fig, surface, labels=stnslist, group='Near-Surface Temperature'
)
mmd_bokeh.add_markersticks(
    fig,
    bottom,
    labels=stnslist,
    group='Near-Bottom Temperature',
    style={'marker': 's', 'color': 'b'},
    hover_data={'Depth [m]': depth},
)
mmd_bokeh.save(fig, 'example_bokeh2.html', title='Multimetric Diagram - Ex 2')
