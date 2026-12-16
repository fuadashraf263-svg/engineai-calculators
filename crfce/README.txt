CRFCE   /   THREE ELECTRIC MACHINE CONCEPTS
EngineAI Studio   |   16 December 2026

Extract the entire ZIP before opening index.html. The embedded 3D viewer
uses WebGL. If it is unavailable, use the still views and section drawings.
All links are local. The STEP files open in a compatible CAD viewer.
A site copy may also offer the ZIP download.

A, B and C are separate concepts. They share no qualified shaft rating.
Each target, operating point and thermal load is a proposed design input
or a sensitivity case. RF performance, usable power, thermal capacity,
stress limits and manufacturability have not been established.

What to explore
  A   Check the cooling headroom under two readings of the coil load.
  B   Compare 30 and 42.43 kPa on the same active dimensions.
  C   Use the speed slider to separate peak torque from maximum speed.
      The shaft workflow stopped on the key length. That refusal stands.

Files
  CAD             Baseline layouts, matching sections, nominal dimensions
                  and geometric checks. B's unlocated former is separate.
  Parametric      Three longer layouts drawn from assumed dimensions.
  inputs          Inputs for the 16 numerical cases.
  receipts        Numerical extracts, grouped by case. These files show
                  the calculations and limits without operational records.
  drivetrain      Illustrative shafts, bearings and a separate key study.
  assumptions.txt Design basis, input conventions and open questions.
  fonts           Licenses for the embedded Inter and IBM Plex Mono fonts.

Run python verify_results.py with Python 3.9 or later. It reads local data,
recomputes the 38 equation outputs and 12 machine metric sets, checks four
bearing examples and compares six STEP checksums and inventory totals.
The geometry reports describe checks performed while creating the models.
The Python script does not repeat CAD imports or evaluate hardware safety.

The machine cases used EngineAI Studio calculations. The 3D layouts were
prepared separately using CAD software. This is an edited educational
comparison, unsuitable for fabrication, operation or safety decisions.
