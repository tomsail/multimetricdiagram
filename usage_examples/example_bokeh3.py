# Bokeh Ex 3: Interactive counterpart to Ex 5; crowded vector inputs (near-surface current)
# where zoom and hover tooltips identify each markerstick without label placement.

"""Interactive Bokeh Ex 3, with synthetic data (example_data.py)."""

from example_data import CurrentSurfaceMod, CurrentSurfaceObs, stnslist

import multimetricdiagram as mmd
from multimetricdiagram import bokeh as mmd_bokeh

metrics = [
    mmd.calculate_metrics(mod, obs) for mod, obs in zip(CurrentSurfaceMod, CurrentSurfaceObs)
]
fig = mmd_bokeh.make_figure(title='Near-Surface Current')
mmd_bokeh.add_markersticks(
    fig,
    metrics,
    labels=stnslist,
    group='Near-Surface Current',
    style={'marker': '^', 'color': 'r'},
)
mmd_bokeh.save(fig, 'example_bokeh3.html', title='Multimetric Diagram - Ex 3')
