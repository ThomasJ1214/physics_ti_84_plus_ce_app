"""Run the TI-BASIC program in the simulator against the worksheet problems.

Usage: python3 tests/test_forces.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from simulate import run_file  # noqa: E402

SRC = os.path.join(HERE, "..", "src", "FORCES.txt")
QUIT = ["7"]  # main menu option 7 = QUIT


def value(calc, label):
    """Find the number printed right after `label` on any screen."""
    for scr in calc.screens:
        for row in scr:
            if label in row:
                rest = row.split(label, 1)[1]
                m = re.match(r"\s*(-?[0-9.]+(E-?[0-9]+)?)(?=\s|$)", rest)
                if m:
                    return float(m.group(1))
    raise AssertionError(f"{label!r} not found:\n" + dump(calc))


def text(calc):
    return "\n".join("\n".join(s) for s in calc.screens)


def dump(calc):
    return "\n\n".join("\n".join(s) for s in calc.screens)


def close(a, b, tol=0.01):
    assert abs(a - b) <= tol, f"{a} != {b}"


CASES = []


def case(fn):
    CASES.append(fn)
    return fn


@case
def angled_pull_with_kinetic_friction():
    # 15.0 kg box, 75.0 N at 20 deg, muk 0.330
    c = run_file(SRC, ["1", 15, 75, 20, 0, 0.33] + QUIT)
    close(value(c, "FN=FG-FY="), 121.35)
    close(value(c, "FK=MUK*FN="), 40.05)
    close(value(c, "A=FNET/M="), 2.03)
    return c


@case
def two_blocks_string_frictionless():
    # m1=400 g, m2=600 g, F=3.5 N on m2  -> enter block F acts on first
    c = run_file(SRC, ["2", 0.6, 0.4, 3.5, 0] + QUIT)
    close(value(c, "A=(F-FK)/MTOT="), 3.5)
    close(value(c, "T OR FC="), 1.4)
    return c


@case
def crate_static_check_50N():
    # 25 kg, mus .5, 50 N horizontal -> does not move, need > 122.5 N
    c = run_file(SRC, ["1", 25, 50, 0, 0.5, 0.4] + QUIT)
    assert "DOES NOT MOVE" in text(c)
    close(value(c, "FSMAX=MUS*FN="), 122.5)
    close(value(c, "MIN F TO START="), 122.5)
    return c


@case
def crate_moving_150N():
    c = run_file(SRC, ["1", 25, 150, 0, 0.5, 0.4] + QUIT)
    assert "IT MOVES" in text(c)
    close(value(c, "FK=MUK*FN="), 98)
    close(value(c, "A=FNET/M="), 2.08)
    return c


@case
def table_and_hanging_frictionless():
    # m1 = 24 kg on table, m2 = 13 kg hanging
    c = run_file(SRC, ["3", 24, 13, 0] + QUIT)
    close(value(c, "A="), 3.44)
    close(value(c, "T=M2(G-A)="), 82.64)
    return c


@case
def find_muk_table_and_hanging():
    # mA = 3 kg, mB = 2 kg, a = 2.0 m/s^2
    c = run_file(SRC, ["4", 3, 2, 2] + QUIT)
    close(value(c, "FK=T-M1*A="), 9.6)
    close(value(c, "MUK=FK/FN="), 0.3265, 0.0001)
    return c


@case
def book_just_starts_moving():
    # mus .60, muk .20 -> a = g(mus-muk) = 3.92
    c = run_file(SRC, ["6", "1", 0.6, 0.2, 0] + QUIT)
    close(value(c, "A=G(MUS-MUK)="), 3.92)
    return c


@case
def crates_in_contact_no_friction():
    # 730 N on the 75 kg crate, 110 kg crate in front
    c = run_file(SRC, ["2", 75, 110, 730, 0] + QUIT)
    close(value(c, "A=(F-FK)/MTOT="), 3.946)
    close(value(c, "T OR FC="), 434.05)
    close(value(c, "FC=M1(A+MUK*G)="), 295.95)  # force on 110 kg crate instead
    return c


@case
def crates_in_contact_with_friction():
    c = run_file(SRC, ["2", 75, 110, 730, 0.15] + QUIT)
    close(value(c, "A=(F-FK)/MTOT="), 2.476)
    close(value(c, "T OR FC="), 434.05)
    return c


@case
def atwood():
    c = run_file(SRC, ["5", 2, 3] + QUIT)
    close(value(c, "A="), 1.96)
    close(value(c, "T="), 23.52)
    assert "M2 GOES DOWN" in text(c)
    return c


@case
def find_muk_one_block():
    # 10 kg pulled by 50 N horizontally, a = 2 -> fk = 30, muk = 30/98
    c = run_file(SRC, ["6", "2", 10, 50, 0, 2] + QUIT)
    close(value(c, "MUK=FK/FN="), 0.3061, 0.0001)
    return c


@case
def incline():
    # 5 kg, 30 deg ramp, mus .3, muk .2 -> slides, a = g(sin30 - .2cos30)
    c = run_file(SRC, ["6", "3", 5, 30, 0.3, 0.2] + QUIT)
    assert "IT SLIDES DOWN" in text(c)
    t = text(c)
    assert "  24.5 " in t  # FG parallel = 5*9.8*sin(30)
    assert "  16.6992" in t  # slip angle = tan^-1(.3) in degrees
    assert "  3.2026" in t  # a = g(sin30 - .2*cos30)
    return c


@case
def incline_stays():
    c = run_file(SRC, ["6", "3", 5, 10, 0.3, 0.2] + QUIT)
    assert "STAYS PUT" in text(c)
    return c


@case
def degree_mode_gives_same_answer():
    c = run_file(SRC, ["1", 15, 75, 20, 0, 0.33] + QUIT, radian_mode=False)
    close(value(c, "A=FNET/M="), 2.03)
    return c


@case
def change_gravity():
    c = run_file(SRC, ["6", "4", 10, "3", 24, 13, 0] + QUIT)
    close(value(c, "A="), 130 / 37)
    return c


@case
def lifts_off():
    c = run_file(SRC, ["1", 1, 50, 60, 0, 0.2] + QUIT)
    assert "LIFTS OFF" in text(c)
    return c


if __name__ == "__main__":
    failed = 0
    for fn in CASES:
        try:
            calc = fn()
            if calc.warnings:
                raise AssertionError("; ".join(calc.warnings))
            print("PASS", fn.__name__)
        except Exception as ex:  # noqa: BLE001
            failed += 1
            print("FAIL", fn.__name__, "-", ex)
    print(f"{len(CASES) - failed}/{len(CASES)} passed")
    sys.exit(1 if failed else 0)
