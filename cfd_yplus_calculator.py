import tkinter as tk
from tkinter import font
import math

# ─── Bright Color Palette ─────────────────────────────────────────────────────
BG        = "#F0F4FF"      # soft blue-white background
BG2       = "#FFFFFF"      # card white
BG3       = "#E8EEFB"      # alternate row
BORDER    = "#C0CCE8"      # card border
HDR_BG    = "#1A3CCC"      # deep blue header bar

ACCENT    = "#1A3CCC"      # deep blue
ACCENT2   = "#E85D00"      # orange
GREEN     = "#0A8A3C"      # green
YELLOW    = "#B07A00"      # amber

TEXT      = "#1A1F36"      # near-black
TEXT_DIM  = "#5A6480"      # muted label

BTN_BG    = "#1A3CCC"
BTN_FG    = "#FFFFFF"
BTN_ACT   = "#0F2B9E"

EQ_BG     = "#EAF0FF"
EQ_FG     = "#0F2B9E"

# ─── Physics ──────────────────────────────────────────────────────────────────
def skin_friction_laminar_external(Re):
    return 0.664 / math.sqrt(Re)

def skin_friction_turbulent_external(Re):
    return 0.027 / (Re ** (1/7))

def skin_friction_laminar_internal(Re):
    return 16.0 / Re

def skin_friction_turbulent_internal(Re):
    return (0.790 * math.log(Re) - 1.64) ** -2

FORMULAS = {
    ("Laminar",   "External"): {
        "name":   "Blasius Flat-Plate (Laminar)",
        "latex":  "Cf = 0.664 / Re^(1/2)",
        "detail": "Valid for Re < 5x10^5  |  Flat plate boundary layer",
        "fn":     skin_friction_laminar_external,
    },
    ("Turbulent", "External"): {
        "name":   "Schlichting Power-Law (Turbulent)",
        "latex":  "Cf = 0.027 / Re^(1/7)",
        "detail": "Valid for 5x10^5 < Re < 10^7  |  Turbulent flat plate",
        "fn":     skin_friction_turbulent_external,
    },
    ("Laminar",   "Internal"): {
        "name":   "Hagen-Poiseuille (Laminar Pipe)",
        "latex":  "Cf = 16 / Re",
        "detail": "Valid for Re < 2300  |  Fully-developed pipe/channel flow",
        "fn":     skin_friction_laminar_internal,
    },
    ("Turbulent", "Internal"): {
        "name":   "Petukhov Correlation (Turbulent Pipe)",
        "latex":  "Cf = (0.790*ln(Re) - 1.64)^-2",
        "detail": "Valid for 3000 < Re < 5x10^6  |  Smooth pipe, Darcy-Weisbach",
        "fn":     skin_friction_turbulent_internal,
    },
}

def compute_layers(y1, delta99):
    growth = 1.2
    if y1 <= 0 or delta99 <= 0:
        return 10
    n = math.log(1 - (delta99 / y1) * (1 - growth)) / math.log(growth)
    return max(5, min(50, round(abs(n))))

def detect_flow_regime(Re, domain_type):
    """
    Auto-detect Laminar or Turbulent based on Re and domain.
      External flow : Re < 5e5  → Laminar, else Turbulent
      Internal flow : Re < 2300 → Laminar, 2300–4000 → Transitional (treated as Turbulent),
                      Re > 4000 → Turbulent
    Returns (flow_type, regime_label)
    """
    if domain_type == "External":
        if Re < 5e5:
            return "Laminar", f"Laminar  (Re = {Re:,.0f} < 5×10⁵)"
        else:
            return "Turbulent", f"Turbulent  (Re = {Re:,.0f} ≥ 5×10⁵)"
    else:  # Internal
        if Re < 2300:
            return "Laminar", f"Laminar  (Re = {Re:,.0f} < 2300)"
        elif Re < 4000:
            return "Turbulent", f"Transitional → Turbulent  (Re = {Re:,.0f}, 2300–4000)"
        else:
            return "Turbulent", f"Turbulent  (Re = {Re:,.0f} ≥ 4000)"

def calculate(velocity, density, viscosity, length, y_plus, domain_type):
    mu    = viscosity
    nu    = mu / density
    Re    = velocity * length / nu
    flow_type, regime_label = detect_flow_regime(Re, domain_type)
    formula = FORMULAS[(flow_type, domain_type)]
    Cf    = formula["fn"](Re)
    tau_w = 0.5 * Cf * density * velocity**2
    u_tau = math.sqrt(tau_w / density)
    y1    = y_plus * nu / u_tau
    if domain_type == "External":
        delta = (5.0 * length / math.sqrt(Re)) if flow_type == "Laminar" \
                else (0.37 * length / Re**0.2)
    else:
        delta = length / 2.0
    return {
        "Re": Re, "Cf": Cf, "tau_w": tau_w,
        "u_tau": u_tau, "y1": y1,
        "n_layers": compute_layers(y1, delta * 0.3),
        "formula": formula,
        "flow_type": flow_type,
        "regime_label": regime_label,
    }

