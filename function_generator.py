"""
Dual-channel function generator with an oscilloscope display.
Python port of the browser simulation (Tkinter only, no extra packages).

Run:  python function_generator.py
Use:  drag around a knob to turn it, scroll the mouse wheel or use arrow keys
      (Shift = x10), and type into a value box then press Enter.
"""
import math
import re
import time
import tkinter as tk

# ---------- palette ----------
BG, FACE, EDGE = "#111619", "#222a30", "#354047"
INK, MUTED, VALUE = "#e4e9e8", "#8c999d", "#f08a86"
SCREEN, GRID = "#11191d", "#2a3438"
BTN, BTN_SEL = "#171e23", "#492829"
CH_COLORS = ["#ef5350", "#ff9b91"]

# ---------- parameter ranges (fixed: former MODE 2) ----------
RANGES = {
    "freq":    (1, 3000, 1),
    "amp":     (0.1, 20, 0.1),
    "offset":  (-10, 10, 0.1),
    "time":    (0.2, 50, 0.1),
    "trigger": (-5, 5, 0.1),
}
WAVES = [("Sine", "sine"), ("Square", "square"), ("Triangle", "triangle"), ("Saw", "sawtooth")]


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def wave(kind, t):
    x = t % 1.0
    if kind == "square":
        return 1 if x < 0.5 else -1
    if kind == "triangle":
        return 1 - 4 * abs(x - 0.5)
    if kind == "sawtooth":
        return 2 * x - 1
    return math.sin(2 * math.pi * x)


def fmt(param, v):
    if param == "freq":
        return f"{round(v)} Hz"
    if param == "time":
        return f"{v:.1f} ms"
    return f"{v:.1f} V"


class Knob(tk.Canvas):
    """Round dial: drag in a circle, mouse wheel, or arrow keys."""

    def __init__(self, parent, size, param, getter, setter):
        super().__init__(parent, width=size, height=size, bg=FACE,
                         highlightthickness=0, takefocus=True, cursor="hand2")
        self.size, self.param, self.getter, self.setter = size, param, getter, setter
        self.lo, self.hi, self.step = RANGES[param]
        self.raw = None
        self.last_angle = 0.0
        self.bind("<ButtonPress-1>", self._down)
        self.bind("<B1-Motion>", self._move)
        self.bind("<ButtonRelease-1>", self._up)
        self.bind("<MouseWheel>", lambda e: self._nudge(1 if e.delta > 0 else -1, e.state & 1))
        self.bind("<Button-4>", lambda e: self._nudge(1, e.state & 1))
        self.bind("<Button-5>", lambda e: self._nudge(-1, e.state & 1))
        for key, d in (("Up", 1), ("Right", 1), ("Down", -1), ("Left", -1)):
            self.bind(f"<{key}>", lambda e, d=d: self._nudge(d, e.state & 1))
        self.draw()

    def _angle(self, e):
        c = self.size / 2
        return math.degrees(math.atan2(e.y - c, e.x - c))

    def _down(self, e):
        self.focus_set()
        self.raw = self.getter()
        self.last_angle = self._angle(e)
        self.draw(active=True)

    def _move(self, e):
        if self.raw is None:
            return
        a = self._angle(e)
        d = a - self.last_angle
        while d > 180:
            d -= 360
        while d < -180:
            d += 360
        self.last_angle = a
        # keep an unrounded value while dragging so small movements are not lost
        self.raw = clamp(self.raw + d * (self.hi - self.lo) / 270, self.lo, self.hi)
        self.setter(self.raw)

    def _up(self, _e):
        self.raw = None
        self.draw()

    def _nudge(self, direction, shift):
        self.setter(self.getter() + direction * self.step * (10 if shift else 1))

    def draw(self, active=False):
        self.delete("all")
        s, c = self.size, self.size / 2
        r = c - 4
        ring = "#d45d5a" if active else "#68747a"
        self.create_oval(c - r, c - r, c + r, c + r, fill="#303a40", outline=ring, width=2 if active else 1)
        self.create_oval(c - r + 8, c - r + 8, c + r - 8, c + r - 8, fill="#262f35", outline="#2f3a40")
        lo, hi = self.lo, self.hi
        ratio = (self.getter() - lo) / (hi - lo)
        ang = math.radians(-135 + ratio * 270)
        x2, y2 = c + (r - 6) * math.sin(ang), c - (r - 6) * math.cos(ang)
        x1, y1 = c + (r * 0.35) * math.sin(ang), c - (r * 0.35) * math.cos(ang)
        self.create_line(x1, y1, x2, y2, fill="#e6ece7", width=3, capstyle="round")


