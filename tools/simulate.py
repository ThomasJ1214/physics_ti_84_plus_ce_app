"""Tiny interpreter for the subset of TI-BASIC used in src/FORCES.txt.

It exists only to test the program's math and screen layout on a computer.
It also checks TI-84 Plus CE limits: 10 rows x 26 columns on the home screen,
and no Goto from inside an If/Then block (that leaks memory on the calculator).
"""
import math
import re
import sys

ROWS, COLS = 10, 26


class TIError(Exception):
    pass


def to_python(expr):
    e = expr.strip()
    e = e.replace("θ", "TH").replace("~", "-")
    e = e.replace("tan⁻¹(", "atan_(").replace("√(", "sqrt(")
    e = e.replace("²", "**2").replace("^", "**")
    e = re.sub(r"(\b[0-9.]+|\b[A-Z]{1,2}\b|\))°", r"(\1*DEG)", e)
    e = e.replace("≤", "<=").replace("≥", ">=").replace("≠", "!=")
    e = re.sub(r"(?<![<>!=])=(?!=)", "==", e)
    return e


class Calc:
    def __init__(self, source, inputs, radian_mode=True):
        self.lines = [l for l in source.splitlines()]
        self.inputs = list(inputs)
        self.vars = {c: 0.0 for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
        self.vars["TH"] = 0.0
        self.radian = radian_mode
        self.screens = []  # list of finished screens (list of row strings)
        self.screen = [" " * COLS for _ in range(ROWS)]
        self.cursor = 0
        self.labels = {}
        self.blocks = {}
        self.warnings = []
        self._scan()

    # ---------- static checks ----------
    def _scan(self):
        stack = []
        for i, line in enumerate(self.lines):
            s = line.strip()
            if s.startswith("Lbl "):
                self.labels[s[4:]] = i
            if s == "Then":
                stack.append({"then": i, "else": None})
            elif s == "Else":
                stack[-1]["else"] = i
            elif s == "End":
                b = stack.pop()
                b["end"] = i
                self.blocks[b["then"]] = b
                if b["else"] is not None:
                    self.blocks[b["else"]] = b
            elif s.startswith("Goto ") and stack:
                self.warnings.append(f"line {i+1}: Goto inside If/Then block")
            for txt in re.findall(r'"([^"]*)"', s):
                if len(txt) > COLS:
                    self.warnings.append(f"line {i+1}: string longer than {COLS}: {txt!r}")
        if stack:
            raise TIError("unclosed Then block")

    # ---------- evaluation ----------
    def ev(self, expr):
        deg = math.pi / 180 if self.radian else 1.0
        trig_scale = 1.0 if self.radian else math.pi / 180
        env = dict(self.vars)
        env.update(
            DEG=deg,
            cos=lambda x: math.cos(x * trig_scale),
            sin=lambda x: math.sin(x * trig_scale),
            atan_=lambda x: math.atan(x) / trig_scale,
            sqrt=math.sqrt,
            abs=abs,
            round=lambda x, n=9: round(x, int(n)),
        )
        try:
            # eval is safe here: it only ever runs expressions from our own
            # program source (src/FORCES.txt), never user or network input.
            v = eval(to_python(expr), {"__builtins__": {}}, env)
        except ZeroDivisionError:
            raise TIError("ERR:DIVIDE BY 0")
        except Exception as ex:
            raise TIError(f"ERR:SYNTAX in {expr!r}: {ex}")
        if isinstance(v, bool):
            v = 1.0 if v else 0.0
        return v

    @staticmethod
    def fmt(v):
        if isinstance(v, str):
            return v
        if abs(v - round(v)) < 1e-12 and abs(v) < 1e10:
            return str(int(round(v)))
        s = f"{v:.10g}"
        return s.replace("e", "E")

    def split_args(self, s):
        out, depth, cur, inq = [], 0, "", False
        for ch in s:
            if ch == '"':
                inq = not inq
            if not inq and ch == "(":
                depth += 1
            if not inq and ch == ")":
                depth -= 1
            if ch == "," and depth == 0 and not inq:
                out.append(cur)
                cur = ""
            else:
                cur += ch
        out.append(cur)
        return out

    def value(self, a):
        a = a.strip()
        if a.startswith('"'):
            return a.strip('"')
        return self.ev(a)

    # ---------- screen ----------
    def write(self, row, col, text):
        if not (1 <= row <= ROWS and 1 <= col <= COLS):
            raise TIError(f"ERR:DOMAIN Output({row},{col})")
        r, c = row - 1, col - 1
        for ch in text:
            if r >= ROWS:
                break
            line = self.screen[r]
            self.screen[r] = line[:c] + ch + line[c + 1:]
            c += 1
            if c >= COLS:
                c, r = 0, r + 1
        if len(text) + col - 1 > COLS:
            self.warnings.append(f"Output wraps at row {row}: {text!r}")

    def disp(self, text, right=False):
        if self.cursor >= ROWS:
            self.screen = self.screen[1:] + [" " * COLS]
            self.cursor = ROWS - 1
        text = text[:COLS]
        line = text.rjust(COLS) if right else text.ljust(COLS)
        self.screen[self.cursor] = line
        self.cursor += 1

    def clr(self):
        if any(l.strip() for l in self.screen) and self.screen not in self.screens[-1:]:
            self.screens.append(self.screen)
        self.screen = [" " * COLS for _ in range(ROWS)]
        self.cursor = 0

    def next_input(self):
        if not self.inputs:
            raise TIError("ran out of scripted inputs")
        return self.inputs.pop(0)

    # ---------- run ----------
    def run(self, max_steps=100000):
        pc, steps = 0, 0
        while pc < len(self.lines):
            steps += 1
            if steps > max_steps:
                raise TIError("too many steps")
            s = self.lines[pc].strip()
            pc += 1
            if not s or s.startswith("Lbl "):
                continue
            if s.startswith("If "):
                cond = self.ev(s[3:])
                nxt = self.lines[pc].strip()
                if nxt == "Then":
                    if cond:
                        pc += 1
                    else:
                        b = self.blocks[pc]
                        pc = (b["else"] if b["else"] is not None else b["end"]) + 1
                elif not cond:
                    pc += 1
                continue
            if s == "Then":
                continue
            if s == "Else":
                pc = self.blocks[pc - 1]["end"] + 1
                continue
            if s == "End":
                continue
            if s.startswith("Goto "):
                pc = self.labels[s[5:]]
                continue
            if s.startswith("Menu("):
                args = self.split_args(s[5:-1])
                opts = [(args[i].strip('"'), args[i + 1]) for i in range(1, len(args), 2)]
                if len(opts) > 7:
                    raise TIError("Menu has more than 7 options")
                choice = self.next_input()
                self.clr()
                pc = self.labels[opts[int(choice) - 1][1]]
                continue
            if s == "ClrHome":
                self.clr()
                continue
            if s == "Pause":
                self.screens.append(list(self.screen))
                continue
            if s == "Stop":
                self.clr()
                return
            if s.startswith("Disp "):
                for a in self.split_args(s[5:]):
                    v = self.value(a)
                    self.disp(self.fmt(v), right=not isinstance(v, str))
                continue
            if s.startswith("Input "):
                prompt, var = self.split_args(s[6:])
                val = self.next_input()
                self.disp(prompt.strip('"') + str(val))
                self.vars[var.strip().replace("θ", "TH")] = float(val)
                continue
            if s.startswith("Output("):
                r, c, a = self.split_args(s[7:-1])
                self.write(int(self.ev(r)), int(self.ev(c)), self.fmt(self.value(a)))
                continue
            if "→" in s:
                expr, var = s.rsplit("→", 1)
                self.vars[var.strip().replace("θ", "TH")] = self.ev(expr)
                continue
            raise TIError(f"unknown statement: {s!r}")
        self.clr()


def run_file(path, inputs, radian_mode=True):
    with open(path, encoding="utf-8") as f:
        calc = Calc(f.read(), inputs, radian_mode)
    calc.run()
    return calc


if __name__ == "__main__":
    # usage: python tools/simulate.py src/FORCES.txt 1 15 75 20 0 .33 7
    c = run_file(sys.argv[1], sys.argv[2:])
    for scr in c.screens:
        print("+" + "-" * COLS + "+")
        for line in scr:
            print("|" + line + "|")
    print("+" + "-" * COLS + "+")
    for w in c.warnings:
        print("WARNING:", w)
