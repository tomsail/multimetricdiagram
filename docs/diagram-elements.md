# Explanation of Diagram Elements

![Definitions figure: (a) an example model and observation time series, (b) the corresponding metrics, and (c) the resulting markerstick (orange); the Pythagorean triangle (blue) relating RMSD/SDQ (total), MB/SDQ (bias) and URMSD/SDQ (pattern); and green labels marking where amplitude or phase contributions to the pattern difference are dominant.](definitions_mmd.png)

*Definitions figure: (a) an example model and observation time series, (b) the corresponding metrics, and (c) the resulting markerstick (orange); the Pythagorean triangle (blue) relating RMSD/SDQ (total), MB/SDQ (bias) and URMSD/SDQ (pattern); and green labels marking where amplitude or phase contributions to the pattern difference are dominant.*

## Markersticks: Total, Bias, and Pattern Differences

* **Markerstick**: each model-observation comparison is shown as a single markerstick — a marker symbol with a 'stick', which is a line tangential to the circular gridline through the marker location, emanating from the marker.
    * **Perfect agreement**: corresponds to a zero-length stick with the marker positioned at the origin, indicated by the star.

* **Total difference (`RMSD/SDQ`)**: indicated by the distance of the tip (stick-end, opposite the marker) from the origin.
    * `RMSD` is the Root-Mean-Square Difference normalized by `SDQ`, the Standard Deviations in Quadrature (Model Standard Deviation `MSD` and Observation Standard Deviation `OSD`, in quadrature).
    * Standard deviations are defined in the standard ways for scalars (square root of summed squared anomalies relative to mean, normalized by the number of values `n`) and vectors (square root of summed squared vector anomalies relative to mean, normalized by `n`).

* **Bias component (`MB/SDQ`)**: indicated by the length of the stick (distance between marker and stick-end), i.e., Mean Bias normalized by `SDQ`.
    * **Sign convention**: positive/negative for stick emanating from the marker in the clockwise/counterclockwise direction.
    * **Vectors**: `MB` is the magnitude of the difference between the mean model vector and the mean observed vector — positive when that difference has a component along the mean observed vector, and negative when it has a component opposite to it (positive for the edge case of the difference vector perpendicular to the mean observation vector).

* **Pattern difference (`URMSD/SDQ`)**: indicated by the distance of the marker from the origin (unbiased RMSD normalized by `SDQ`), which by definition has maximum value `sqrt(2)`.

* **Pythagorean relationship ("total = bias + pattern")**:
    * Embodied by the right-angle triangle formed by (1) the hypotenuse from the origin to the stick-end (`RMSD/SDQ`), (2) the distance from the origin to the marker (`URMSD/SDQ`), and (3) the length of the stick (`MB/SDQ`):
      `(RMSD/SDQ)^2 = (URMSD/SDQ)^2 + (MB/SDQ)^2`.
    * Presents the relative proportions of `RMSD/SDQ`, `URMSD/SDQ`, and `MB/SDQ` — and equivalently the relative proportions of the un-normalized `RMSD`, `URMSD`, and `MB`.

## Amplitude (MSD/OSD, VS) and Phase (CC)

* **Amplitude contribution (`MSD/OSD` and `VS`)**: indicated by the position of the marker relative to the grayscale shading (see grayscale bar key below the bottom of the polar plot).
    * The vertical axis of the plot is where `MSD = OSD` (perfect amplitude agreement).
    * `MSD/OSD` changes asymmetrically with distance from the vertical axis, increasing to the right and decreasing to the left.
    * Variance Similarity `VS = 2·MSD·OSD/(MSD² + OSD²) = MSD·OSD/(0.5·SDQ²)` (range `0` to `1`) is also `1` on the vertical axis and decreases symmetrically rightward and leftward.
    * One-to-one relationship between `VS` and `MSD/OSD`: `VS = 2·(MSD/OSD) / [(MSD/OSD)² + 1]`.

* **Phase contribution (`CC`)**: indicated by the position of the marker relative to the white contours (range `1` to `-1`).
    * **Scalars**: Pearson correlation coefficient `CC`.
    * **Vectors**: vector correlation coefficient based on the dot product of the vector anomalies.
    * **Contour layout**: `CC` is `1` at the origin and along the radial boundaries at `theta = -45` and `-135 deg` inside the unit circle, and `-1` along those boundaries outside it (where `theta` is defined positive counter-clockwise from the rightward direction); `CC` is positive (dotted and solid white contours) inside the unit circle, zero at the unit circle, and negative (dashed white contours) outside the unit circle.

* **Pattern decomposition**:
    * The location of the marker relative to the gray shading and white `CC` contours embodies the definitional relationship `(URMSD/SDQ)^2 = 1 - VS*CC`.
    * Two contributions increase `URMSD/SDQ`: (a) the extent to which `VS` is less than `1` (amplitude), and (b) the extent to which `CC` is less than `1` (phase).

## Dominant Contributor Sectors

* **Equal contributions**: a marker located on the dotted black radial grid lines (at `67.5 degrees` leftward and rightward from the vertically upward axis) indicates equal contributions to `URMSD/SDQ`, per `(URMSD/SDQ)^2 = 1 - VS*CC`, by (a) the extent to which `VS` is less than `1` (amplitude) and (b) the extent to which `CC` is less than `1` (phase).
    * **Amplitude-dominant**: a marker located outside that sector indicates the main contributor to `URMSD/SDQ` is the extent to which `VS` is less than `1` (amplitude).
    * **Phase-dominant**: a marker located in the upper central sector between the two dotted black radial grid lines indicates the main contributor to `URMSD/SDQ` is the extent to which `CC` is less than `1` (phase).