class App:
    def __init__(self, root):
        self.root = root
        root.title("Function Generator - Dr Saed Soliman")
        root.configure(bg=BG)
        root.minsize(1100, 700)

        self.running = True
        self.single = False
        self.phase = 0.0
        self.last_t = time.perf_counter() * 1000
        self.time_div = 5.0
        self.trigger = 0.0
        self.ch = [
            {"enabled": tk.BooleanVar(value=True), "wave": "sine", "freq": 50.0, "amp": 2.0, "offset": 0.0},
            {"enabled": tk.BooleanVar(value=True), "wave": "sine", "freq": 25.0, "amp": 1.5, "offset": 0.0},
        ]
        self.knobs = []       # (knob)
        self.entries = {}     # key -> (StringVar, Entry)
        self.wave_btns = [{}, {}]

        self._build()
        self.refresh()
        self._tick()

    # ---------- state access ----------
    def get(self, ci, p):
        if p == "time":
            return self.time_div
        if p == "trigger":
            return self.trigger
        return self.ch[ci][p]

    def set(self, ci, p, v):
        lo, hi, step = RANGES[p]
        v = clamp(round(v / step) * step, lo, hi)
        if p == "time":
            self.time_div = v
        elif p == "trigger":
            self.trigger = v
        else:
            self.ch[ci][p] = v
        self.refresh()

    # ---------- UI ----------
    def _build(self):
        root = self.root
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x", padx=18, pady=(14, 6))
        tk.Label(top, text="FUNCTION GENERATOR", bg=BG, fg=INK, font=("Arial", 14, "bold")).pack(side="left")
        tk.Label(top, text="  DR SAED SOLIMAN · DUAL CHANNEL", bg=BG, fg=MUTED, font=("Arial", 8)).pack(side="left", pady=(4, 0))
        self.run_lbl = tk.Label(top, text="● RUNNING", bg=BG, fg="#ef5350", font=("Consolas", 9))
        self.run_lbl.pack(side="right")

        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=6)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)

        # scope
        left = tk.Frame(body, bg=FACE, highlightbackground=EDGE, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(left, text="OSCILLOSCOPE DISPLAY", bg=FACE, fg="#b6c0c1", font=("Arial", 9)).pack(anchor="w", padx=12, pady=(10, 4))
        self.scope = tk.Canvas(left, bg=SCREEN, highlightthickness=1, highlightbackground="#43524e")
        self.scope.pack(fill="both", expand=True, padx=12, pady=4)
        ro = tk.Frame(left, bg=FACE)
        ro.pack(fill="x", padx=12, pady=(4, 10))
        self.read = {}
        for key in ("CH1", "CH2", "TIME", "TRIGGER", "MODE"):
            f = tk.Frame(ro, bg=FACE)
            f.pack(side="left", padx=(0, 22))
            tk.Label(f, text=key, bg=FACE, fg=MUTED, font=("Consolas", 8)).pack(side="left")
            lbl = tk.Label(f, text="", bg=FACE, fg="#dce5df", font=("Consolas", 8))
            lbl.pack(side="left", padx=(6, 0))
            self.read[key] = lbl

        # controls
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="ns")
        for ci in range(2):
            self._channel_panel(right, ci)
        self._common_panel(right)

    def _panel(self, parent):
        p = tk.Frame(parent, bg=FACE, highlightbackground=EDGE, highlightthickness=1)
        p.pack(fill="x", pady=(0, 10))
        return p

    def _channel_panel(self, parent, ci):
        p = self._panel(parent)
        head = tk.Frame(p, bg=FACE)
        head.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(head, text="■", bg=FACE, fg=CH_COLORS[ci], font=("Arial", 9)).pack(side="left")
        tk.Label(head, text=f" CHANNEL {ci + 1}", bg=FACE, fg=INK, font=("Arial", 10, "bold")).pack(side="left")
        tk.Checkbutton(head, text="ON", variable=self.ch[ci]["enabled"], bg=FACE, fg=MUTED,
                       selectcolor=BTN, activebackground=FACE, activeforeground=INK,
                       font=("Consolas", 8)).pack(side="right")

        wb = tk.Frame(p, bg=FACE)
        wb.pack(fill="x", padx=12, pady=(0, 8))
        for label, kind in WAVES:
            b = tk.Button(wb, text=label, relief="flat", bd=0, font=("Arial", 8), padx=6, pady=5,
                          command=lambda k=kind, c=ci: self._set_wave(c, k))
            b.pack(side="left", expand=True, fill="x", padx=2)
            self.wave_btns[ci][kind] = b

        row = tk.Frame(p, bg=FACE)
        row.pack(fill="x", padx=12, pady=(0, 10))
        for col, (param, name) in enumerate((("freq", "FREQUENCY"), ("amp", "AMPLITUDE"), ("offset", "DC OFFSET"))):
            row.columnconfigure(col, weight=1)
            self._knob_unit(row, col, name, ci, param, 62)

    def _common_panel(self, parent):
        p = self._panel(parent)
        tk.Label(p, text="HORIZONTAL / TRIGGER", bg=FACE, fg="#b6c0c1", font=("Arial", 9)).pack(anchor="w", padx=12, pady=(10, 4))
        row = tk.Frame(p, bg=FACE)
        row.pack(fill="x", padx=12)
        for col, (param, name) in enumerate((("time", "TIME / DIV"), ("trigger", "TRIGGER LEVEL"))):
            row.columnconfigure(col, weight=1)
            self._knob_unit(row, col, name, 0, param, 56)
        acts = tk.Frame(p, bg=FACE)
        acts.pack(fill="x", padx=12, pady=10)
        self.run_btn = tk.Button(acts, text="II  STOP", bg="#8f3434", fg="#fff", relief="flat",
                                 padx=12, pady=6, command=self._toggle_run)
        self.run_btn.pack(side="left", padx=(0, 6))
        tk.Button(acts, text="RESET", bg="#303b41", fg="#dfe7e5", relief="flat",
                  padx=12, pady=6, command=self._reset).pack(side="left", padx=(0, 6))
        tk.Button(acts, text="SINGLE", bg="#303b41", fg="#dfe7e5", relief="flat",
                  padx=12, pady=6, command=self._single).pack(side="left")

    def _knob_unit(self, parent, col, name, ci, param, size):
        f = tk.Frame(parent, bg=FACE)
        f.grid(row=0, column=col, sticky="n")
        k = Knob(f, size, param, lambda c=ci, p=param: self.get(c, p),
                 lambda v, c=ci, p=param: self.set(c, p, v))
        k.pack()
        self.knobs.append(k)
        tk.Label(f, text=name, bg=FACE, fg="#aab5b6", font=("Arial", 8)).pack()
        var = tk.StringVar()
        e = tk.Entry(f, textvariable=var, width=8, justify="center", bg=FACE, fg=VALUE,
                     insertbackground="#fff", relief="flat", highlightthickness=1,
                     highlightbackground=FACE, highlightcolor="#c65b58", font=("Consolas", 9))
        e.pack(pady=(3, 0))
        e.bind("<Return>", lambda ev, c=ci, p=param, v=var: self._commit(c, p, v, ev.widget))
        e.bind("<FocusOut>", lambda ev, c=ci, p=param, v=var: self._commit(c, p, v, None))
        e.bind("<Escape>", lambda ev: (self.refresh(), self.root.focus_set()))
        self.entries[(ci, param)] = (var, e)

    # ---------- actions ----------
    def _commit(self, ci, p, var, widget):
        raw = re.sub(r"[^\d.+-]", "", var.get().strip())
        try:
            self.set(ci, p, float(raw))
        except ValueError:
            self.refresh()
        if widget is not None:
            self.root.focus_set()

    def _set_wave(self, ci, kind):
        self.ch[ci]["wave"] = kind
        self.refresh()

    def _toggle_run(self):
        self.running = not self.running
        self.single = False
        self._update_run()

    def _single(self):
        self.phase, self.running, self.single = 0.0, True, True
        self._update_run()

    def _reset(self):
        self.phase, self.time_div, self.trigger = 0.0, 5.0, 0.0
        self.single, self.running = False, True
        for c, (f, a) in zip(self.ch, ((50.0, 2.0), (25.0, 1.5))):
            c.update({"wave": "sine", "freq": f, "amp": a, "offset": 0.0})
            c["enabled"].set(True)
        self.refresh()
        self._update_run()

    def _update_run(self):
        self.run_lbl.config(text="● RUNNING" if self.running else "● STOPPED",
                            fg="#ef5350" if self.running else "#6b3a38")
        self.run_btn.config(text="II  STOP" if self.running else "▶  RUN")
        self.read["MODE"].config(text="SINGLE" if self.single else ("CONTINUOUS" if self.running else "HOLD"))

    def refresh(self):
        for (ci, p), (var, e) in self.entries.items():
            if self.root.focus_get() is not e:
                var.set(fmt(p, self.get(ci, p)))
        for k in self.knobs:
            k.draw(active=k.raw is not None)
        for ci in range(2):
            c = self.ch[ci]
            for kind, b in self.wave_btns[ci].items():
                sel = c["wave"] == kind
                b.config(bg=BTN_SEL if sel else BTN, fg="#ffe4e2" if sel else "#aab5b6",
                         activebackground=BTN_SEL, activeforeground="#fff")
            self.read[f"CH{ci + 1}"].config(text=f"{c['amp']:.1f} V / {round(c['freq'])} Hz")
        self.read["TIME"].config(text=f"{self.time_div:.1f} ms/div")
        self.read["TRIGGER"].config(text=f"CH1 · {self.trigger:.1f} V")
        self._update_run()

    # ---------- drawing ----------
    def _draw_scope(self):
        cv = self.scope
        cv.delete("all")
        w, h = max(2, cv.winfo_width()), max(2, cv.winfo_height())
        for i in range(11):
            x = i * w / 10
            cv.create_line(x, 0, x, h, fill=GRID)
        for j in range(9):
            y = j * h / 8
            cv.create_line(0, y, w, y, fill=GRID)
        cv.create_line(0, h / 2, w, h / 2, fill="#4a565a")
        cv.create_text(10, 10, anchor="nw", text="DSO-2  •  LIVE TRACE", fill="#79928a", font=("Consolas", 8))

        for c, color in zip(self.ch, CH_COLORS):
            if not c["enabled"].get():
                continue
            pts = []
            for x in range(0, int(w) + 1, 2):
                t = (x / w) * (10 / self.time_div) + self.phase * c["freq"] / 50
                volts = c["offset"] + c["amp"] * wave(c["wave"], t)
                pts += [x, h / 2 - volts * (h / 12)]
            if len(pts) >= 4:
                cv.create_line(*pts, fill=color, width=2)
        ty = h / 2 - self.trigger * (h / 12)
        cv.create_line(0, ty, w, ty, fill="#a68f73", dash=(5, 5))

    def _tick(self):
        now = time.perf_counter() * 1000
        if self.running:
            self.phase += (now - self.last_t) * 0.00008
        self.last_t = now
        self._draw_scope()
        if self.single:
            self.running = self.single = False
            self._update_run()
        self.root.after(16, self._tick)


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1220x760")
    App(root)
    root.mainloop()
