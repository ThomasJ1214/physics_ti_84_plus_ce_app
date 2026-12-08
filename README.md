# FORCES: a Newton's-laws solver for the TI-84 Plus CE

A TI-BASIC program (no Python needed) that solves the friction, pulley and
connected-block problems from a forces unit, and shows each step
(FG, FN, FX, FY, friction, net force, acceleration, tension) so you can copy the work.

## Put it on your calculator

1. Download **[`bin/FORCES.8xp`](bin/FORCES.8xp)**.
2. Install **TI Connect CE** (free from education.ti.com) and plug in the calculator with its USB cable.
3. Drag `FORCES.8xp` onto the calculator in TI Connect CE (or use *Actions → Send to Calculators*).
4. On the calculator press `prgm`, choose **FORCES**, then press `enter` twice to run it.

To quit, choose **QUIT** in the menu. Press `on` at any time to stop the program.

## What it solves

Main menu:

| Option | Use it for | You enter |
|---|---|---|
| 1 BLOCK+FRICTION | One box pulled or pushed, with the force horizontal or at an angle. It checks static friction (does it move? what is the smallest force that starts it?) and then gives the acceleration with kinetic friction. | mass, force, angle (0 = horizontal, negative = pushing down), μs, μk (0 if not given) |
| 2 BLOCKS LINKED | Two blocks tied by a string or pushed while touching, on a table with or without friction. Gives a and the tension or contact force, and the contact force if the push were on the other block. | M1 = block the force acts on, M2 = the other block, force, μk |
| TABLE+HANGING | One block on a table tied over a pulley to a hanging block. Gives a, T and the Newton's 2nd law equation for each block. | table mass, hanging mass, μk |
| FIND MUK TBL+HNG | Same setup, but the acceleration is given and you need μk. | table mass, hanging mass, a |
| ATWOOD 2 HANGING | Two masses hanging over one pulley. | both masses |

`MORE TOOLS` menu:

| Option | Use it for |
|---|---|
| JUST STARTS MOVE | A force just big enough to start the object, then it slides: a = g(μs − μk) |
| FIND MUK 1 BLOCK | One block with a known force and acceleration: find μk |
| INCLINE+FRICTION | A block on a ramp: does it slide, and its acceleration |
| SET G VALUE | Change g from 9.8 to 9.81 or 10 (resets to 9.8 each time the program starts) |
| HELP | Units and abbreviations |

Enter **kg, N, m/s² and degrees**. Convert grams first (400 g = .4 kg).
The program works in either Degree or Radian mode and does not change your settings.

Abbreviations on screen: MUS = μs, MUK = μk, FN = normal force, FK = kinetic friction,
FS = static friction, FG = weight, T = tension, FC = contact force.

## Worked examples (from the worksheets)

| Problem | Menu choice and inputs | Answer |
|---|---|---|
| 15.0 kg box, 75.0 N at 20°, μk = 0.330 | 1 BLOCK: 15, 75, 20, 0, .33 | FN = 121.35 N, FK = 40.05 N, **a = 2.03 m/s²** |
| 400 g and 600 g blocks on a string, 3.5 N on the 600 g block | 2 BLOCKS: .6, .4, 3.5, 0 | **a = 3.5 m/s²**, **T = 1.4 N** |
| 25 kg crate, μs = 0.5, 50 N push | 1 BLOCK: 25, 50, 0, .5, .4 | does not move; needs more than **122.5 N** |
| Same crate, μk = 0.4, 150 N pull | 1 BLOCK: 25, 150, 0, .5, .4 | **a = 2.08 m/s²** |
| 24 kg on a table, 13 kg hanging, frictionless | TABLE+HANGING: 24, 13, 0 | **a = 3.44 m/s²**, **T = 82.6 N** |
| A = 3 kg on a table, B = 2 kg hanging, a = 2.0 m/s² | FIND MUK TBL+HNG: 3, 2, 2 | FK = 9.6 N, **μk = 0.327** |
| Book, μs = 0.60, μk = 0.20, force just starts it | MORE → JUST STARTS MOVE: .6, .2, 0 | **a = 3.92 m/s²** |
| 75 kg and 110 kg crates touching, 730 N on the 75 kg crate | 2 BLOCKS: 75, 110, 730, 0 | **a = 3.95 m/s²**, **FC = 434 N** (296 N if the push is on the 110 kg crate) |
| Same, μk = 0.15 | 2 BLOCKS: 75, 110, 730, .15 | **a = 2.48 m/s²**, FC = 434 N |

## For developers

- `src/FORCES.txt`: the program source, in plain text.
- `tools/build.py`: turns the source into `bin/FORCES.8xp` (`pip install tivars`, then `python3 tools/build.py`).
- `tools/simulate.py`: a small interpreter for the TI-BASIC used here. It also checks
  the 26 × 10 screen limits.
- `tests/test_forces.py`: runs every worksheet problem above through the simulator (`python3 tests/test_forces.py`).
