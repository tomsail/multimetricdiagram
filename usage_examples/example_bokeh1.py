# Bokeh Ex 1: Interactive counterpart to Ex 1/Ex 2; one group of model-observation pairs
# (near-surface temperature), with hover tooltips showing station ID and all metrics.

"""Interactive Bokeh Ex 1, with synthetic data (example_data.py)."""

from example_data import TempSurfaceMod, TempSurfaceObs, stnslist

import multimetricdiagram as mmd
from multimetricdiagram import bokeh as mmd_bokeh

metrics = [mmd.calculate_metrics(mod, obs) for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)]
fig = mmd_bokeh.make_figure(title='Near-Surface Temperature')
mmd_bokeh.add_markersticks(
    fig, metrics, labels=stnslist, group='Near-Surface Temperature'
)
mmd_bokeh.save(fig, 'example_bokeh1.html', title='Multimetric Diagram - Ex 1')
