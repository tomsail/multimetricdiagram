# Bokeh Ex 5: Interactive counterpart to Ex 6; Taylor diagram (multimetricdiagram.bokeh.taylor)
# with both patternonly=True (markers only, no bias sticks) and patternonly=False (with bias
# sticks). Hovering shows station metrics and contour values (CC, MSD/OSD, RMSD/OSD).

"""Interactive Bokeh Ex 5 (Taylor diagram), with synthetic data (example_data.py)."""

from example_data import TempSurfaceMod, TempSurfaceObs, stnslist

from multimetricdiagram.bokeh import taylor

for patternonly in (True, False):
    metrics = [
        taylor.calculate_metrics(mod, obs, patternonly=patternonly)
        for mod, obs in zip(TempSurfaceMod, TempSurfaceObs)
    ]
    title = (
        'Taylor Diagram — Pattern Only'
        if patternonly
        else 'Taylor Diagram — With Bias Sticks'
    )
    fig = taylor.make_figure(metrics=metrics, patternonly=patternonly, title=title)
    taylor.add_markersticks(
        fig, metrics, labels=stnslist, group='Near-Surface Temperature'
    )
    out = 'example_bokeh5_patternonly.html' if patternonly else 'example_bokeh5.html'
    taylor.save(fig, out, title=title)