# ─── GUI ──────────────────────────────────────────────────────────────────────
class CFDApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CFD y+ First Cell Height Calculator")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.minsize(860, 640)
        self._build_fonts()
        self._build_ui()
        self.update_idletasks()
        self._set_geometry(980, 760)
        self.bind("<F11>", self._toggle_fullscreen)
        self.bind("<Escape>", self._exit_fullscreen)
        self._fullscreen = False

    def _toggle_fullscreen(self, event=None):
        self._fullscreen = not self._fullscreen
        self.attributes("-fullscreen", self._fullscreen)

    def _exit_fullscreen(self, event=None):
        self._fullscreen = False
        self.attributes("-fullscreen", False)

    def _set_geometry(self, w, h):
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _build_fonts(self):
        self.f_title   = font.Font(family="Segoe UI", size=16, weight="bold")
        self.f_sub     = font.Font(family="Segoe UI", size=9)
        self.f_label   = font.Font(family="Segoe UI", size=10, weight="bold")
        self.f_entry   = font.Font(family="Segoe UI", size=11)
        self.f_btn     = font.Font(family="Segoe UI", size=11, weight="bold")
        self.f_out_lbl = font.Font(family="Segoe UI", size=10)
        self.f_out_val = font.Font(family="Segoe UI", size=14, weight="bold")
        self.f_formula = font.Font(family="Segoe UI", size=10)
        self.f_eq      = font.Font(family="Courier New", size=12, weight="bold")
        self.f_sec     = font.Font(family="Segoe UI", size=9, weight="bold")

    def _card(self, parent, **kw):
        return tk.Frame(parent, bg=BG2,
                        highlightbackground=BORDER, highlightthickness=1, **kw)

    def _section_label(self, parent, text):
        bar = tk.Frame(parent, bg=HDR_BG)
        bar.pack(fill="x")
        tk.Label(bar, text=text, bg=HDR_BG, fg="white",
                 font=self.f_sec, padx=12, pady=6).pack(anchor="w")
        return bar

    def _entry_row(self, parent, label, unit, default):
        row = tk.Frame(parent, bg=BG2)
        row.pack(fill="x", padx=14, pady=5)
        tk.Label(row, text=label, bg=BG2, fg=TEXT_DIM,
                 font=self.f_label, width=20, anchor="w").pack(side="left")
        e = tk.Entry(row, width=13, bg=EQ_BG, fg=TEXT,
                     insertbackground=ACCENT, relief="flat",
                     highlightbackground=BORDER, highlightthickness=2,
                     font=self.f_entry, bd=0)
        e.insert(0, default)
        e.pack(side="left", ipady=4)
        e.bind("<FocusIn>",  lambda ev: e.config(highlightbackground=ACCENT))
        e.bind("<FocusOut>", lambda ev: e.config(highlightbackground=BORDER))
        tk.Label(row, text=unit, bg=BG2, fg=ACCENT,
                 font=self.f_label, width=6, anchor="w").pack(side="left", padx=(6,0))
        return e

    def _radio_group(self, parent, var, options, colors):
        f = tk.Frame(parent, bg=BG2)
        btns = []

        def _select(btn, col):
            for b in btns:
                b.config(bg=EQ_BG, fg=TEXT_DIM, highlightbackground=BORDER)
            btn.config(bg=col, fg="white", highlightbackground=col)

        for i, (txt, val) in enumerate(options):
            rb = tk.Radiobutton(
                f, text=txt, variable=var, value=val,
                bg=EQ_BG, fg=TEXT_DIM,
                selectcolor=colors[i],
                activebackground=colors[i], activeforeground="white",
                font=self.f_label, bd=0, cursor="hand2",
                indicatoron=0, relief="flat",
                highlightthickness=2, highlightbackground=BORDER,
                padx=18, pady=8,
            )
            rb.pack(side="left", padx=(0, 8))
            btns.append(rb)

        for i, rb in enumerate(btns):
            rb.config(command=lambda b=rb, c=colors[i]: _select(b, c))

        def _init():
            cur = var.get()
            for i, (_, val) in enumerate(options):
                if val == cur:
                    btns[i].config(bg=colors[i], fg="white",
                                   highlightbackground=colors[i])
        f.after(20, _init)
        return f

    def _build_ui(self):
        # ── Header bar ──────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=HDR_BG)
        hdr.pack(fill="x", side="top")

        tk.Label(hdr, text="◈", bg=HDR_BG, fg="#FFD700",
                 font=font.Font(family="Segoe UI", size=22, weight="bold")
                 ).pack(side="left", padx=(16, 10), pady=10)

        title_f = tk.Frame(hdr, bg=HDR_BG)
        title_f.pack(side="left", pady=8)
        tk.Label(title_f, text="CFD MESH  y+  CALCULATOR",
                 bg=HDR_BG, fg="white", font=self.f_title).pack(anchor="w")
        tk.Label(title_f, text="First Cell Height  *  Boundary Layer  *  Skin Friction  *  Any Fluid",
                 bg=HDR_BG, fg="#A8BFFF", font=self.f_sub).pack(anchor="w")

        tk.Label(hdr, text="F11 = Fullscreen  |  Esc = Exit",
                 bg=HDR_BG, fg="#6680CC", font=self.f_sub
                 ).pack(side="right", padx=16)

        # ── Status bar (bottom, packed before content) ────────────────────
        sb_frame = tk.Frame(self, bg=HDR_BG)
        sb_frame.pack(fill="x", side="bottom")
        self.status_var = tk.StringVar(value="Ready -- enter parameters and press CALCULATE")
        tk.Label(sb_frame, textvariable=self.status_var,
                 bg=HDR_BG, fg="#A8BFFF",
                 font=self.f_sub, anchor="w", padx=14, pady=5).pack(fill="x")

        # ── Scrollable canvas ─────────────────────────────────────────────
        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, side="top")

        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        vsb    = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
                    lambda e: canvas.itemconfig(win_id, width=e.width))

        def _mwheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _mwheel)

        # ── Two-column grid ───────────────────────────────────────────────
        content = tk.Frame(inner, bg=BG, padx=20, pady=16)
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1, minsize=380)
        content.columnconfigure(1, weight=1, minsize=380)

        left  = tk.Frame(content, bg=BG)
        right = tk.Frame(content, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        right.grid(row=0, column=1, sticky="nsew")

        # ── LEFT: Inputs ─────────────────────────────────────────────────
        ic = self._card(left)
        ic.pack(fill="x", pady=(0, 12))
        self._section_label(ic, "  INPUT PARAMETERS")
        tk.Frame(ic, bg=BG2, height=8).pack()

        # Air defaults hint
        hint = tk.Label(ic, text="  Default values set for Air at 20°C",
                        bg=BG2, fg="#0A8A3C",
                        font=font.Font(family="Segoe UI", size=9, slant="italic"))
        hint.pack(anchor="w", padx=14, pady=(0, 4))

        self.entries = {}
        for lbl, unit, default in [
            ("Flow Velocity",       "m/s",    "1.0"),
            ("Fluid Density",       "kg/m3",  "1.225"),
            ("Dynamic Viscosity",   "kg/m·s", "1.81e-5"),
            ("Characteristic L",    "m",      "1.0"),
            ("Target y+",           "--",     "1.0"),
        ]:
            self.entries[lbl] = self._entry_row(ic, lbl, unit, default)
        tk.Frame(ic, bg=BG2, height=10).pack()

        # Flow domain
        dc = self._card(left)
        dc.pack(fill="x", pady=(0, 12))
        self._section_label(dc, "  FLOW DOMAIN")
        drm = tk.Frame(dc, bg=BG2, padx=14, pady=12)
        drm.pack(fill="x")
        self.domain_var = tk.StringVar(value="External")
        self._radio_group(drm, self.domain_var,
                          [("  External  ", "External"),
                           ("  Internal  ", "Internal")],
                          [ACCENT, YELLOW]).pack(anchor="w")

        # Calculate button
        tk.Button(
            left, text="   CALCULATE", font=self.f_btn,
            bg=BTN_BG, fg=BTN_FG, relief="flat", bd=0,
            activebackground=BTN_ACT, activeforeground=BTN_FG,
            cursor="hand2", padx=0, pady=14,
            command=self._run
        ).pack(fill="x", pady=(0, 4))

        # ── RIGHT: Results ───────────────────────────────────────────────
        rc = self._card(right)
        rc.pack(fill="x", pady=(0, 12))
        self._section_label(rc, "  RESULTS")

        result_fields = [
            ("Flow Regime",        "regime",    "—",  GREEN,   "#EDFFF4"),
            ("Reynolds Number",    "Re",        "—",  TEXT,    "#EAEEFF"),
            ("Skin Friction Cf",   "Cf",        "—",  ACCENT2, "#FFF3EC"),
            ("Wall Shear t_w",     "tau_w",     "—",  YELLOW,  "#FFFAEE"),
            ("Friction Vel. u_t",  "u_tau",     "—",  GREEN,   "#EDFFF4"),
            ("First Cell Height",  "y1",        "—",  ACCENT,  "#EEF2FF"),
            ("No. of Layers",      "n_layers",  "—",  TEXT,    "#F5F5FF"),
        ]

        self.result_vars  = {}
        self.regime_label = None   # will hold the Label widget for colour update
        for lbl, key, default, col, rowbg in result_fields:
            row = tk.Frame(rc, bg=rowbg, padx=14, pady=10)
            row.pack(fill="x")
            tk.Label(row, text=lbl, bg=rowbg, fg=TEXT_DIM,
                     font=self.f_out_lbl, anchor="w").pack(side="left")
            v = tk.StringVar(value=default)
            self.result_vars[key] = v
            lw = tk.Label(row, textvariable=v, bg=rowbg, fg=col,
                          font=self.f_out_val, anchor="e")
            lw.pack(side="right")
            if key == "regime":
                self.regime_label_widget = lw

        tk.Frame(rc, bg=BORDER, height=2).pack(fill="x")
        tk.Frame(rc, bg=BG2, height=6).pack()

        # Formula card
        fc = self._card(right)
        fc.pack(fill="x", pady=(0, 12))
        self._section_label(fc, "  EMPIRICAL FORMULA USED")

        fp = tk.Frame(fc, bg=BG2, padx=14, pady=12)
        fp.pack(fill="x")

        self.formula_name = tk.StringVar(value="—")
        self.formula_eq   = tk.StringVar(value="Run a calculation first")
        self.formula_det  = tk.StringVar(value="")

        tk.Label(fp, textvariable=self.formula_name,
                 bg=BG2, fg=ACCENT2,
                 font=font.Font(family="Segoe UI", size=12, weight="bold"),
                 wraplength=380, justify="left").pack(anchor="w")

        eq_frame = tk.Frame(fp, bg=EQ_BG,
                            highlightbackground=ACCENT, highlightthickness=2)
        eq_frame.pack(fill="x", pady=(8, 6))
        tk.Label(eq_frame, textvariable=self.formula_eq,
                 bg=EQ_BG, fg=EQ_FG,
                 font=self.f_eq, padx=14, pady=10).pack(anchor="w")

        tk.Label(fp, textvariable=self.formula_det,
                 bg=BG2, fg=TEXT_DIM,
                 font=self.f_formula, wraplength=380, justify="left").pack(anchor="w")

    def _run(self):
        try:
            V     = float(self.entries["Flow Velocity"].get())
            rho   = float(self.entries["Fluid Density"].get())
            mu    = float(self.entries["Dynamic Viscosity"].get())
            L     = float(self.entries["Characteristic L"].get())
            yplus = float(self.entries["Target y+"].get())
            dtype = self.domain_var.get()
            if V <= 0 or rho <= 0 or mu <= 0 or L <= 0 or yplus <= 0:
                raise ValueError("All values must be positive.")
        except ValueError as e:
            self.status_var.set(f"[!]  Input error: {e}")
            return

        try:
            r = calculate(V, rho, mu, L, yplus, dtype)
        except Exception as e:
            self.status_var.set(f"[!]  Calculation error: {e}")
            return

        def fmt(v, p=4):
            if abs(v) >= 1e4 or (abs(v) < 1e-3 and v != 0):
                return f"{v:.4e}"
            return f"{v:.{p}f}"

        # Flow regime — colour green for Laminar, orange for Turbulent
        regime_color = GREEN if r["flow_type"] == "Laminar" else ACCENT2
        self.result_vars["regime"].set(r["regime_label"])
        self.regime_label_widget.config(fg=regime_color,
                                        font=font.Font(family="Segoe UI", size=11, weight="bold"))

        self.result_vars["Re"].set(f"{r['Re']:,.0f}")
        self.result_vars["Cf"].set(fmt(r["Cf"]))
        self.result_vars["tau_w"].set(f"{fmt(r['tau_w'])} Pa")
        self.result_vars["u_tau"].set(f"{fmt(r['u_tau'])} m/s")
        self.result_vars["y1"].set(f"{r['y1']:.6e} m")
        self.result_vars["n_layers"].set(str(r["n_layers"]))

        f = r["formula"]
        self.formula_name.set(f["name"])
        self.formula_eq.set(f["latex"])
        self.formula_det.set(f["detail"])

        self.status_var.set(
            f"[OK]  {r['flow_type']}  |  Re = {r['Re']:,.0f}  |  Cf = {r['Cf']:.5f}"
            f"  |  y1 = {r['y1']:.4e} m  |  Layers = {r['n_layers']}"
        )

if __name__ == "__main__":
    app = CFDApp()
    app.mainloop()
