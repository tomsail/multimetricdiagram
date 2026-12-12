# Bokeh Ex 4: Color markersticks by an additional variable (station bottom depth) using a
# shared colormap and right-hand colorbar across two groups (surface circles, bottom squares);
# legend icons stay neutral so shape encodes group and color encodes depth.

"""Interactive Bokeh Ex 4 (color-by-variable), with synthetic data (example_data.py)."""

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

fig = mmd_bokeh.make_figure(title='Temperature Colored by Station Depth')
cmap = mmd_bokeh.make_colormap(min(depth), max(depth), palette='rainbow4', label='Depth [m]')
mmd_bokeh.add_markersticks(
    fig,
    surface,
    labels=stnslist,
    group='Near-Surface Temperature',
    style={'marker': 'o'},
    color_by=depth,
    colormap=cmap,
)
mmd_bokeh.add_markersticks(
    fig,
    bottom,
    labels=stnslist,
    group='Near-Bottom Temperature',
    style={'marker': 's'},
    color_by=depth,
    colormap=cmap,
)
mmd_bokeh.save(fig, 'example_bokeh4.html', title='Multimetric Diagram - Ex 4')
