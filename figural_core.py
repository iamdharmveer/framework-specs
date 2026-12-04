"""
figural_core.py — shared figure renderer + conformance gates for Steps
TestCreate / MockCreate (S8-5, S8-6, S10-6A, S10-7, S10-8) and their audits.

Raised by GAP-2026-07-29-FIG-R2 and VERIFY-2026-07-29-FIG-R2.

v6.00 — 2026-12-04 — GAP-2026-12-04-R1.1-PLAN fix 4 (release 2026.12.13 R1.1). Self-test only: pins
blueprint_core.FIG_SCALE_COLUMN_IN to FIG_COLUMN_IN (read as text). No rendering or gate change.

v5.99 — 2026-12-01 — GAP-2026-12-01-R05A-BENCH-R05B-PLAN rev 2 B-3 (release 2026.12.10 R0.5b; owner decision OD-B-4).
g_figlabel_pixels gives no W-FIGLABELPX for a drawing that is not a legacy raster and whose recorded font metrics pass
g_figlabel — the label size is then proven (bench: 17 native figures at 9.47 pt were estimated at 2.4-5.5 pt, sent
back 87 times and disclosed DEGRADED). G-FIGLABELPX (legacy raster) unchanged. No new gate, no stop.

v5.98 — 2026-11-27 — GAP-2026-11-21-FIGURE-NEED + GAP-2026-11-21-MATH-TYPESET (release 2026.11.27; owner decisions
OD-P2 / OD-P3). (1) C-E1: render_figure() records the visible text it drew (ax.texts, Annotations included, in draw
order) into spec['text_labels'] — the RENDERER's record, never the author's declaration (QQ-0); read only by
blueprint_core.fig_need (G-FIG-NEED). Not recorded for a chemistry spec (chem True): a chemistry sidecar is
byte-identical to v5.97. (2) OD-P2: a spec carrying math_labels True (set ONLY by blueprint_core.mt_figure_style for a
non-chemistry figure of a STRICT maths subject) is drawn as black / grey line art and its single-symbol labels (m₁,
θ, A) become matplotlib mathtext italic; style_monochrome True (set with it) already exempts it from ACCENT PRESENCE.
(3) C-S5: alt_text(spec) with spec['alt_plain'] True names the question, the role and the plotted quantities WITHOUT
the internal class name, then spec['description'] — the sentence a reader needs (G-ALTTEXT bans 'class schematic').
A spec without these keys renders and describes exactly as v5.97. No new gate, no stop.

v5.97 — 2026-11-10 — GAP-2026-11-10-ORGANIC-QUESTION-PARITY G-11 / G-12 (LAW-ORG-8). G-FIGCOLLIDE now gates a
native / rdkit structure raster on its DRAWN 2-D coordinates (spec['geometry'] = corpus_io draw.geometry: bond
crossing, bond through a label, label overlap, atom clash) instead of returning nothing; NEW G-ORGPROOF
(VOID_ITEM, A-ORGPROOF) — an organic figure certifies only with identity_ok, vision_ok and gates_ok. 30 -> 31 gates.

v5.91 — 2026-11-07 — GAP-2026-11-06-ORGANIC-STRUCTURE-EXPLANATIONS (RE-25 CHEM-STRUCTURE).
Three named inks for the explanation mechanism renderer (corpus_io v1.19
render_mechanism, bound by explain_engine v2.13): ARROW_INK (curly arrows),
FORM_INK (forming bonds) and WRONG_INK (wrong bonds / wrong arrows in a WHY WRONG
figure) — OKABE_ITO[0], [2] and [1], already ROLE_LINE hues with ROLE_TEXT text
tiers, so every gate that exists today accepts them unchanged. No renderer, gate
or constant used by a question figure changes; a question figure's bytes are
identical to v5.90. Constants only.
v5.90 — 2026-11-03 — GAP-2026-11-03-QUESTION-AND-OPTION-QUALITY (G01 R1.2).
render_option_set() now refuses an option set in which two draws carrying
.canonical are ONE entity (re-perceived identity, blueprint_core.structure_identity /
reaction_identity) — FiguralError "LADDER-REPAIR R2o G-OPTDISTINCT ...", the same
message corpus_io.OptionIdentityError carries on the native path, raised before any
pixel is rendered. Draws without .canonical are untouched (no identity_fn -> the
reviewer decides, never a hash). Everything else is byte-identical to v5.89.
v5.89 — 2026-11-02 — GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY (estate-wide,
exam-agnostic). (1) DRAWING STYLE FROM THE EXAM'S OWN PYQs: FIGURE_STYLE_PROFILE
(Step 5, one line in section_rules.md) is read by load_style_profile(); its
MEASURED generic flags — monochrome, option frame — apply to every figure class
of every exam; unmeasured exams keep today's non-chemistry behaviour exactly.
(2) PRINT-TRUE NATIVE RASTER for chemistry structures and schemes: a draw_fn
with render_mode 'native_raster' (corpus_io, tokens=) draws itself at fixed
printed sizes from structure_tokens(); render_figure()/render_option_set()
place it at natural size (scale 1.0), one bond length per role, monochrome by
default (owner decision O1), no option frame unless the exam frames them, and
NO highlight bands. G-FIGLABEL now sees the atom-label size (the 2.3 pt option
defect). (3) Q7b.8 AMENDED: chemistry figures are exempt from ACCENT PRESENCE;
MARK-IFF-NAMED replaces it (G-FIGMARK: a mark appears iff the stem names the
site, with the device word the stem uses). (4) G-FIGOVERPRINT, G-FIGBONDORDER
(VOID_ITEM — repaired in place through the ladder, never dropped, never a
halt); legacy highlight bands are reported AMBER. (5) G-FIGLABELPX: a rasterised
structure on the degraded legacy path with illegible labels voids the item.
(6) native_raster_probe()/ensure_native_raster(): feature probe + one pinned
rdkit install (RDKIT_PIN); unavailable -> legacy path + AMBER 'renderer
degraded' note, never a halt. Every pre-v5.89 sidecar audits exactly as before.

v5.81 — 2026-08-30 — GAP-2026-08-30-FITTER-ASPECT. apply_data_window() forced a
data-unit aspect on EVERY axes; an 'auto' chart now takes the window as given and
scales x/y independently (aspect-locked axes byte-identical to v5.55). G-FIGFIT
tolerates FIG_FIT_TOL_IN (half a rendered pixel) — the fitter's own convergence
criterion — instead of 1e-6. Fixtures FA1-FA5.

v5.80 — 2026-08-29 — GAP-2026-08-29-FIGURE-COLOUR-ROLES (estate-wide, exam-agnostic,
render-time only; MockTestCreate S10-6A / S10-7 Q7b.9-Q7b.14 / S10-7C). The eight
Okabe-Ito hues stay the ONLY hues in the estate; what is new is that every hue now has
a ROLE and the role is what is gated: TEXT ink (WCAG 2.x 1.4.3, >= 4.5:1 on white —
same hues, darkened), LINE/MARK ink (WCAG 1.4.11, >= 3.0:1), FILL-only hues (never as
text or thin strokes; dark edge always; two touching fills differ by hatch or by
luminance), a chromatic SERIES CAP of SERIES_CHROMATIC_CAP (every published palette
falls below the CVD-separability floor from the 4th-5th hue — Petroff 2021, reproduced
2026-08-29 in CAM02-UCS after Machado simulation), a pinned CVD-safe ATOM_PALETTE for
rdkit structures (corpus_io.structure_draw_fn; rdkit's own default is unpinned,
version-dependent and fails 3.0:1 on Cl/S/F/P), an opaque accent HIGHLIGHT for the
interrogated site of a structure, option-set ELEMENT-COLOUR UNIFORMITY (heteroatom
colour is used only when every option carries the same coloured-element set — else the
whole set renders black, automatically), and a COLOUR-AS-CONTENT guard (a stem or option
that interrogates a colour renders monochrome). Everything is ADDITIVE: OKABE_ITO,
LINESTYLES, MARKERS, series_defaults(), every threshold and every pre-v5.80 gate are
byte-identical; new sidecars carry colour_profile=2 and the five new gates are SILENT on
any sidecar without it (EC-V18 posture), so every figure that exists today audits exactly
as before. No colour condition halts — the new gates join NEVER_BLOCKING_ON_COLOUR.

WHY THIS ENGINE EXISTS
----------------------
Before this file the framework had exactly ONE figure helper,
render_figural_image() in S10-7, which sets ax.axis("off") in both branches and
hardcodes "solid black". Across the whole corpus there was no set_xlabel, no
set_ylabel, no legend, no rcParams and no fontsize. It is an abstract-geometry
GLYPH renderer, and it was being used to draw scientific data figures, which it
structurally cannot label. That is RC-4, and no amendment to the old helper
fixes it. This engine adds the missing data-figure path beside it.

THE SCALE CONTRACT — read this before changing any constant
-----------------------------------------------------------
Placement scale S = placed_inches / (saved_px / dpi).

The shipped defect was S = 0.500 exactly on 24/24 option canvases: the canvas
was supersampled by FIG_NATIVE_HEADROOM=2.0 and then PLACED at the un-inflated
display width, halving every label. A 10 pt matplotlib label landed at 5 pt.

The fix is NOT to place figures at their native size. That inverts the
dependency and makes layout a consequence of rendering: measured on
IIT_JAM_BIOTECHNOLOGY_Mock01, D := min(N, C) inflates figure area 1.84x and
makes a four-option MCQ need 10.4 in of option stack against a ~9.0 in page
text height, orphaning options from their stem.

Display width D is a LAYOUT decision and stays fixed per figure class. The
RENDER is solved to fit it:

    figsize   := D                      (headroom removed, see below)
    saved_px  == D * FIGURAL_DPI        (exact — constrained_layout, no tight bbox)
    S         == 1.0                    (by construction, not by luck)
    p_page    == p_native               (so the floor is enforceable directly)

FIG_NATIVE_HEADROOM is retired to 1.0. At 300 dpi the supersample bought
nothing Word's own rendering does not already provide, and it was the sole
source of the halving.

WHY bbox_inches="tight" IS BANNED HERE
--------------------------------------
Tight trimming makes saved width a function of the figure's own CONTENT (label
length, legend overflow), so S becomes uncontrolled. Measured on the exhibits:
27 distinct canvas sizes across 31 problem figures, S wandering 0.495..0.666.
GAP-R2's own replacement renderer kept tight bbox while assuming the untrimmed
width, and therefore FAILED ITS OWN GATE on first use (8.4 pt against a 9.0 pt
floor, S=0.529 where it assumed 0.500). constrained_layout gives the same good
margins with a deterministic size.

WHY G-FIGLABEL DOES NOT COUNT PIXELS
------------------------------------
GAP-R2 proposed measuring on-page label size from dark connected components.
Verified counter-example: three renders at an IDENTICAL 10 pt request, identical
1304 px width, identical S — the one whose axis titles carried "µmol photons
m⁻² s⁻¹" and "Net CO₂ assimilation" FAILED at 8.5 pt while short-label renders
PASSED. Superscripts and subscripts are small components that drag the median
down. As a HARD gate that is biased against exactly the scientific notation the
spec mandates, and would block conformant chemistry, biology and physics runs.

So the HARD gate is arithmetic over the font sizes ACTUALLY USED at render
time, recorded into the FigureSpec sidecar. The pixel statistic is retained
only as a WARN-level cross-check (g_figlabel_pixels).

CLASS: DETERMINISTIC throughout. Every gate here is arithmetic over the saved
artefact and its sidecar. None requires a view() and none is CLASS T, so all of
them are legal inside an audit's python (EXECUTION-BOUNDARY LAW). Confirming a
render actually DEPICTS a micrograph remains CLASS T and is out of scope here.
"""
from __future__ import annotations

import json
import math
import os
import re

# =============================================================================
# RUNTIME DEPENDENCIES — declared, checked, and never fatal in an audit
# =============================================================================
# Step 0 installs python-docx and nothing else, and no spec declared a
# dependency list before v5.33. This engine needs more, so absence must be
# HANDLED rather than discovered as a traceback in a live exam session.
#
# The rule follows CLAUDE.md ("Silence is the defect; a halt is not the
# remedy") and splits by role:
#   RENDER  (Create) matplotlib is genuinely required. Without it a figure
#           cannot be drawn, so render_figure() raises a FiguralError carrying
#           the pip command instead of a bare ImportError from three frames
#           down.
#   AUDIT   every gate DEGRADES TO DORMANT-BUT-REPORTED. A gate that raises is
#           worse than a gate that is absent, because it takes the whole audit
#           down with it — and an audit that dies takes ~200 projects with it.
#           A dormant gate emits an AMBER finding naming the missing package.
DEPENDENCIES = {
    "matplotlib": "render figures (Create only)",
    "PIL":        "read PNG size and DPI (Pillow)",
    "numpy":      "pixel arithmetic for colour and degeneracy gates",
    "scipy":      "advisory pixel label estimate only",
    "fontTools":  "glyph coverage / tofu detection only",
    "rdkit":      "rasterise STRUCTURE/REACTION semantic objects (Create route: "
                  "corpus_io.structure_draw_fn RAISES without it — "
                  "GAP-2026-08-28-RDKIT-UNDECLARED)",
}
PIP_INSTALL = "pip install matplotlib pillow numpy scipy fonttools rdkit scikit-image --break-system-packages"


def _try_import(name):
    """Return the module, or None if it cannot be imported. Never raises.

    ACTUALLY IMPORTS IT rather than asking importlib.util.find_spec whether it
    is installed. find_spec answers "is it on the path", and the failure that
    matters is "does importing it work" — a package can be installed and still
    fail to load (numpy built against a missing BLAS, Pillow without its
    shared libs). Guarding on presence rather than on success leaves exactly
    the traceback this block exists to prevent.
    """
    import importlib
    try:
        return importlib.import_module(name)
    except Exception:                                          # noqa: BLE001
        return None


def _have(mod):
    """True if `mod` imports cleanly. Never raises."""
    return _try_import(mod) is not None


def preflight():
    """Report which capabilities are available. Never raises, never halts.

    Call at the top of Step TestCreate/MockCreate and of their audits so a
    missing package is a stated precondition rather than a traceback.
    """
    have = {m: _have(m) for m in DEPENDENCIES}
    _nr = native_raster_probe()
    return {
        "available": have,
        "native_raster": _nr["available"],
        "native_raster_missing": _nr["missing"],
        "rdkit_version": _nr["rdkit_version"],
        "rdkit_pin": RDKIT_PIN,
        "can_render": have["matplotlib"],
        "can_gate_pixels": have["PIL"] and have["numpy"],
        "can_render_structures": have["rdkit"],
        "missing": sorted(m for m, ok in have.items() if not ok),
        "pip": PIP_INSTALL,
    }

# --- palette -----------------------------------------------------------------
# Okabe-Ito. Colour-blind safe (deuteranopia/protanopia/tritanopia), print safe.
OKABE_ITO = [
    "#0072B2",  # blue
    "#D55E00",  # vermillion
    "#009E73",  # bluish green
    "#CC79A7",  # reddish purple
    "#E69F00",  # orange
    "#56B4E9",  # sky blue
    "#F0E442",  # yellow (must carry a dark edge when used as a fill)
    "#000000",  # black
]
# Redundant encoding: colour is NEVER the sole carrier of meaning. Every series
# also differs in dash pattern and marker, so a figure survives greyscale
# printing and colour-blind readers even if the palette is overridden.
LINESTYLES = ["-", "--", "-.", ":", (0, (3, 1, 1, 1)), (0, (5, 1)), "-", "--"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]

# ── v5.80 COLOUR ROLES (GAP-2026-08-29-FIGURE-COLOUR-ROLES) ──────────────────
# Sidecar marker. Absent (None) == pre-v5.80 render: every role gate is silent.
COLOUR_PROFILE = 2
# LINE / MARK ink: the four Okabe-Ito hues that clear WCAG 1.4.11 (>= 3.0:1 on
# white: 5.19, 3.87, 3.42, 3.06) plus black. Series ink and accents come from
# here; series_defaults() already hands them out in this order.
ROLE_LINE = tuple(OKABE_ITO[:4]) + ("#000000",)
# TEXT ink: any coloured LABEL or ANNOTATION uses the same hue darkened in
# CAM02-UCS until it clears WCAG 1.4.3 (>= 4.5:1 on white: 5.19, 4.54, 4.54,
# 4.51). Blue and black already pass and map to themselves. Keys are the line
# hues; text_ink() performs the mapping so authors never hand-pick a value.
ROLE_TEXT = {
    "#0072B2": "#0072B2",   # blue           5.19:1
    "#D55E00": "#C25604",   # vermillion-T   4.54:1
    "#009E73": "#158663",   # bluish-green-T 4.54:1
    "#CC79A7": "#AB5D89",   # purple-T       4.51:1
    "#000000": "#000000",
}
# FILL-only hues (contrast on white 2.25 / 2.31 / 1.32 — never text, never a
# thin stroke). A fill ALWAYS carries a dark edge (Q7b.5 generalised) and two
# touching fills must differ by hatch or by FILL_ADJ_MIN_LUMA (Q7b.11).
ROLE_FILL = ("#56B4E9", "#E69F00", "#F0E442")
# Derived tints — NOT new hues: bluish-green and purple at exactly 35% over
# white (round(0.35*c + 0.65*255) per channel), pinned so every machine renders
# the same bytes.
FILL_TINTS = ("#A6DDCE", "#EDD0E0")
FILLS = ROLE_FILL + FILL_TINTS
HATCHES = ("", "//", "..", "xx", "\\\\")
FILL_ADJ_MIN_LUMA = 30.0        # Rec.601 luma units (0-255); sky/orange differ by 4
# Chromatic series per figure. The 5th hue of EVERY published categorical
# palette (Okabe-Ito, Petroff 6/8/10, Tol) falls to or below the CVD floor.
SERIES_CHROMATIC_CAP = 4
# WCAG 2.x contrast floors against the mandated white background (Q2).
WCAG_TEXT_MIN = 4.5
WCAG_GRAPHIC_MIN = 3.0
# rdkit atom palette (atomic number -> RGB 0-1). CPK HUE FAMILIES kept (O
# red-family, N blue, halogens green-family); VALUES are the TEXT tier because
# an atom symbol is text. Sulfur/phosphorus are black on purpose: no CVD-safe
# hue renders "yellow"/"orange" text at 4.5:1. Consumed by
# corpus_io.structure_draw_fn; any other structure renderer in the estate must
# read THIS constant, never rdkit's default.
ATOM_PALETTE = {
    6: (0.0, 0.0, 0.0), 1: (0.0, 0.0, 0.0),
    7: (0.0, 0.447, 0.698),                      # N  #0072B2
    8: (0.761, 0.337, 0.016),                    # O  #C25604
    9: (0.082, 0.525, 0.388), 17: (0.082, 0.525, 0.388),
    35: (0.082, 0.525, 0.388), 53: (0.082, 0.525, 0.388),   # F Cl Br I #158663
}
ATOM_COLOURED_SYMBOLS = frozenset({"N", "O", "F", "Cl", "Br", "I"})
# Opaque accent for the interrogated site of a structure (OKABE_ITO[0], 5.19:1).
HIGHLIGHT_COLOUR = OKABE_ITO[0]
HIGHLIGHT_BOND_WIDTH_MULT = 6
# ── v5.91 RE-25 CHEM-STRUCTURE inks (GAP-2026-11-06) ─────────────────────────
# The explanation mechanism renderer (corpus_io.render_mechanism) draws every curly
# arrow in ARROW_INK, every forming bond in FORM_INK and every wrong bond or wrong
# arrow (a WHY WRONG figure) in WRONG_INK. All three are ROLE_LINE hues (>= 3.0:1)
# with a ROLE_TEXT tier, so a coloured caption through text_ink() passes L6.
# corpus_io never imports this module: it reads these from sys.modules when the
# Explain flow (explain_engine.structure_draw / render_mechanism) has loaded it,
# and otherwise uses the SAME pinned values — the bytes never differ.
ARROW_INK = OKABE_ITO[0]      # "#0072B2" blue
FORM_INK = OKABE_ITO[2]       # "#009E73" bluish green
WRONG_INK = OKABE_ITO[1]      # "#D55E00" vermillion

# --- scale contract ----------------------------------------------------------
FIGURAL_DPI = 300
FIG_NATIVE_HEADROOM = 1.0     # RETIRED. Must stay 1.0; see module docstring.
FIG_COLUMN_IN = 6.0           # usable text column, A4/Letter at 1 in margins
FIG_PROBLEM_DISPLAY_IN = 4.0  # was 2.3 — too small to carry a labelled axis
FIG_OPT_DISPLAY_IN = 1.3      # unchanged: a layout invariant, not a defect
FIG_MIN_STROKE_PT = 1.4
# A labelled axis has an irreducible cost in inches: two axis titles, two tick
# label bands and a legend. Below this width matplotlib's constrained_layout
# collapses the plot area to zero and emits a DEGENERATE figure while every
# size and label gate still passes, because the PNG is the requested pixel size
# and the fonts were the requested points. Silent degeneracy is the one failure
# mode a purely arithmetic gate cannot see, so it is bounded at the producer.
FIG_MIN_DATA_DISPLAY_IN = 3.0
MIN_PLOT_AREA_FRAC = 0.18   # plot area / canvas area; below this = degenerate
# v5.55 GAP-2026-08-19-FIGFIT. G-FIGDEGEN's 18% floor catches a COLLAPSED plot
# area. It does not catch a figure that merely wastes its page allocation, and
# the delivered corpus sat between the two: median problem-figure ink bbox was
# 29.6% of canvas area — clear of 18%, and drawing a molecule at roughly half
# the linear size its 4.0 in slot paid for. The fitter now maximises fill, so a
# figure below this floor means the fitter did not run or was overridden.
# CALIBRATED, NOT ASPIRATIONAL. Delivered corpus (pre-fix) median 29.6%,
# range 21.4-78.0%. Post-fix, shared-window option sets measure 0.43-0.55
# and single figures higher; the union window of an option set is by
# definition larger than any one option, so a floor calibrated on single
# figures would fire on every correctly-uniform set. 0.45 clears every
# conformant post-fix measurement and still catches the shipped waste.
MIN_CONTENT_FILL_FRAC = 0.45
# v5.81 (GAP-2026-08-30-FITTER-ASPECT): G-FIGFIT's floor is measured against a
# clearance the fitter converged to within HALF A PIXEL (fit_and_deconflict's
# own `clear_px - 0.5` criterion), so the gate tolerates the same half pixel.
# With 1e-6 a clearance of 0.04993 in (rendered as 0.050) failed a 0.050 floor.
FIG_FIT_TOL_IN = 0.5 / float(FIGURAL_DPI)

# --- label floors, AT DISPLAY SIZE -------------------------------------------
ONPAGE_FLOOR_PT = {
    "data_series": 9.0,
    "data_single": 9.0,
    "schematic": 9.0,
    "reasoning_glyph": 8.0,
    "option_canvas": 8.0,
}
ONPAGE_TARGET_PT = 10.0

FIGURE_CLASSES = tuple(ONPAGE_FLOOR_PT)
# Classes for which a multi-hue palette is REQUIRED (G-FIGCOLOUR applies).
COLOUR_REQUIRED = ("data_series",)
# Classes which MUST be monochrome (G-FIGMONO applies).
MONO_REQUIRED = ("reasoning_glyph",)
# v5.46 (GAP-2026-08-07-FIGACCENT): classes for which >=1 accent hue is
# MANDATORY (G-FIGACCENT applies). Closes the enforcement gap behind the
# S10-6A palette column: "1 accent hue" for data_single (now mandatory, owner
# decision 2026-08-07) and ">=1 accent for the item under interrogation" for
# schematic were normative prose with NO gate, so an all-black paper (IIT JAM
# PHYSICS Mock01: 16/16 figures at 0.0000% coloured pixels) and an accented
# paper (IIT JAM BIOTECH Mock01: 0.10-1.11%) both passed identically.
ACCENT_REQUIRED = ("data_single", "schematic")
# Accent presence floor for coloured_fraction(). Calibrated on the real
# corpus: accented figures measure >=0.105% (BIO Mock01 minimum, a single
# small blue NO2 label), all-black figures measure 0.0000%; 0.05% splits the
# populations with a 2x margin and zero false positives. DELIBERATELY not
# gated on dominant_hues(): its minimum-area cut swallows small accents (the
# same BIO q14 label registers 0 dominant hues while being clearly blue).
ACCENT_MIN_FRAC = 0.0005

# Glyphs every figure font must cover; a tofu box is a HARD failure.
REQUIRED_GLYPHS = "µ⁻²₂Å°αβθ×⇌≥≤‰Δλ"


# =============================================================================
# SEVERITY MODEL (v5.33)
# =============================================================================
# OWNER DIRECTIVE: no image-COLOUR condition may ever halt a run. This is not a
# concession; it is the framework's own doctrine. CLAUDE.md: "A CLASS T failure
# must be LOUD, and must NOT halt. These are separate properties and the corpus
# conflated them... Silence is the defect; a halt is not the remedy." A grey
# figure is a DEGRADED paper, never a void one.
#
#   AMBER      report at FAIL severity, force the amber delivery footer, ALWAYS
#              complete. Every colour and accessibility condition lives here.
#   VOID_ITEM  this QUESTION is invalid because the rendering leaks an answer
#              cue. Drop or regenerate the single question; the paper continues.
#              Never halts the run.
#   BLOCKING   reserved for REGRESSION detection on v5.33+ output only, where
#              the gate is unfireable by construction and a firing means the
#              renderer contract itself was broken. Exempt for legacy output
#              (no FigureSpec sidecar) under EC-V18.
#
# Verified over 144 figures spanning display widths 1.3-7.5 in, 2-8 series and
# four label sets including full scientific notation: G-FIGSCALE, G-FIGLABEL,
# G-FIGDPI, G-FIGCOLOUR, G-FIGSERIES and G-FIGGLYPH fired 0 times. They are
# regression detectors, not degradation reporters, which is the only reason they
# are safe to make BLOCKING on new output.
SEVERITY = {
    # colour + accessibility — NEVER halts, per owner directive
    "G-FIGCOLOUR":  "AMBER",
    "G-FIGACCENT":  "AMBER",
    "G-FIGCVD":     "AMBER",
    "G-FIGSERIES":  "AMBER",
    "G-FIGALT":     "AMBER",
    "W-FIGLABELPX": "AMBER",
    "G-FIGGLYPH":   "AMBER",
    # v5.80 colour roles — AMBER by construction (no fire-0 history; owner
    # directive: no image-COLOUR condition ever halts). Silent on any sidecar
    # without colour_profile.
    "G-FIGTEXTINK":       "AMBER",
    "G-FIGSERIESCAP":     "AMBER",
    "G-FIGFILLADJ":       "AMBER",
    "G-FIGCOLOURCONTENT": "AMBER",
    # answer-cue leaks — void the ITEM, never the run
    # v5.80: a heteroatom colour present in only some options of a set is a
    # colour/correctness correlation (Q7b.6) — the ITEM is void, never the run.
    "G-FIGOPTELEM":       "VOID_ITEM",
    "G-FIGMONO":    "VOID_ITEM",
    "G-FIGOPTUNIF": "VOID_ITEM",
    # v5.55: an overprinted label makes the option unreadable, and an option
    # set drawn at divergent scales is a size cue. Both void the ITEM.
    "G-FIGCOLLIDE":   "VOID_ITEM",
    "G-FIGOPTWINDOW": "VOID_ITEM",
    # v5.97 (GAP-2026-11-10 G-12): an organic figure without its three proofs voids the ITEM
    "G-ORGPROOF":     "VOID_ITEM",
    # renderer-contract regressions on v5.33+ output
    "G-FIGSCALE":   "BLOCKING",
    "G-FIGLABEL":   "BLOCKING",
    "G-FIGDPI":     "BLOCKING",
    "G-FIGDEGEN":   "BLOCKING",
    # v5.55. BLOCKING is safe here for the reason the other four are: on
    # v5.55+ output the renderer GUARANTEES the property, so a firing means
    # someone removed the fitter. EC-V18 downgrades it to AMBER for every
    # pre-v5.55 figure (no fit record), so ~200 existing exams keep auditing
    # and delivering untouched while still reporting the defect loudly.
    "G-FIGFIT":     "BLOCKING",
    "W-FIGFITPX":   "AMBER",
    # v5.57 — census-vs-pixel agreement. BLOCKING for the reason G-FIGFIT is:
    # on v5.57+ output the census is complete by construction, so ink outside
    # the measured box means a render path the census does not see — the
    # exact shape that shipped Q44. Legacy (no content_bbox_px) is silent.
    "G-FIGINK":     "BLOCKING",
    "W-FIGINK":     "AMBER",       # v5.57 — the same check on an axis-ON render
    # v5.89 GAP-2026-11-02. VOID_ITEM means REPAIR THE ITEM IN PLACE through
    # the ladder (MockTestCreate §Q8b-LADDER) — never drop it, never halt.
    "G-FIGMARK":       "VOID_ITEM",
    "G-FIGOVERPRINT":  "VOID_ITEM",
    "G-FIGBONDORDER":  "VOID_ITEM",
    "G-FIGLABELPX":    "VOID_ITEM",   # legacy-raster structure only
    "W-FIGOVERPRINT":  "AMBER",
    "W-FIGBONDORDER":  "AMBER",
}
NEVER_BLOCKING_ON_COLOUR = ("G-FIGCOLOUR", "G-FIGACCENT", "G-FIGCVD", "G-FIGSERIES", "G-FIGMONO",
                            "G-FIGTEXTINK", "G-FIGSERIESCAP", "G-FIGFILLADJ",
                            "G-FIGCOLOURCONTENT", "G-FIGOPTELEM")

# Engine-side ids are G-* (hard) and W-* (advisory). The audit catalogue is A-*,
# and Check M-GATE matches emitted gate names against A-* tokens in the spec
# text, so the audit layer MUST emit A-* names. The mapping is explicit and
# self-tested here rather than left implicit in spec prose, because a silent
# mismatch shows up as "catalogue lists X but the script never emits it" —
# a red check, not a wrong figure, and therefore easy to paper over.
AUDIT_GATE_ID = {
    "G-FIGCOLOUR":  "A-FIGCOLOUR",
    "G-FIGACCENT":  "A-FIGACCENT",
    "G-FIGCVD":     "A-FIGCVD",
    "G-FIGSERIES":  "A-FIGSERIES",
    "G-FIGGLYPH":   "A-FIGGLYPH",
    "G-FIGALT":     "A-FIGALT",
    "W-FIGLABELPX": "A-FIGLABELPX",
    "G-FIGMONO":    "A-FIGMONO",
    "G-FIGOPTUNIF": "A-FIGOPTUNIF",
    "G-FIGSCALE":   "A-FIGSCALE",
    "G-FIGLABEL":   "A-FIGLABEL",
    "G-FIGDPI":     "A-FIGDPI",
    "G-FIGDEGEN":   "A-FIGDEGEN",
    "G-FIGFIT":       "A-FIGFIT",
    "G-FIGINK":       "A-FIGINK",
    "W-FIGINK":       "A-FIGINKPX",
    "G-FIGCOLLIDE":   "A-FIGCOLLIDE",
    "G-FIGOPTWINDOW": "A-FIGOPTWINDOW",
    "G-ORGPROOF":     "A-ORGPROOF",
    "W-FIGFITPX":     "A-FIGFITPX",
    # v5.80 colour roles
    "G-FIGTEXTINK":       "A-FIGTEXTINK",
    "G-FIGSERIESCAP":     "A-FIGSERIESCAP",
    "G-FIGFILLADJ":       "A-FIGFILLADJ",
    "G-FIGCOLOURCONTENT": "A-FIGCOLOURCONTENT",
    "G-FIGOPTELEM":       "A-FIGOPTELEM",
    # v5.89 GAP-2026-11-02
    "G-FIGMARK":        "A-FIGMARK",
    "G-FIGOVERPRINT":   "A-FIGOVERPRINT",
    "W-FIGOVERPRINT":   "A-FIGOVERPRINTLEGACY",
    "G-FIGBONDORDER":   "A-FIGBONDORDER",
    "W-FIGBONDORDER":   "A-FIGBONDORDERLEGACY",
    "G-FIGLABELPX":     "A-FIGLABELRASTER",
}


def audit_gate_id(finding):
    """G-FIGCOLOUR: ... -> A-FIGCOLOUR. Unknown ids pass through unchanged."""
    gid = finding.split(":")[0].strip()
    return AUDIT_GATE_ID.get(gid, gid)


def _class_of(spec):
    """Figure class, tolerating an absent or partial FigureSpec.

    LEGACY SAFETY, EC-V18. Output rendered before v5.33 has NO sidecar, so the
    audit sees spec == {}. Every gate MUST tolerate that and still return a
    verdict. An earlier draft indexed spec["class"] directly and raised
    KeyError on the first delivered drawing, which would have crashed the audit
    for all ~200 existing exams — the precise inverse of EC-V18, and a direct
    breach of CLAUDE.md: "Phase C must never raise, never halt, and always
    complete." A gate that throws is worse than a gate that is absent, because
    it takes the whole audit down with it.
    """
    c = (spec or {}).get("class")
    return c if c in FIGURE_CLASSES else "unknown"


def _floor_of(spec):
    return ONPAGE_FLOOR_PT.get(_class_of(spec), min(ONPAGE_FLOOR_PT.values()))


def severity_of(gate_id):
    return SEVERITY.get(gate_id.split(":")[0].strip(), "AMBER")


def is_legacy(spec):
    """No FigureSpec sidecar == rendered before v5.33. EC-V18 legacy tolerance:
    BLOCKING gates downgrade to AMBER so ~200 existing exams keep auditing."""
    return not spec or spec.get("placement_scale") is None


def triage(findings, spec=None):
    """Split gate findings into the three severity buckets.
    NEVER raises. NEVER halts. Always returns."""
    out = {"BLOCKING": [], "VOID_ITEM": [], "AMBER": []}
    legacy = is_legacy(spec)
    for f in findings:
        gid = f.split(":")[0].strip()
        sev = severity_of(gid)
        # A gate that could not RUN is not a failed artefact. Report it loudly
        # and never halt on it: a missing package is an environment defect, and
        # blocking every paper over one would be the halt-as-remedy mistake.
        if "DORMANT" in f:
            out["AMBER"].append(f)
            continue
        if sev == "BLOCKING" and legacy:
            sev = "AMBER"          # EC-V18
        if gid in NEVER_BLOCKING_ON_COLOUR and sev == "BLOCKING":
            sev = "AMBER"          # owner directive, belt and braces
        out[sev].append(f)
    return out


class FiguralError(AssertionError):
    """Hard failure in the figural contract."""


# =============================================================================
# FigureSpec — the declaration that makes a figure auditable without vision
# =============================================================================
def make_figure_spec(question, fig_class, display_in, series=None, axes=None,
                     key_mode="none", target_onpage_pt=ONPAGE_TARGET_PT,
                     role="problem", canvas_aspect=None,
                     colour_content=False, highlight=None,
                     style_profile=None, marked_sites=None, stem=None,
                     chem=False):
    """Build the sidecar record. Gates cross-check this against the PNG.

    v5.80: colour_content — True when colour_is_content(stem, options) says the
    question interrogates a colour; the figure then renders monochrome
    (render_figure() enforces it) and G-FIGCOLOURCONTENT checks it. highlight —
    optional {"atoms": [...], "bonds": [...]} recorded for a structure whose
    interrogated site is accented (corpus_io.structure_draw_fn); read by the
    vision reconciliation and by G-FIGACCENT's message, never a leak on its own
    because the STEM names the marked site.

    A spec that declares two hues while the PNG contains one is a HARD failure —
    this is the check that would have caught the monochrome defect on day one.

    v5.89 (GAP-2026-11-02): style_profile — the exam's FIGURE_STYLE_PROFILE
    (load_style_profile); its MEASURED generic flags are recorded as
    style_monochrome / style_option_frame and honoured by render_figure() for
    every class. marked_sites — the S7 author's declaration
    [{site, device, stem_phrase}] (MARK-IFF-NAMED, Q7b.8'); [] means "this
    figure carries no mark of any kind". stem — the question stem, recorded
    so G-FIGMARK can verify each stem_phrase occurs verbatim in it.
    """
    if fig_class in ("data_series", "data_single") and \
            float(display_in) < FIG_MIN_DATA_DISPLAY_IN:
        raise FiguralError(
            f"G-FIGDEGEN: class {fig_class!r} requested at {display_in} in, below "
            f"FIG_MIN_DATA_DISPLAY_IN={FIG_MIN_DATA_DISPLAY_IN}. A labelled axis "
            f"does not fit; constrained_layout would collapse the plot area to "
            f"zero and emit a degenerate figure that every arithmetic gate "
            f"passes. Use 'schematic', or raise the display width.")
    if fig_class not in FIGURE_CLASSES:
        raise FiguralError(
            f"G-FIGCLASS: unknown figure class {fig_class!r}; "
            f"must be one of {FIGURE_CLASSES}. There is no default class — "
            f"inference failure is HARD, never a fallback.")
    series = list(series or [])
    if fig_class in COLOUR_REQUIRED and len(series) < 2:
        raise FiguralError(
            f"G-FIGCLASS: class {fig_class!r} means >=2 comparable series; "
            f"got {len(series)}. Use 'data_single' for one series.")
    return {
        "question": question,
        "class": fig_class,
        "role": role,
        "series": series,
        "axes": axes or {},
        "key_mode": key_mode,
        "target_onpage_pt": float(target_onpage_pt),
        "display_in": float(display_in),
        "png_dpi": FIGURAL_DPI,
        # v5.55. Canvas aspect (h/w) is a DECLARED figure property, no longer
        # a hardcoded 0.72. None keeps the historical default, so every
        # un-regenerated exam is unaffected; a portrait structure may declare
        # its own. Measured motivation: q27 of the reference paper used 33% of
        # its canvas width and 97% of its height inside a 0.72 landscape box.
        "canvas_aspect": (None if canvas_aspect is None
                          else max(FIG_CANVAS_ASPECT_MIN,
                                   min(FIG_CANVAS_ASPECT_MAX,
                                       float(canvas_aspect)))),
        # filled in by render_figure()
        "png_px": None,
        "font_pt_native": None,
        "placement_scale": None,
        # v5.55 — written by fit_and_deconflict(); read by G-FIGFIT /
        # G-FIGCOLLIDE / G-FIGOPTWINDOW. Absent == legacy (EC-V18).
        "fit": None,
        # v5.80 colour roles. Absent on every pre-v5.80 sidecar -> the five
        # role gates are silent (EC-V18 posture). text_colours / fills are
        # DECLARED through text_ink() / fill_style() while draw_fn runs, so
        # the gates read declarations (exact, reproducible) — the Q7b.3
        # doctrine — never extracted pixels.
        "colour_profile": COLOUR_PROFILE,
        "text_colours": [],
        "fills": [],
        "colour_content": bool(colour_content),
        "highlight": highlight,
        # set by render_option_set(): "uniform" | "black" (set-wide decision)
        "element_colours": None,
        # v5.89 GAP-2026-11-02. Absent on every earlier sidecar -> the new
        # gates are silent on it (EC-V18 posture).
        "render_mode": "matplotlib",
        "profile_status": style_flags(style_profile)["profile_status"],
        "style_monochrome": style_flags(style_profile)["monochrome_generic"],
        "style_option_frame": style_flags(style_profile)["option_frame"],
        # v5.89: an OPTION canvas defaults to [] (no mark) — an option set is built in one
        # loop with no stem of its own; a mark on an option still needs a declaration.
        "marked_sites": ([] if marked_sites is None and str(role).startswith("option")
                         else None if marked_sites is None else
                         [dict(m) for m in (marked_sites or [])]),
        "stem": (None if stem is None else str(stem)),
        # chem-R / chem-H figure (figure_types.CHEM_R/CHEM_H_OBJECT_TYPES):
        # exempt from ACCENT PRESENCE (Q7b.8 amended), MARK-IFF-NAMED applies.
        "chem": bool(chem),
    }


def series_defaults(n, monochrome=False):
    """n series, each distinct in colour AND linestyle AND marker (Q7b.2)."""
    if n > len(OKABE_ITO):
        raise FiguralError(f"G-FIGSERIES: {n} series exceeds the {len(OKABE_ITO)}-hue "
                           f"palette; split the figure.")
    return [{"id": f"s{i+1}",
             "label": f"Series {i+1}",
             "colour": "#000000" if monochrome else OKABE_ITO[i],
             "linestyle": LINESTYLES[i],
             "marker": MARKERS[i]} for i in range(n)]


# =============================================================================
# Render
# =============================================================================
def _font_plan(spec):
    """Font sizes to request from matplotlib.

    Because S == 1.0 by construction, requested pt == on-page pt and the floor
    is enforceable directly. The one place a pre-inflation is still needed is a
    figure capped at the column width (E-1): then S = C/N < 1 and fonts are
    divided through by it.
    """
    floor = ONPAGE_FLOOR_PT[spec["class"]]
    target = max(float(spec["target_onpage_pt"]), floor)
    d = float(spec["display_in"])
    cap = min(1.0, FIG_COLUMN_IN / d) if d > 0 else 1.0
    inflate = 1.0 / cap
    body = target * inflate
    small = max(floor, target - 1.0) * inflate
    return {
        "font.size": body,
        "axes.titlesize": (target + 1.0) * inflate,
        "axes.labelsize": body,
        "xtick.labelsize": small,
        "ytick.labelsize": small,
        "legend.fontsize": small,
        "_floor": floor,
        "_body": body,
        "_small": small,
    }


def figure_style(spec):
    """rcParams for a figure that will be PLACED at spec['display_in'] inches."""
    fp = _font_plan(spec)
    d = float(spec["display_in"])
    h = FIG_NATIVE_HEADROOM
    # v5.55: the 0.72 is the DEFAULT, not the law. It stays the default so
    # every existing exam renders exactly as before; a spec may declare its
    # own, and render_option_set() gives one aspect to a whole option set.
    asp = spec.get("canvas_aspect") or FIG_CANVAS_ASPECT_DEFAULT
    return {
        "figure.figsize": (d * h, d * h * asp),
        "figure.dpi": FIGURAL_DPI,
        "savefig.dpi": FIGURAL_DPI,
        "font.size": fp["font.size"],
        "axes.titlesize": fp["axes.titlesize"],
        "axes.labelsize": fp["axes.labelsize"],
        "xtick.labelsize": fp["xtick.labelsize"],
        "ytick.labelsize": fp["ytick.labelsize"],
        "legend.fontsize": fp["legend.fontsize"],
        "lines.linewidth": max(FIG_MIN_STROKE_PT, 1.8),
        "lines.markersize": 5,
        "axes.linewidth": 0.9,
        "xtick.major.width": 0.9,
        "ytick.major.width": 0.9,
        # Opaque white: a transparent background renders as invisible text in
        # dark-mode viewers. S10-7 Q2 previously PREFERRED transparent.
        "savefig.transparent": False,
        "savefig.facecolor": "white",
        "figure.facecolor": "white",
        # BANNED: savefig.bbox "tight" — see module docstring.
        "savefig.bbox": "standard",
    }


def render_figure(draw_fn, out_path, spec, palette=None, window=None):
    """
    draw_fn(ax, series, palette) -> None.  Draws ONE visual unit.
    window : v5.55 — an explicit (x0, y0, x1, y1) DATA window to draw in,
        overriding the fitter's own. render_option_set() passes the union
        window of an option set here so every option shares one scale.
    spec : from make_figure_spec(). MUTATED with the measured artefact facts.
    palette : v5.46 — optional hue list overriding OKABE_ITO (the plumbing
        Q7b.1 promised; exam_config wiring stays RESERVED until a rich-colour
        release). None -> OKABE_ITO. Ignored for MONO_REQUIRED classes, which
        always render black.

    The caller MUST place the PNG at exactly spec['display_in'] inches
    (capped to FIG_COLUMN_IN). S10-8 does this; nothing else may.
    """
    # v5.89: a print-true structure / scheme draws itself at fixed printed
    # sizes; matplotlib is never involved (GAP-2026-11-02 F1).
    if _is_native_draw(draw_fn):
        return _render_native(draw_fn, out_path, spec)
    if not _have("matplotlib"):
        raise FiguralError(
            "G-FIGDEP: matplotlib is required to render a figure and is not "
            "installed. Step 0 installs python-docx only. Run:\n  "
            + PIP_INSTALL)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    # v5.80: a question that interrogates a colour renders monochrome —
    # colour IS the examinable content there, so showing it is a leak.
    # v5.89: an exam whose PYQ figures were MEASURED monochrome renders every
    # figure black (series stay distinct by linestyle/marker — Q7b.2).
    mono = (spec["class"] in MONO_REQUIRED or bool(spec.get("colour_content"))
            or spec.get("style_monochrome") is True)
    base = list(palette) if palette else OKABE_ITO
    palette = ["#000000"] * len(base) if mono else base
    style = figure_style(spec)

    # v5.55 FULL BLEED. Classes with no ticks, no axis titles and no legend
    # have nothing for constrained_layout to reserve margin FOR, and that
    # reserved margin was measured at 35% of every option canvas width — the
    # frame sat at 252 of 390 px and the molecule inside it smaller again.
    full_bleed = (spec["class"] in FULL_BLEED_CLASSES
                  or spec.get("role") == "option")
    with plt.rc_context(style):
        if full_bleed:
            fig, ax = plt.subplots(constrained_layout=False)
            fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
            ax.set_axis_off()
        else:
            fig, ax = plt.subplots(constrained_layout=True)
        global _CURRENT_SPEC
        _CURRENT_SPEC = spec          # v5.80: text_ink()/fill_style() declare here
        # v5.80 Q7b.13: a draw_fn takes series ink from series[i]["colour"]
        # (the S8-6 template), not only from `palette`, so a colour-content
        # figure hands the draw_fn a BLACK copy of its series. The DECLARED
        # spec["series"] keeps its hues (G-FIGCVD reads declarations). Scoped
        # to colour_content only — the pre-v5.80 reasoning_glyph path is
        # untouched (G-FIGMONO keeps voiding a coloured glyph).
        _series = spec["series"]
        if spec.get("colour_content") or spec.get("style_monochrome") is True:
            _series = [({**x, "colour": "#000000"} if isinstance(x, dict) else x)
                       for x in (_series or [])]
            # A structure draw_fn blits a pre-rasterised array and reads neither
            # palette nor series: ask it for black atoms directly.
            _sec = getattr(draw_fn, "set_element_colours", None)
            if callable(_sec):
                _sec(False)
        try:
            draw_fn(ax, _series, palette)
        finally:
            _CURRENT_SPEC = None
        if spec.get("math_labels") is True:        # v5.98 OD-P2 — strict maths subject, non-chemistry figure only
            _p1_line_art(ax)
            _p1_math_labels(ax)
        # THE SAFETY NET (v5.55). Measure what was actually drawn, separate
        # overprinted labels, and fit the data window so every mark clears
        # the frame. Runs for every class: a data figure can overprint a
        # legend on a curve exactly as a structure overprints two labels.
        rec = fit_and_deconflict(fig, ax, spec, window=window)
        if full_bleed and not (str(spec.get("role", "")).startswith("option")
                               and spec.get("style_option_frame") is False):
            # The frame is the RENDERER's, drawn last, above every artist.
            # v5.89: omitted when the exam's PYQs were MEASURED unframed.
            # 2026.11.02 B8: that measurement is about OPTION pictures, so it
            # removes the frame of an option canvas only — a problem-role
            # full-bleed figure (reasoning_glyph) keeps its frame.
            draw_frame(ax)
        rec["data_window"] = [float(ax.get_xlim()[0]), float(ax.get_ylim()[0]),
                              float(ax.get_xlim()[1]), float(ax.get_ylim()[1])]
        if spec.get("chem") is not True:            # v5.98 C-E1 — the renderer's own label record (G-FIG-NEED)
            spec["text_labels"] = _p1_text_labels(ax)
        fig.savefig(out_path, dpi=FIGURAL_DPI, facecolor="white",
                    transparent=False)
        plt.close(fig)

    im = Image.open(out_path)
    dpi = im.info.get("dpi", (FIGURAL_DPI, FIGURAL_DPI))[0] or FIGURAL_DPI
    native_in = im.width / dpi
    placed_in = min(float(spec["display_in"]), FIG_COLUMN_IN)

    fp = _font_plan(spec)
    spec["png_px"] = [im.width, im.height]
    spec["png_dpi"] = round(float(dpi))
    spec["placed_in"] = round(placed_in, 4)
    spec["placement_scale"] = round(placed_in / native_in, 4) if native_in else None
    spec["font_pt_native"] = {
        "body": round(fp["_body"], 3),
        "small": round(fp["_small"], 3),
        "floor": fp["_floor"],
    }
    # release 2026.11.24 (C3): the plotted data travel with the figure record, so a value the stem says is read from
    # the figure is checked against what was drawn (blueprint_core.qg_compute, G-NUMERIC-RESOLVE). The writer copies
    # spec['data'] (and an optional 'read_tol', the precision a candidate can read the plot to) into figure_dicts.
    if isinstance(spec.get("series"), list) and spec["series"] and "data" not in spec:
        spec["data"] = {"series": spec["series"]}
    return spec


# =============================================================================
# v5.89 — GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY
# DRAWING STYLE FROM THE EXAM'S OWN PYQs + PRINT-TRUE NATIVE RASTER PATH
# =============================================================================
# WHY. A chemistry structure used to be rasterised by rdkit into a fixed
# 900x700 canvas and blitted into matplotlib axes, so every molecule was scaled
# to fill its box: bond length, line weight and atom-label size were accidents
# of the molecule's shape, option labels printed at ~2.3 pt (real exam 11 pt),
# atoms were coloured where the exam is black-and-white, and a 6x-line-width
# highlight band overprinted O / Br / N / C+ labels. The arithmetic label gate
# could not see any of it because the labels lived inside a picture.
#
# THE CONTRACT. A draw_fn that carries render_mode == 'native_raster' and a
# callable native_png(dpi) (corpus_io.structure_draw_fn / render_scheme called
# with tokens=) is drawn at FIXED PRINTED SIZES: tokens['font_pt'] atom labels,
# tokens['bond_pt'] bonds, tokens['line_pt'] strokes. One token set per role per
# paper, so every structure of a role shares ONE bond length. The PNG carries
# dpi metadata and is placed at its natural width (placement_scale == 1.0),
# except when it is wider than the text column — then it is scaled down only
# while the atom label stays at or above the class floor; below that G-FIGLABEL
# fires and the item enters the repair ladder (never a halt).
#
# STYLE. Step 5 measures FIGURE_STYLE_PROFILE from the exam's PYQ documents
# (analyse_engine.measure_docx_figure_style / aggregate_figure_style) and writes
# it as ONE line into section_rules.md. parse_figure_style_block() below is a
# BYTE-IDENTICAL copy of analyse_engine's writer-side parser (single reader,
# drift-locked in self_test). Generic flags (monochrome, option frame) apply to
# every figure of every exam WHEN MEASURED; with no evidence the non-chemistry
# figures keep today's behaviour exactly, and chemistry structures default to
# monochrome / no frame (owner decision O1, 2026-11-02).
# =============================================================================
CAP_HEIGHT_RATIO = 0.711        # printed cap height / font size (measured, DejaVu)
BOND_FONT_RATIO = 1.44          # bond length / font size (ACS-1996 house ratio)
CAP_STROKE_DEFAULT = 7.0        # cap height / stroke when unmeasured
STRUCTURE_FONT_MAX_PT = 16.0
STRUCTURE_LINE_MIN_PT = 0.5
STRUCTURE_LINE_MAX_PT = 2.0
STYLE_MIN_PICTURES = 10         # a role needs >= this many measured pictures
RDKIT_PIN = "2026.09.1"         # the version every release self-test ran on
PIP_INSTALL_RDKIT_PINNED = ("pip install rdkit==" + RDKIT_PIN
                            + " --break-system-packages")

DEFAULT_STYLE_PROFILE = {
    "schema": 1, "scope_generic": "all", "scope_tokens": "chem-R",
    "evidence": {"pictures": 0, "chem_pictures": 0, "papers": 0,
                 "excluded_low_res": 0, "status": "none"},
    "monochrome": True, "monochrome_by_role": {"problem": None, "option": None},
    "coloured_share": None, "option_frame": False, "option_frame_share": None,
    "option_label_same_paragraph_share": None,
    "problem": None, "option": None, "cap_stroke_pooled": None,
    "abbreviates": None, "abbreviation_labels": [],
    "site_mark_devices": [], "site_mark_lexicon_extra": [],
}


def parse_figure_style_block(text):
    """FIGURE_STYLE_PROFILE dict from section_rules.md text, else None.
    The LAST line that starts with 'FIGURE_STYLE_PROFILE: ' wins; malformed JSON or a
    non-object payload => None. Never raises. Pure, stdlib-only and self-contained ON
    PURPOSE: figural_core carries a byte-identical copy under a drift lock (one shared
    artefact, one reader) — do not make it call a helper or read a module constant."""
    payload = None
    # split on '\n' ONLY: str.splitlines() also breaks on U+0085 / U+2028 / U+2029 (and
    # \x0b \x0c \x1c-\x1e), which may sit inside a JSON string value; a trailing '\r'
    # is JSON whitespace (fuzz 2026-11-02).
    for line in str(text or '').split('\n'):
        if line.startswith('FIGURE_STYLE_PROFILE: '):
            payload = line[len('FIGURE_STYLE_PROFILE: '):]
    if payload is None:
        return None
    try:
        value = json.loads(payload)
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def load_style_profile(source=None):
    """section_rules.md path OR its text OR an already-parsed dict -> profile.

    NEVER raises. A missing file, a legacy section_rules.md without the block
    (every exam before this release) or a malformed block returns a COPY of
    DEFAULT_STYLE_PROFILE with evidence.status 'none' — the defaults are the
    documented behaviour, never a halt (EC-V18)."""
    import copy
    prof = None
    if isinstance(source, dict):
        prof = source
    elif isinstance(source, str):
        txt = source
        if "\n" not in source and len(source) < 4096 and os.path.exists(source):
            try:
                with open(source, encoding="utf-8") as fh:
                    txt = fh.read()
            except OSError:
                txt = ""
        prof = parse_figure_style_block(txt)
    out = copy.deepcopy(DEFAULT_STYLE_PROFILE)
    if isinstance(prof, dict):
        for k, v in prof.items():
            out[k] = v
    ev = out.get("evidence") if isinstance(out.get("evidence"), dict) else {}
    out["evidence"] = {**DEFAULT_STYLE_PROFILE["evidence"], **ev}
    return out


def _profile_status(profile):
    p = profile if isinstance(profile, dict) else {}
    ev = p.get("evidence") if isinstance(p.get("evidence"), dict) else {}
    return str(ev.get("status") or "none")


def style_flags(profile):
    """Generic style flags for EVERY figure class.

    monochrome_generic : True/False only when the profile was MEASURED; None
        otherwise (non-chemistry figures then keep today's colour behaviour).
    option_frame : measured flag; None when unmeasured (matplotlib option
        canvases then keep today's Q10.4 frame; native structures get none).
        2026.11.02 B8: also None when option_frame_share is None — a measured
        profile that saw no option pictures has no evidence about frames, and
        the DEFAULT_STYLE_PROFILE 'option_frame': False must not read as one.
    """
    p = profile if isinstance(profile, dict) else {}       # non-dict -> defaults
    measured = _profile_status(p) == "measured"
    return {
        "profile_status": _profile_status(p),
        "monochrome_generic": (bool(p.get("monochrome")) if measured else None),
        "option_frame": (bool(p.get("option_frame"))
                         if measured and p.get("option_frame_share") is not None
                         else None),
    }


def _pct(d, k):
    """A measured percentile; None when absent, unreadable or non-finite."""
    try:
        v = float((d if isinstance(d, dict) else {}).get(k))
    except (TypeError, ValueError, OverflowError):
        return None
    return v if math.isfinite(v) else None


def _nint(v):
    """Coerce a measured picture count; anything unreadable counts as 0 — including
    'inf' / JSON Infinity / 1e309 (int(inf) raises OverflowError) and nan."""
    try:
        return max(0, int(float(v)))
    except (TypeError, ValueError, OverflowError):
        return 0


def structure_tokens(profile=None, role="problem"):
    """Deterministic print tokens for chemistry structures (chem-R; also the
    matplotlib rc sizes for chem-H). Pure; never raises.

      cap_stroke : pooled p50 when >= STYLE_MIN_PICTURES pictures were
                   measured, else CAP_STROKE_DEFAULT
      font_pt    : role not placement-imposed and measured (n >= min):
                   clamp(cap_p50 / CAP_HEIGHT_RATIO, class floor, 16.0);
                   otherwise ONPAGE_TARGET_PT (10.0)
      line_pt    : clamp(font_pt * CAP_HEIGHT_RATIO / cap_stroke, 0.5, 2.0)
      bond_pt    : BOND_FONT_RATIO * font_pt
    Explanation figures use role 'problem'. monochrome follows the profile when
    measured, and is True with no evidence (owner decision O1)."""
    p = load_style_profile(profile)
    role = "option" if str(role).startswith("option") else "problem"
    floor = ONPAGE_FLOOR_PT["option_canvas" if role == "option" else "schematic"]
    pooled = p.get("cap_stroke_pooled") if isinstance(p.get("cap_stroke_pooled"), dict) else None
    n_all = 0
    for r in ("problem", "option"):
        rr = p.get(r) if isinstance(p.get(r), dict) else None
        n_all += _nint((rr or {}).get("n"))
    cs = _pct(pooled, "p50") if pooled else None
    # a measured cap-height / stroke ratio is plausible only inside [1, 50] (printed
    # structures sit around 5-12); anything else is a measurement artefact -> default
    cap_stroke = (cs if (cs and 1.0 <= cs <= 50.0 and n_all >= STYLE_MIN_PICTURES)
                  else CAP_STROKE_DEFAULT)
    rr = p.get(role) if isinstance(p.get(role), dict) else None
    source = "default"
    font = ONPAGE_TARGET_PT
    measured = _profile_status(p) == "measured"       # never 'measured' tokens from a non-measured profile
    if not measured:
        cap_stroke = CAP_STROKE_DEFAULT
    if (measured and rr and not rr.get("placement_imposed")
            and _nint(rr.get("n")) >= STYLE_MIN_PICTURES):
        cap50 = _pct(rr.get("cap_pt"), "p50")
        if cap50 and cap50 > 0:
            font = min(max(cap50 / CAP_HEIGHT_RATIO, floor), STRUCTURE_FONT_MAX_PT)
            source = "measured"
    line = min(max(font * CAP_HEIGHT_RATIO / cap_stroke, STRUCTURE_LINE_MIN_PT),
               STRUCTURE_LINE_MAX_PT)
    mono = p.get("monochrome")
    mono = True if (_profile_status(p) != "measured" or mono is None) else bool(mono)
    return {"font_pt": round(font, 3), "line_pt": round(line, 3),
            "bond_pt": round(BOND_FONT_RATIO * font, 3), "monochrome": mono,
            "mark_colour": "#000000", "role": role, "source": source,
            "cap_stroke": round(cap_stroke, 3),
            "profile_status": _profile_status(p)}


def native_raster_probe():
    """Feature probe for the native path. Never raises.
    -> {'available': bool, 'missing': [...], 'rdkit_version': str|None}"""
    missing = []
    ver = None
    Chem = _try_import("rdkit.Chem")
    if Chem is None:
        return {"available": False, "missing": ["rdkit"], "rdkit_version": None}
    rdkit = _try_import("rdkit")
    ver = getattr(rdkit, "__version__", None)
    try:
        from rdkit.Chem.Draw import rdMolDraw2D
        o = rdMolDraw2D.MolDraw2DCairo(10, 10).drawOptions()
        for attr in ("fixedBondLength", "fixedFontSize", "useBWAtomPalette",
                     "scaleBondWidth", "multipleBondOffset"):
            if not hasattr(o, attr):
                missing.append(f"drawOptions.{attr}")
    except Exception as e:                                     # noqa: BLE001
        missing.append(f"MolDraw2DCairo ({type(e).__name__})")
    ab = _try_import("rdkit.Chem.rdAbbreviations")
    if ab is None or not hasattr(ab, "CondenseAbbreviationSubstanceGroups"):
        missing.append("rdAbbreviations.CondenseAbbreviationSubstanceGroups")
    if _try_import("PIL.ImageDraw") is None:
        missing.append("PIL")
    return {"available": not missing, "missing": missing, "rdkit_version": ver}


def ensure_native_raster(install=True):
    """Probe; if a feature is missing run the PINNED rdkit install ONCE and
    probe again. No network / no wheel / failed install all read the same as
    'still missing'. NEVER raises, NEVER halts: unavailable means Create uses
    the legacy path and every chem figure carries the AMBER footer note
    'renderer degraded' (S10-7C C8 doctrine)."""
    st = native_raster_probe()
    if st["available"] or not install:
        st["installed"] = False
        return st
    import subprocess
    import sys as _sys
    try:
        subprocess.run([_sys.executable, "-m", "pip", "install", "-q",
                        "rdkit==" + RDKIT_PIN, "--break-system-packages"],
                       check=False, timeout=600,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:                                          # noqa: BLE001
        pass
    import importlib
    for m in [k for k in list(_sys.modules) if k == "rdkit" or k.startswith("rdkit.")]:
        _sys.modules.pop(m, None)
    importlib.invalidate_caches()
    st = native_raster_probe()
    st["installed"] = True
    return st


def is_native(spec):
    return (spec or {}).get("render_mode") == "native_raster"


def _is_native_draw(draw_fn):
    return (getattr(draw_fn, "render_mode", None) == "native_raster"
            and callable(getattr(draw_fn, "native_png", None)))


def option_identities(draw_fns):
    """v5.90 (GAP-2026-11-03 G01 R1.1): re-perceived identity per draw from its
    .canonical (blueprint_core.structure_identity / reaction_identity); None when the
    draw carries no .canonical, the engine is unavailable, or the SMILES does not parse.
    Never raises."""
    bc = _try_import("blueprint_core")
    out = []
    for fn in draw_fns or []:
        c = getattr(fn, "canonical", None)
        if bc is None or not isinstance(c, str) or not c.strip() or getattr(fn, "identity_exempt", False):
            out.append(None)                                   # exempt: a conformer / projection set
            continue
        try:
            out.append(bc.reaction_identity(c) if c.count(">") == 2 else bc.structure_identity(c))
        except Exception:                                      # noqa: BLE001
            out.append(None)
    return out


def assert_option_identities(draw_fns):
    """v5.90 (G01 R1.2): FiguralError when two draws of one option set are ONE entity.
    Same message as corpus_io.OptionIdentityError (ladder entry R2o). Returns ids."""
    ids = option_identities(draw_fns)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            if ids[i] is not None and ids[i] == ids[j]:
                raise FiguralError(
                    f"LADDER-REPAIR R2o G-OPTDISTINCT: options {i + 1} and {j + 1} are ONE entity "
                    f"({ids[i]}) — regenerate the distractor (never the key); visual "
                    f"difference does not make two options different (GAP-2026-11-03 G01).")
    return ids


_NATIVE_META_KEYS = ("highlight_bands", "overprint_px", "marks_drawn", "marks_failed",
                     "abbreviations", "cross_note", "reflowed", "rows_after_reflow",
                     "overflow", "reagent_lines_moved_to_stem", "converted_from_highlight",
                     "depictor", "label_boxes_px")


def _shift_native_meta(meta, ox, oy):
    """Translate every pixel coordinate of a native meta record by (ox, oy).
    Never raises: a non-dict meta reads as {} and malformed entries are kept as is."""
    m = dict(meta) if isinstance(meta, dict) else {}
    if not (ox or oy):
        return m

    def _box(b):
        try:
            return [b[0] + ox, b[1] + oy, b[2] + ox, b[3] + oy] if isinstance(b, (list, tuple)) and len(b) == 4 else b
        except TypeError:                                     # non-numeric entries: left as is
            return b

    def _pt(q):
        try:
            if isinstance(q, (list, tuple)) and len(q) >= 2:
                p = [q[0] + ox, q[1] + oy]
                return tuple(p) if isinstance(q, tuple) else p   # container kept
            return q
        except TypeError:
            return q

    def _seg(e):
        if isinstance(e, (list, tuple)) and len(e) == 2:
            p = [_pt(e[0]), _pt(e[1])]
            return tuple(p) if isinstance(e, tuple) else p
        return e
    if isinstance(m.get("label_boxes_px"), list):
        m["label_boxes_px"] = [_box(b) for b in m["label_boxes_px"]]
    for key in ("marks_drawn", "marks_failed"):
        if isinstance(m.get(key), list):
            out = []
            for mk in m[key]:
                mk = dict(mk) if isinstance(mk, dict) else mk
                if isinstance(mk, dict):
                    if "bbox_px" in mk:
                        mk["bbox_px"] = _box(mk["bbox_px"])
                    # malformed endpoint entries are carried unchanged, never raised
                    for _ek in ("bond_px_endpoints",):
                        if isinstance(mk.get(_ek), list):
                            mk[_ek] = [_pt(q) for q in mk[_ek]]
                    if isinstance(mk.get("bold_line_endpoints"), list):   # [[p0, p1], ...]
                        mk["bold_line_endpoints"] = [_seg(e) for e in mk["bold_line_endpoints"]]
                out.append(mk)
            m[key] = out
    return m


def _frame_png(png_bytes, line_px, pad_px, mode="L"):
    """Draw a thin frame around a native canvas (only when the exam's PYQs
    frame their options — FIGURE_STYLE_PROFILE.option_frame).
    2026.11.02 B6: mode "L" (monochrome tokens — unchanged) or "RGB" (a
    colour token set keeps its colour; the frame is black either way)."""
    import io
    from PIL import Image, ImageDraw
    im = Image.open(io.BytesIO(png_bytes))
    dpi = im.info.get("dpi", (FIGURAL_DPI, FIGURAL_DPI))
    im = im.convert(mode)
    W, H = im.width + 2 * pad_px, im.height + 2 * pad_px
    c = Image.new(mode, (W, H), 255 if mode == "L" else (255, 255, 255))
    c.paste(im, (pad_px, pad_px))
    d = ImageDraw.Draw(c)
    for k in range(max(1, line_px)):
        d.rectangle([k, k, W - 1 - k, H - 1 - k], outline=0 if mode == "L" else (0, 0, 0))
    b = io.BytesIO()
    c.save(b, "PNG", dpi=dpi)
    return b.getvalue()


def _apply_native(spec, png_bytes, natural_w_in, meta, out_path, tokens):
    """Write the native PNG and record the facts every gate reads."""
    from PIL import Image
    import io
    with open(out_path, "wb") as fh:
        fh.write(png_bytes)
    im = Image.open(io.BytesIO(png_bytes))
    dpi = im.info.get("dpi", (FIGURAL_DPI, FIGURAL_DPI))[0] or FIGURAL_DPI
    native_in = im.width / float(dpi)
    placed = min(native_in, FIG_COLUMN_IN)
    scale = placed / native_in if native_in else None
    atom = float(meta.get("atom_label_pt") or tokens.get("font_pt") or ONPAGE_TARGET_PT)
    text = float(meta.get("reagent_text_pt") or atom)
    small = min(atom, text)
    floor = ONPAGE_FLOOR_PT.get(spec.get("class"), min(ONPAGE_FLOOR_PT.values()))
    spec["render_mode"] = "native_raster"
    spec["tokens"] = {k: tokens.get(k) for k in ("font_pt", "line_pt", "bond_pt",
                                                  "monochrome", "mark_colour",
                                                  "role", "source", "cap_stroke",
                                                  "profile_status")}
    spec["natural_width_in"] = round(native_in, 4)
    spec["display_in"] = round(native_in, 4)
    spec["placed_in"] = round(placed, 4)
    spec["png_px"] = [im.width, im.height]
    spec["png_dpi"] = round(float(dpi))
    spec["placement_scale"] = round(scale, 4) if scale else None
    spec["font_pt_native"] = {"body": round(atom, 3), "small": round(small, 3),
                              "atom_label": round(atom, 3), "floor": floor}
    spec["native_meta"] = {k: meta.get(k) for k in _NATIVE_META_KEYS if k in meta}
    spec["native_meta"].setdefault("highlight_bands", 0)
    spec["native_meta"].setdefault("overprint_px", 0)
    # A native canvas IS the ink crop + margin: the fit record states that fact
    # so the shared-window and set gates read one uniform shape.
    spec["fit"] = {"render_mode": "native", "status": "OK",
                   "clearance_in": None, "collisions_after": 0,
                   "content_bbox_px": [0, 0, im.width - 1, im.height - 1],
                   "axes_bbox_px": [0, 0, im.width - 1, im.height - 1],
                   "axis_on": False, "data_window": [0.0, 0.0, float(im.width),
                                                     float(im.height)]}
    return spec


def _render_native(draw_fn, out_path, spec):
    tokens = dict(getattr(draw_fn, "tokens", None) or spec.get("tokens") or {})
    # Q7b.13 / measured monochrome: a stem that interrogates colour, or an exam measured
    # monochrome, renders black on the native path too (as the matplotlib path and the
    # native option-set path already do) — colour must never answer the question.
    if (spec.get("colour_content") or spec.get("style_monochrome") is True) \
            and tokens.get("monochrome") is False and callable(getattr(draw_fn, "set_element_colours", None)):
        draw_fn.set_element_colours(False)
        tokens["monochrome"] = True
        spec["element_colours"] = "black"
    png, w_in, meta = draw_fn.native_png(dpi=FIGURAL_DPI)
    meta = dict(meta or {})
    if (str(spec.get("role", "")).startswith("option")
            and spec.get("style_option_frame") is True):
        import io
        from PIL import Image
        k = FIGURAL_DPI / 72.0
        pad = int(round(0.3 * float(tokens.get("bond_pt") or 14.4) * k))
        png = _frame_png(png, int(round(float(tokens.get("line_pt") or 1.0) * k)), pad,
                         mode=_native_mode(tokens))
        meta = _shift_native_meta(meta, pad, pad)               # coordinates in the framed canvas
        w_in = Image.open(io.BytesIO(png)).width / float(FIGURAL_DPI)   # the framed width
    return _apply_native(spec, png, w_in, meta, out_path, tokens)


def _native_mode(tokens):
    """PIL mode a native canvas is composed in: "L" for monochrome tokens (the
    default, byte-identical to v5.89) and "RGB" only when the token set is
    explicitly NOT monochrome (2026.11.02 B6: colour was silently discarded)."""
    return "RGB" if (tokens or {}).get("monochrome") is False else "L"


def _render_native_option_set(draw_fns, out_paths, specs):
    """Uniform canvas for a native option set: every option at the SAME tokens
    (one bond length), centred on a canvas = max width x max height. Replaces
    the matplotlib shared-window pass for native draws; G-FIGOPTUNIF,
    G-FIGOPTWINDOW and assert_uniform_options hold by construction."""
    import io
    from PIL import Image
    toks = [dict(getattr(fn, "tokens", None) or {}) for fn in draw_fns]
    keyset = [(t.get("font_pt"), t.get("line_pt"), t.get("bond_pt"),
               t.get("monochrome")) for t in toks]
    if len(set(keyset)) != 1:
        raise FiguralError("G-FIGOPTWINDOW: native option set drawn with differing "
                           f"tokens {sorted(set(map(str, keyset)))}; one token set per "
                           "option set is mandatory (one bond length).")
    mode = _native_mode(toks[0])
    decision = "black"
    if mode == "RGB":
        # 2026.11.02 B6 — Q7b.14 ONE element-colour decision for the whole set,
        # exactly as the matplotlib path makes it: options that differ in which
        # coloured elements they carry (or a colour-content question, or an
        # author who drew some options black) render EVERY option black, so
        # heteroatom colour can never single an option out. The decision only
        # ever downgrades to black; it never recolours an authored black draw.
        if any(s.get("colour_content") for s in specs):
            for s in specs:
                s["colour_content"] = True
        _elem = [getattr(fn, "coloured_elements", None) for fn in draw_fns]
        _modes = {bool(getattr(fn, "element_colours", True)) for fn in draw_fns}
        _uniform = (all(e is not None for e in _elem)
                    and len({frozenset(e) for e in _elem}) == 1 and len(_modes) == 1)
        if all(e is None for e in _elem) and not any(s.get("colour_content") for s in specs):
            decision = "uniform"            # not structures: nothing to decide (as matplotlib)
        elif not _uniform or any(s.get("colour_content") for s in specs):
            for fn in draw_fns:
                _set = getattr(fn, "set_element_colours", None)
                if callable(_set):
                    _set(False)
            decision = "black"
        else:
            decision = "black" if _modes == {False} else "uniform"
    rendered = []
    for fn in draw_fns:
        png, w_in, meta = fn.native_png(dpi=FIGURAL_DPI)
        rendered.append((Image.open(io.BytesIO(png)).convert(mode), dict(meta or {})))
    W = max(im.width for im, _ in rendered)
    H = max(im.height for im, _ in rendered)
    for (im, meta), p, s, t in zip(rendered, out_paths, specs, toks):
        c = Image.new(mode, (W, H), 255 if mode == "L" else (255, 255, 255))
        ox, oy = (W - im.width) // 2, (H - im.height) // 2
        c.paste(im, (ox, oy))
        b = io.BytesIO()
        c.save(b, "PNG", dpi=(FIGURAL_DPI, FIGURAL_DPI))
        png = b.getvalue()
        if s.get("style_option_frame") is True:
            k = FIGURAL_DPI / 72.0
            pad = int(round(0.3 * float(t.get("bond_pt") or 14.4) * k))
            png = _frame_png(png, int(round(float(t.get("line_pt") or 1.0) * k)), pad, mode=mode)
            ox, oy = ox + pad, oy + pad
        # every pixel coordinate the gates read is in the FINAL canvas (centring + frame
        # pad), and the natural width is the FINAL PNG's — never the pre-frame width,
        # which would place a framed canvas smaller than its designed print size.
        meta = _shift_native_meta(meta, ox, oy)
        _final_w = Image.open(io.BytesIO(png)).width
        _apply_native(s, png, _final_w / float(FIGURAL_DPI), meta, p, t)
        # truthful record: monochrome tokens are black; a colour set records the
        # set decision above (B6 — it used to say "uniform" over a greyscale PNG)
        s["element_colours"] = "black" if mode == "L" else decision
        s["fit"]["window_shared"] = True
    return specs


def write_spec_sidecar(spec, png_path):
    """Sidecar next to the PNG. The audit reads this; it is the FigureSpec."""
    p = os.path.splitext(png_path)[0] + ".figspec.json"
    with open(p, "w") as fh:
        json.dump(spec, fh, indent=1, sort_keys=True)
    return p


_P1_GREEK_TEX = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "ε": "epsilon", "ζ": "zeta", "η": "eta",
                 "θ": "theta", "ι": "iota", "κ": "kappa", "λ": "lambda", "μ": "mu", "ν": "nu", "ξ": "xi", "π": "pi",
                 "ρ": "rho", "σ": "sigma", "τ": "tau", "υ": "upsilon", "φ": "phi", "ϕ": "phi", "χ": "chi",
                 "ψ": "psi", "ω": "omega", "Γ": "Gamma", "Δ": "Delta", "Θ": "Theta", "Λ": "Lambda", "Ξ": "Xi",
                 "Π": "Pi", "Σ": "Sigma", "Φ": "Phi", "Ψ": "Psi", "Ω": "Omega", "ϑ": "vartheta"}
_P1_SYMBOL_LABEL = re.compile(r"^([A-Za-z\u0370-\u03ff\u03d1\u03d5])(?:_?([0-9\u2080-\u2089]{1,3}))?('{0,2})$")
_P1_SUBDIG = {chr(0x2080 + i): str(i) for i in range(10)}


def _p1_text_labels(ax):
    """v5.98 C-E1: the visible, non-empty text strings drawn on the axes, in draw order (Annotations are in ax.texts).
    Never raises."""
    try:
        return [t.get_text().strip() for t in ax.texts
                if t.get_visible() and str(t.get_text() or "").strip()]
    except Exception:                                        # noqa: BLE001
        return []


def _p1_math_labels(ax):
    """v5.98 OD-P2: a single-symbol label (m₁, θ, A, x', v_2) becomes matplotlib mathtext italic ($m_{1}$,
    $\\theta$); any other text (a value, a word, an existing $…$) is left as drawn. Never raises."""
    try:
        for t in ax.texts:
            raw = str(t.get_text() or "").strip()
            m = _P1_SYMBOL_LABEL.match(raw)
            if not raw or raw.startswith("$") or not m:
                continue
            base = m.group(1)
            base = "\\" + _P1_GREEK_TEX[base] if base in _P1_GREEK_TEX else base
            sub = "".join(_P1_SUBDIG.get(c, c) for c in (m.group(2) or ""))
            t.set_text("$" + base + ("_{" + sub + "}" if sub else "") + m.group(3) + "$")
    except Exception:                                        # noqa: BLE001
        pass


def _p1_line_art(ax):
    """v5.98 OD-P2: black line art — lines and text black, coloured fills to their own grey (shading contrast is kept,
    hue is removed), white / transparent fills untouched. Never raises."""
    try:
        from matplotlib.colors import to_rgba as _rgba

        def _grey(c):
            r, g, b, a = _rgba(c)
            if a == 0 or min(r, g, b) > 0.94:
                return (r, g, b, a)
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            return (lum, lum, lum, a)
        for ln in ax.lines:
            ln.set_color("black")
            mfc = ln.get_markerfacecolor()
            if mfc not in ("none", None):
                ln.set_markerfacecolor(_grey(mfc))
        for p in ax.patches:
            ec = p.get_edgecolor()
            if ec is not None and len(ec) == 4 and ec[3] > 0:
                p.set_edgecolor("black")
            p.set_facecolor(_grey(p.get_facecolor()))
        for col in ax.collections:
            fc = col.get_facecolor()
            if len(fc):
                col.set_facecolor([_grey(c) for c in fc])
            ec = col.get_edgecolor()
            if len(ec):
                col.set_edgecolor([("black" if c[3] > 0 else c) for c in ec])
        for t in ax.texts:
            t.set_color("black")
    except Exception:                                        # noqa: BLE001
        pass


def alt_text(spec):
    """G-FIGALT. Every drawing carries wp:docPr/@descr naming the question,
    the class and the quantities plotted. v5.98 (C-S5): spec['alt_plain'] True -> the same sentence WITHOUT the
    internal class name (and without placeholder 'series N' names), followed by spec['description'] — set only by
    blueprint_core.mt_figure_style for a non-chemistry figure; every other spec reads exactly as v5.97."""
    if spec.get("alt_plain") is True:
        ax0 = spec.get("axes") or {}

        def _ax0(k):
            a = ax0.get(k) or {}
            t, u = a.get("title"), a.get("units")
            return f"{t} ({u})" if t and u else (t or "")
        x0, y0 = _ax0("x"), _ax0("y")
        q0 = f" {y0} against {x0}." if (x0 and y0) else ""
        nm0 = ", ".join(n for n in (str(s.get("label", s.get("id", ""))) for s in (spec.get("series") or [])
                                    if isinstance(s, dict))
                        if n and not re.fullmatch(r"(?i)series\s*\d+", n))
        k0 = f" Series: {nm0}." if nm0 else ""
        d0 = str(spec.get("description") or "").strip()
        return (f"Question {spec.get('question', '?')} {spec.get('role', 'problem')} figure.{q0}{k0}"
                + (f" {d0}" if d0 else "")).strip()
    ax = spec.get("axes") or {}
    def _ax(k):
        a = ax.get(k) or {}
        t, u = a.get("title"), a.get("units")
        return f"{t} ({u})" if t and u else (t or "")
    x, y = _ax("x"), _ax("y")
    quant = f" {y} against {x}." if (x and y) else ""
    names = ", ".join(s.get("label", s.get("id", ""))
                      for s in (spec.get("series") or []))
    key = f" Series: {names}." if names else ""
    return (f"Question {spec.get('question','?')} "
            f"{spec.get('role','problem')} figure, "
            f"class {_class_of(spec)}.{quant}{key}").strip()


# =============================================================================
# Colour-vision arithmetic — pinned so G-FIGCVD is reproducible
# =============================================================================
# GAP-R2 left the hue-extraction method unstated, and independent
# re-measurement of the same exhibits produced 55/65/91 % collapse against its
# reported 42/50/51 %. Same direction, different number. A HARD gate cannot
# rest on an unstated method, so every constant below is normative.
CVD_QUANT = 32          # RGB cube quantisation step
CVD_MIN_AREA = 0.0008   # a hue must cover >=0.08 % of the image to count
CVD_SAT_MIN = 60        # channel spread required to count as a hue at all
DEUT_MIN_SEP = 60.0     # summed channel units after the deuteranope transform
# NO LUMINANCE THRESHOLD. GAP-R2 §7.3.3 demanded >=20/255 luminance separation AND
# a CVD-safe palette, while §7.3.1 mandated Okabe-Ito. Those clauses are mutually
# unsatisfiable: measured over the 10 pairs of the first five Okabe-Ito hues,
# the deuteranope clause passes 10/10 and the luminance clause fails 3/10
# (blue/bluish-green 18.6, vermillion/bluish-green 13.0, purple/orange 11.0).
# Okabe-Ito is CVD-safe by design; it was never greyscale-LUMINANCE-safe, and no
# 8-hue palette can be both. Greyscale survival is delivered by Q7b.2 REDUNDANT
# ENCODING and gated by G-FIGSERIES. Gating it again on luminance made G-FIGCVD
# fire 569 times across 144 conformant figures — a gate that flags its own
# mandated palette is not a gate.
LUMA_ADVISORY_SEP = 12.0  # advisory only, never a failure


def _luma(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _deuteranope(c):
    r, g, b = c
    return (0.625 * r + 0.375 * g,
            0.700 * r + 0.300 * g,
            0.300 * g + 0.700 * b)


def dominant_hues(png_path):
    """Normative hue extraction. Returns a list of quantised RGB tuples.
    Returns None (not []) when pixel tooling is unavailable, so callers can
    tell "no hues found" apart from "could not look"."""
    np = _try_import("numpy")
    _pil = _try_import("PIL.Image")
    if np is None or _pil is None:
        return None
    Image = _pil
    a = np.array(Image.open(png_path).convert("RGB")).reshape(-1, 3).astype(int)
    sat = a.max(1) - a.min(1)
    sel = a[sat > CVD_SAT_MIN]
    if len(sel) < 50:
        return []
    q = (sel // CVD_QUANT) * CVD_QUANT
    vals, counts = np.unique(q, axis=0, return_counts=True)
    keep = vals[counts > max(30, CVD_MIN_AREA * len(a))]
    return [tuple(int(x) for x in v) for v in keep]


def coloured_fraction(png_path):
    """Fraction of visible pixels carrying any chroma. None if unavailable."""
    np = _try_import("numpy")
    _pil = _try_import("PIL.Image")
    if np is None or _pil is None:
        return None
    Image = _pil
    a = np.array(Image.open(png_path).convert("RGBA"))
    vis = a[..., 3] > 16
    rgb = a[..., :3].astype(int)
    sat = rgb.max(2) - rgb.min(2)
    return float(((sat > 25) & vis).sum()) / max(int(vis.sum()), 1)


# =============================================================================
# LAYOUT FIT + LABEL DECONFLICT  (v5.55 — GAP-2026-08-19-FIGFIT)
#
# WHY THIS EXISTS. Through v5.54 every figure gate in this engine measured
# METADATA — canvas pixels, DPI, placement scale, requested font points,
# declared hues. NOTHING measured WHERE THE INK LANDED. The consequence,
# measured on IIT_JAM_CHEMISTRY Mock01 (42 delivered drawings):
#     • 3 of 24 option canvases had ink OUTSIDE the drawn frame (up to 4.06%
#       of the image's ink) — atom labels hanging off the left edge, so the
#       frame reads as cutting the structure in half;
#     • 10 of 24 option canvases had content within 12 px (0.04 in) of the
#       frame, several with a white label bbox punching a visible hole in it;
#     • label-on-label collisions (two CH3 groups overprinted) on Newman
#       projections, unreadable at the 1.3 in display size;
#     • the frame occupied 252 of 390 canvas px (64.6% of width), and the ink
#       inside it a fraction of that again — median problem-figure ink bbox was
#       29.6% of its canvas area, so ~70% of every figure's page area was white;
#     • one problem figure (q27) used 33% of the canvas width and 97% of its
#       height, because the canvas aspect was hardcoded 0.72 landscape while
#       the molecule was portrait.
# EVERY ONE OF THOSE FIGURES PASSED EVERY GATE. They were conformant and
# unreadable, which is the exact failure shape CLAUDE.md calls out: the defect
# was SILENT.
#
# THE ROOT CAUSE IS ARCHITECTURAL, NOT COSMETIC. draw_fn is authored per
# question at generation time. Layout correctness was therefore delegated to
# hand-written drawing code, once per question, across ~200 exams, with no
# safety net and no measurement. Authoring discipline does not scale to that;
# a renderer-side invariant does. This block is that invariant: after draw_fn
# returns and BEFORE the artefact is saved, the renderer measures every
# artist's true rendered extent, resolves label collisions, fits the data
# window so all ink sits inside the frame with a mandated clearance, and
# records what it did into the FigureSpec so the gates can check it as
# ARITHMETIC (Q9.6 doctrine — never as pixel connected components).
#
# THE FRAME BELONGS TO THE RENDERER. Through v5.54 draw_fn drew its own border
# box, so a label with a white bbox drawn afterwards could erase a segment of
# it. The frame is now drawn HERE, last, at axes-fraction coordinates with
# zorder above every content artist. A label can no longer punch a hole in it,
# and it can no longer land in the middle of the canvas leaving a dead margin.
# =============================================================================

# Ink must clear the frame by this much AT DISPLAY SIZE. 0.05 in at 300 dpi is
# 15 px on the native canvas — comfortably above the 1.4 pt frame stroke (5.8
# px) so the clearance is visible, not merely arithmetic.
FIG_MIN_CLEARANCE_IN = 0.05
# Label-to-label and label-to-stroke breathing room at display size.
FIG_LABEL_PAD_IN = 0.020
# A label may be nudged this far from its authored anchor before the renderer
# stops moving it and reports a residual instead. Beyond this the label is no
# longer identifying the atom/vertex it was attached to, and a silently
# re-attached label is worse than a reported collision.
FIG_LABEL_MAX_SHIFT_IN = 0.10
# Relaxation passes. Measured: chemistry option canvases converge in 2-4.
FIG_FIT_MAX_PASSES = 8
# Residual overlap tolerated between two label boxes, as a fraction of the
# smaller box's area. Antialiased glyph boxes touch at 0 penetration; 2% is
# below visual detectability at 300 dpi and above float noise.
FIG_COLLIDE_TOL = 0.02
# Canvas aspect (height/width). The 0.72 of v5.33-v5.54 is retained as the
# DEFAULT so every un-regenerated exam renders byte-comparably, but it is no
# longer hardcoded: the fitter may propose a content-driven aspect within this
# band, and an option SET always shares one.
FIG_CANVAS_ASPECT_DEFAULT = 0.72
FIG_CANVAS_ASPECT_MIN = 0.55
FIG_CANVAS_ASPECT_MAX = 1.30
# Classes whose axes carry no ticks/titles and must therefore fill the canvas
# edge to edge. constrained_layout's default margins are pure waste for these
# and were most of the 64.6% frame-to-canvas ratio measured above.
FULL_BLEED_CLASSES = ("option_canvas", "reasoning_glyph")


def _renderer(fig):
    fig.canvas.draw()
    return fig.canvas.get_renderer()


def _visible_artists(ax):
    """Every artist that puts ink on an option/schematic canvas.

    Deliberately NOT ax.get_children() wholesale: the axes patch (background)
    and the spines are container chrome, not content, and including them makes
    the content bbox always exactly the axes bbox — which is how a fit check
    can be written and still measure nothing.

    v5.57 GAP-2026-08-20-FIGURAL-INK-CENSUS. Through v5.56 the census read
    ax.texts / ax.lines / ax.patches / ax.collections / ax.images and dropped
    any Text whose string was empty. Two kinds of ink were therefore INVISIBLE
    to the fitter: (a) an Annotation's ARROW — `ax.annotate('', xy=A, xytext=B,
    arrowprops=...)` is a common bond/arrow idiom, its arrow_patch is a CHILD
    of the Annotation (never in ax.patches), and the empty string removed the
    Annotation itself; (b) anything reached only through ax.artists / tables /
    legend. The fitter then centred the window on the ink it could see and
    CLIPPED the rest at the frame, recorded clearance >= floor, status OK, and
    every gate stayed green — a substituent bond ran off the canvas with no
    label (delivered paper, Q44). The census now walks the axes' children and
    adds an Annotation's arrow_patch explicitly; g_figink() (below) then proves
    on the SAVED PIXELS that no ink lies outside what the census measured.
    """
    out = []
    seen = set()

    def _add(kind, a):
        if id(a) in seen:
            return
        seen.add(id(a))
        out.append((kind, a))

    chrome = {id(ax.patch)} | {id(sp) for sp in ax.spines.values()} | \
             {id(ax.xaxis), id(ax.yaxis)}
    for t in list(ax.texts):
        if not t.get_visible():
            continue
        if (t.get_text() or "").strip():
            _add("text", t)
        # v5.57 — an Annotation's arrow is ink even when its text is empty.
        ap = getattr(t, "arrow_patch", None)
        if ap is not None and ap.get_visible():
            _add("stroke", ap)
    for ln in list(ax.lines):
        if ln.get_visible():
            _add("stroke", ln)
    for p in list(ax.patches):
        if p.get_visible() and not getattr(p, "_fc_is_frame", False):
            _add("stroke", p)
    for c in list(ax.collections):
        if c.get_visible():
            _add("stroke", c)
    for im in list(ax.images):
        if im.get_visible():
            _add("stroke", im)
    # v5.57 — everything else a draw_fn can attach (ax.artists: AnnotationBbox,
    # OffsetImage, free Line2D/Text added via add_artist on older matplotlib;
    # tables; a legend). Chrome is excluded by identity, never by type.
    for a in list(getattr(ax, "artists", [])) + list(getattr(ax, "tables", [])):
        if a is not None and a.get_visible() and id(a) not in chrome \
                and not getattr(a, "_fc_is_frame", False):
            _add("stroke", a)
    lg = getattr(ax, "legend_", None)
    if lg is not None and lg.get_visible():
        _add("stroke", lg)
    return out


def _extent(a, rend):
    try:
        bb = a.get_window_extent(renderer=rend)
    except TypeError:
        bb = a.get_window_extent()
    except Exception:
        return None
    if bb is None or (bb.width <= 0 and bb.height <= 0):
        return None
    if bb.width <= 0 or bb.height <= 0:
        # v5.57 — a DEGENERATE box is still ink. A Patch's extent is its path,
        # with no stroke width added, so an axis-parallel bond drawn as a
        # FancyArrowPatch (the annotate idiom) reports zero height and was
        # rejected here outright — which is how the census lost it. Pad by
        # half the stroke width in pixels and keep it.
        from matplotlib.transforms import Bbox
        try:
            lw_pt = float(a.get_linewidth())
        except Exception:
            lw_pt = 1.0
        try:
            dpi = float(a.figure.dpi)
        except Exception:
            dpi = 100.0
        pad = max(lw_pt * dpi / 72.0 / 2.0, 0.5)
        bb = Bbox.from_extents(bb.x0 - pad, bb.y0 - pad, bb.x1 + pad, bb.y1 + pad)
    return bb


def _union_display_bbox(ax, rend):
    from matplotlib.transforms import Bbox
    boxes = []
    for _kind, a in _visible_artists(ax):
        bb = _extent(a, rend)
        if bb is not None:
            boxes.append(bb)
    if not boxes:
        return None
    return Bbox.union(boxes)


def _pad_bbox(bb, pad):
    from matplotlib.transforms import Bbox
    return Bbox.from_extents(bb.x0 - pad, bb.y0 - pad, bb.x1 + pad, bb.y1 + pad)


def _overlap_frac(b1, b2):
    """Intersection area / smaller area. 0.0 when disjoint."""
    ix = min(b1.x1, b2.x1) - max(b1.x0, b2.x0)
    iy = min(b1.y1, b2.y1) - max(b1.y0, b2.y0)
    if ix <= 0 or iy <= 0:
        return 0.0
    inter = ix * iy
    small = max(min(b1.width * b1.height, b2.width * b2.height), 1e-9)
    return float(inter / small)


def _move_text_display(t, dx, dy):
    """Translate a Text by (dx, dy) DISPLAY px through its own transform.

    Works for transData, transAxes or a blended transform without the caller
    needing to know which — the label stays in whatever space its author
    anchored it in, which is what keeps it attached to its atom when the data
    window is subsequently rescaled.
    """
    tr = t.get_transform()
    x, y = tr.transform(t.get_position())
    nx, ny = tr.inverted().transform((x + dx, y + dy))
    t.set_position((float(nx), float(ny)))


def _axes_display_box(ax, rend):
    return ax.get_window_extent(renderer=rend)


def content_data_window(ax, rend, pad_px=0.0):
    """Union of every artist's RENDERED extent, expressed in DATA coordinates.

    This is the measurement the engine did not previously take. A text's extent
    is font-metric dependent and cannot be derived from the data it annotates,
    which is precisely why an author-side rule ("place labels 0.18 units out")
    cannot guarantee fit and a renderer-side measurement can.
    """
    bb = _union_display_bbox(ax, rend)
    if bb is None:
        return None
    bb = _pad_bbox(bb, pad_px)
    inv = ax.transData.inverted()
    (x0, y0) = inv.transform((bb.x0, bb.y0))
    (x1, y1) = inv.transform((bb.x1, bb.y1))
    return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def _aspect_locked(ax):
    """True when the axes enforces a data-unit aspect (set_aspect('equal') or a
    number; imshow() sets it). 'auto' — every ordinary chart — is NOT locked."""
    try:
        return ax.get_aspect() != "auto"
    except Exception:
        return True


def apply_data_window(ax, win, box_aspect):
    """Set xlim/ylim to a window that CONTAINS win.

    ASPECT-LOCKED axes (schematics, imshow structures): the window is grown so
    (y-range / x-range) in data units == the axes box aspect, so an equal-aspect
    axes needs no further adjustment and matplotlib never silently re-expands a
    limit behind the fitter's back. Unchanged since v5.55.

    'auto' axes (v5.81 — GAP-2026-08-30-FITTER-ASPECT): the window is applied
    AS GIVEN. Forcing a data-unit aspect on a chart whose y spans 70 units and
    x spans 4 widened x by ~17x and collapsed the bars into a sliver — every
    unequal-range data chart since v5.55. On an 'auto' axes matplotlib maps any
    window onto the box, so there is nothing to force."""
    x0, y0, x1, y1 = win
    if not _aspect_locked(ax):
        lx, hx_ = min(x0, x1), max(x0, x1)
        ly, hy_ = min(y0, y1), max(y0, y1)
        if hx_ - lx < 1e-9:                 # degenerate window: never hand
            lx, hx_ = lx - 1e-9, hx_ + 1e-9   # matplotlib identical limits
        if hy_ - ly < 1e-9:
            ly, hy_ = ly - 1e-9, hy_ + 1e-9
        # An inverted axis (depth profiles, ranks) stays inverted.
        ax.set_xlim((hx_, lx) if ax.xaxis_inverted() else (lx, hx_))
        ax.set_ylim((hy_, ly) if ax.yaxis_inverted() else (ly, hy_))
        return (lx, ly, hx_, hy_)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw = max((x1 - x0) / 2.0, 1e-9)
    hh = max((y1 - y0) / 2.0, 1e-9)
    # Grow the deficient axis so window aspect == axes box aspect.
    if hh / hw < box_aspect:
        hh = hw * box_aspect
    else:
        hw = hh / box_aspect
    ax.set_xlim(cx - hw, cx + hw)
    ax.set_ylim(cy - hh, cy + hh)
    return (cx - hw, cy - hh, cx + hw, cy + hh)


def _collisions(ax, rend, pad_px):
    """(count, worst_frac, [(text, dx, dy), ...]) for text-vs-text and
    text-vs-stroke overprints, with the push vector each text needs."""
    items = _visible_artists(ax)
    texts = [(a, _extent(a, rend)) for k, a in items if k == "text"]
    texts = [(a, b) for a, b in texts if b is not None]
    strokes = [(a, _extent(a, rend)) for k, a in items if k == "stroke"]
    strokes = [(a, b) for a, b in strokes if b is not None]

    push = {}
    worst = 0.0
    count = 0
    for i in range(len(texts)):
        ai, bi = texts[i]
        pi = _pad_bbox(bi, pad_px)
        for j in range(i + 1, len(texts)):
            aj, bj = texts[j]
            pj = _pad_bbox(bj, pad_px)
            f = _overlap_frac(pi, pj)
            if f <= 0.0:
                continue
            count += 1
            worst = max(worst, _overlap_frac(bi, bj))
            dx = (pi.x0 + pi.x1) / 2 - (pj.x0 + pj.x1) / 2
            dy = (pi.y0 + pi.y1) / 2 - (pj.y0 + pj.y1) / 2
            n = (dx * dx + dy * dy) ** 0.5 or 1.0
            # penetration depth along each axis, halved: both labels move.
            ox = (min(pi.x1, pj.x1) - max(pi.x0, pj.x0)) / 2.0
            oy = (min(pi.y1, pj.y1) - max(pi.y0, pj.y0)) / 2.0
            step = max(min(ox, oy), 1.0)
            ux, uy = dx / n, dy / n
            push[ai] = (push.get(ai, (0.0, 0.0))[0] + ux * step,
                        push.get(ai, (0.0, 0.0))[1] + uy * step)
            push[aj] = (push.get(aj, (0.0, 0.0))[0] - ux * step,
                        push.get(aj, (0.0, 0.0))[1] - uy * step)
    # A label sitting on a bond is legitimate ONLY when it masks it (white
    # bbox). Anything else is an overprint; push it clear of the stroke's
    # bounding box along the shorter escape.
    for ai, bi in texts:
        if _has_mask_bbox(ai):
            continue
        pi = _pad_bbox(bi, pad_px)
        for aj, bj in strokes:
            f = _overlap_frac(pi, bj)
            if f <= FIG_COLLIDE_TOL:
                continue
            count += 1
            worst = max(worst, f)
            ox = min(pi.x1, bj.x1) - max(pi.x0, bj.x0)
            oy = min(pi.y1, bj.y1) - max(pi.y0, bj.y0)
            if ox < oy:
                sgn = 1.0 if (pi.x0 + pi.x1) >= (bj.x0 + bj.x1) else -1.0
                d = (sgn * ox, 0.0)
            else:
                sgn = 1.0 if (pi.y0 + pi.y1) >= (bj.y0 + bj.y1) else -1.0
                d = (0.0, sgn * oy)
            push[ai] = (push.get(ai, (0.0, 0.0))[0] + d[0],
                        push.get(ai, (0.0, 0.0))[1] + d[1])
    return count, worst, push


def _has_mask_bbox(t):
    bb = t.get_bbox_patch()
    if bb is None:
        return False
    fc = bb.get_facecolor()
    try:
        return float(fc[3]) > 0.5
    except Exception:
        return True


def draw_frame(ax, lw=None):
    """The option/glyph border box. Drawn by the RENDERER, last, at the canvas
    edge, above every content artist. Never by draw_fn — a draw_fn-owned frame
    is what a later white-bbox label punched a hole through."""
    from matplotlib.patches import Rectangle
    r = Rectangle((0.0, 0.0), 1.0, 1.0, transform=ax.transAxes, fill=False,
                  lw=(lw or FIG_MIN_STROKE_PT), edgecolor="black",
                  zorder=10000, clip_on=False)
    r._fc_is_frame = True
    ax.add_patch(r)
    return r


def _expand_label_ring(ax, rend, factor):
    """ESCALATION. Move every label radially outward from the content centroid
    by `factor`, preserving relative geometry.

    Lateral repulsion cannot separate two labels that are nearly COLLINEAR with
    the figure centre — the eclipsed-Newman case, where front and rear
    substituents sit at the same angle by construction. Pushing them apart
    tangentially needs more travel than FIG_LABEL_MAX_SHIFT_IN allows, and
    raising that cap would let a label detach from the atom it names. Moving the
    whole ring outward increases the arc length between neighbours without
    changing which bond any label points down, so no label ever changes meaning.
    The window fitter then rescales, so the figure does not grow on the page.
    """
    texts = [a for k, a in _visible_artists(ax) if k == "text"]
    if not texts:
        return 0
    xs, ys = [], []
    for t in texts:
        bb = _extent(t, rend)
        if bb is None:
            continue
        xs.append((bb.x0 + bb.x1) / 2.0)
        ys.append((bb.y0 + bb.y1) / 2.0)
    if not xs:
        return 0
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    n = 0
    for t in texts:
        bb = _extent(t, rend)
        if bb is None:
            continue
        tx, ty = (bb.x0 + bb.x1) / 2.0, (bb.y0 + bb.y1) / 2.0
        _move_text_display(t, (tx - cx) * (factor - 1.0), (ty - cy) * (factor - 1.0))
        n += 1
    return n


def fit_and_deconflict(fig, ax, spec, *, window=None):
    """The safety net. Returns the fit record (also written into spec['fit']).

    ORDER MATTERS. Deconflict first would move labels against a window that is
    about to change; fit first would fit a layout that is about to move. The
    loop alternates and converges on both, and it STOPS on residual rather than
    forcing a label past FIG_LABEL_MAX_SHIFT_IN — a label dragged off its atom
    to satisfy a gate is a wrong figure that passes, which is the failure this
    whole block exists to end.
    """
    dpi = float(fig.get_dpi())
    clear_px = FIG_MIN_CLEARANCE_IN * dpi * float(spec.get("fit_scale_ref", 1.0))
    pad_px = FIG_LABEL_PAD_IN * dpi
    max_shift_px = FIG_LABEL_MAX_SHIFT_IN * dpi

    rend = _renderer(fig)
    abox = _axes_display_box(ax, rend)
    box_aspect = (abox.height / abox.width) if abox.width else 1.0

    shifted = {}
    passes = 0
    coll_before = None
    coll_now = 0
    worst = 0.0

    for passes in range(1, FIG_FIT_MAX_PASSES + 1):
        rend = _renderer(fig)
        # (1) FIT. Scale the data window by exactly the factor that makes the
        #     rendered content, plus 2x the clearance, fit the axes box. Text
        #     extents do NOT scale with the window (font size is in points), so
        #     this is not a similarity transform and one pass is not a proof —
        #     the loop re-measures. It converges in 2-4 passes on the reference
        #     chemistry set; FIG_FIT_MAX_PASSES bounds the pathological case.
        if window is not None:
            apply_data_window(ax, window, box_aspect)
        else:
            abox = _axes_display_box(ax, rend)
            ubb = _union_display_bbox(ax, rend)
            if ubb is None:
                break
            sx = (ubb.width + 2.0 * clear_px) / max(abox.width, 1e-9)
            sy = (ubb.height + 2.0 * clear_px) / max(abox.height, 1e-9)
            k = max(sx, sy)
            # v5.81: an aspect-locked axes scales both axes by the same k (a
            # similarity); an 'auto' chart scales each axis by its OWN factor.
            kx, ky = (k, k) if _aspect_locked(ax) else (sx, sy)
            inv = ax.transData.inverted()
            (cx, cy) = inv.transform(((ubb.x0 + ubb.x1) / 2.0,
                                      (ubb.y0 + ubb.y1) / 2.0))
            x0, x1 = ax.get_xlim()
            y0, y1 = ax.get_ylim()
            hw = abs(x1 - x0) / 2.0 * kx
            hh = abs(y1 - y0) / 2.0 * ky
            apply_data_window(ax, (cx - hw, cy - hh, cx + hw, cy + hh), box_aspect)
        # (2) DECONFLICT — measured label repulsion.
        rend = _renderer(fig)
        n, w, push = _collisions(ax, rend, pad_px)
        if coll_before is None:
            coll_before = n
        coll_now, worst = n, w
        moved_any = False
        for t, (dx, dy) in push.items():
            sxx, syy = shifted.get(t, (0.0, 0.0))
            nx, ny = sxx + dx, syy + dy
            if (nx * nx + ny * ny) ** 0.5 > max_shift_px:
                continue                      # residual — reported, not forced
            _move_text_display(t, dx, dy)
            shifted[t] = (nx, ny)
            moved_any = True
        # (3) CONVERGED? Both properties must hold on the SAME measurement, or
        #     the fitter reports what it achieved rather than what it attempted.
        rend = _renderer(fig)
        abox = _axes_display_box(ax, rend)
        ubb = _union_display_bbox(ax, rend)
        ok_clear = ubb is not None and min(
            ubb.x0 - abox.x0, ubb.y0 - abox.y0,
            abox.x1 - ubb.x1, abox.y1 - ubb.y1) >= clear_px - 0.5
        if ok_clear and not moved_any:
            break

    # ESCALATION (v5.55). Lateral repulsion has converged or given up. If
    # labels are still overprinted, expand the label ring in bounded steps and
    # re-run the lateral pass after each. Bounded and deterministic: three 10%
    # steps, then stop and REPORT. The gate voids the item rather than the
    # renderer inventing a layout nobody authored.
    ring = 1.0
    for _step in range(3):
        rend = _renderer(fig)
        n_now, _w, _p = _collisions(ax, rend, pad_px)
        if n_now == 0:
            break
        ring *= 1.10
        _expand_label_ring(ax, rend, 1.10)
        for _ in range(3):
            rend = _renderer(fig)
            abox = _axes_display_box(ax, rend)
            ubb = _union_display_bbox(ax, rend)
            if ubb is None:
                break
            sx = (ubb.width + 2.0 * clear_px) / max(abox.width, 1e-9)
            sy = (ubb.height + 2.0 * clear_px) / max(abox.height, 1e-9)
            k = max(sx, sy)
            # v5.81: an aspect-locked axes scales both axes by the same k (a
            # similarity); an 'auto' chart scales each axis by its OWN factor.
            kx, ky = (k, k) if _aspect_locked(ax) else (sx, sy)
            inv = ax.transData.inverted()
            (cx, cy) = inv.transform(((ubb.x0 + ubb.x1) / 2.0,
                                      (ubb.y0 + ubb.y1) / 2.0))
            x0, x1 = ax.get_xlim()
            y0, y1 = ax.get_ylim()
            hw = abs(x1 - x0) / 2.0 * kx
            hh = abs(y1 - y0) / 2.0 * ky
            apply_data_window(ax, (cx - hw, cy - hh, cx + hw, cy + hh), box_aspect)
            if window is not None:
                apply_data_window(ax, window, box_aspect)
                break
            if abs(k - 1.0) < 0.005:
                break
        rend = _renderer(fig)
        _n, _w, push2 = _collisions(ax, rend, pad_px)
        for t, (dx, dy) in push2.items():
            sxx, syy = shifted.get(t, (0.0, 0.0))
            nx, ny = sxx + dx, syy + dy
            if (nx * nx + ny * ny) ** 0.5 > max_shift_px:
                continue
            _move_text_display(t, dx, dy)
            shifted[t] = (nx, ny)

    # Final measured truth, after the loop.
    rend = _renderer(fig)
    if window is not None:
        apply_data_window(ax, window, box_aspect)
        rend = _renderer(fig)
    coll_now, worst, _ = _collisions(ax, rend, pad_px)
    abox = _axes_display_box(ax, rend)
    ubb = _union_display_bbox(ax, rend)
    if ubb is not None:
        clear = min(ubb.x0 - abox.x0, ubb.y0 - abox.y0,
                    abox.x1 - ubb.x1, abox.y1 - ubb.y1)
        fill = (ubb.width * ubb.height) / max(abox.width * abox.height, 1e-9)
    else:
        clear, fill = 0.0, 0.0
    max_shift = max([(x * x + y * y) ** 0.5 for x, y in shifted.values()] or [0.0])

    rec = {
        "passes": passes,
        "clearance_in": round(float(clear) / dpi, 4),
        "clearance_floor_in": FIG_MIN_CLEARANCE_IN,
        "content_fill_frac": round(float(fill), 4),
        "collisions_before": int(coll_before or 0),
        "collisions_after": int(coll_now),
        "worst_overlap_frac": round(float(worst), 4),
        "collide_tol": FIG_COLLIDE_TOL,
        "label_shift_max_in": round(float(max_shift) / dpi, 4),
        "label_shift_cap_in": FIG_LABEL_MAX_SHIFT_IN,
        "box_aspect": round(float(box_aspect), 4),
        "ring_expansion": round(float(ring), 3),
        "engine": "fit_and_deconflict/v5.57",
    }
    rec["status"] = ("OK" if (clear >= clear_px * 0.999
                              and coll_now == 0) else "RESIDUAL")
    # v5.57 — the census box and the axes box in SAVED-PIXEL coordinates
    # (origin top-left, FIGURAL_DPI), so g_figink() can compare what the
    # fitter MEASURED against where ink actually LANDED without re-deriving
    # any extent from pixels. Saved px = display px * (FIGURAL_DPI / fig.dpi).
    try:
        k = float(FIGURAL_DPI) / dpi
        fh = float(fig.get_figheight()) * dpi
        def _px(bb):
            return [round(bb.x0 * k, 1), round((fh - bb.y1) * k, 1),
                    round(bb.x1 * k, 1), round((fh - bb.y0) * k, 1)]
        rec["content_bbox_px"] = _px(ubb) if ubb is not None else None
        rec["axes_bbox_px"] = _px(abox)
        rec["axis_on"] = bool(getattr(ax, "axison", True))
    except Exception:
        rec["content_bbox_px"] = None
        rec["axes_bbox_px"] = None
        rec["axis_on"] = True
    # v5.61 (GAP-2026-08-22-FIGASPECT-SELF-FULFILLING) — the RAW ink extent in
    # DATA coordinates, BEFORE any window inflation to the canvas aspect. This
    # is the only extent from which a canvas aspect can honestly be derived:
    # data_window has already been grown by apply_data_window() to match the
    # axes box, so its shape always "confirms" whatever canvas it was rendered
    # on. render_option_set() v5.60 derived the set aspect from the UNION of
    # data_windows — a self-fulfilling loop that locked square molecule sets
    # into the 0.72 landscape default forever (measured: hexagon option set,
    # true content aspect ~1.0, derived 0.69, set fill 41% < the 45% floor,
    # G-FIGFIT BLOCKING on a correct drawing).
    try:
        _cw = content_data_window(ax, rend)
        rec["content_window"] = ([round(float(v), 6) for v in _cw]
                                 if _cw is not None else None)
    except Exception:
        rec["content_window"] = None
    # v5.61 — the STROKE window: the same union, Text artists excluded. A text
    # extent in data coordinates scales with the zoom (font size is in points),
    # so a content_window measured on one canvas over-reports the aspect a
    # label-heavy figure would have on another. Stroke geometry is pure data —
    # zoom-invariant — which makes it the one honest source for a canvas-shape
    # decision. None when the figure is all text; the aspect derivation then
    # falls back to content_window.
    try:
        # _visible_artists yields (kind, artist); the census already classifies
        # text vs stroke ink, so the exclusion uses its tag, not isinstance.
        _bbs = [_extent(a, rend) for kind, a in _visible_artists(ax)
                if kind != "text"]
        _bbs = [b for b in _bbs if b is not None]
        if _bbs:
            from matplotlib.transforms import Bbox as _Bbox
            _u = _Bbox.union(_bbs)
            inv = ax.transData.inverted()
            (_x0, _y0) = inv.transform((_u.x0, _u.y0))
            (_x1, _y1) = inv.transform((_u.x1, _u.y1))
            rec["stroke_window"] = [round(float(min(_x0, _x1)), 6),
                                    round(float(min(_y0, _y1)), 6),
                                    round(float(max(_x0, _x1)), 6),
                                    round(float(max(_y0, _y1)), 6)]
        else:
            rec["stroke_window"] = None
    except Exception:
        rec["stroke_window"] = None
    spec["fit"] = rec
    return rec


# =============================================================================
# GATES — all DETERMINISTIC, all legal inside an audit's python
# =============================================================================
def g_figdegen(spec, png_path):
    """Catches the one failure arithmetic cannot see: a figure whose plot area
    collapsed, so the PNG is the right size and the fonts the right points but
    there is nothing legible inside.

    v5.89: not applicable to a native raster — its canvas IS the ink crop, so
    there is no plot area to collapse (recorded n/a, never pass/fail)."""
    if is_native(spec):
        return []
    np = _try_import("numpy")
    Image = _try_import("PIL.Image")
    if np is None or Image is None:
        return ["G-FIGDEGEN: DORMANT — numpy/Pillow unavailable, plot-area "
                "collapse unverifiable. " + PIP_INSTALL]
    a = np.array(Image.open(png_path).convert("L"))
    ink = (a < 160)
    rows = np.where(ink.any(1))[0]
    cols = np.where(ink.any(0))[0]
    if len(rows) < 2 or len(cols) < 2:
        return ["G-FIGDEGEN: figure contains no ink."]
    frac = ((rows[-1] - rows[0]) * (cols[-1] - cols[0])) / float(a.size)
    if frac < MIN_PLOT_AREA_FRAC:
        return [f"G-FIGDEGEN: drawn area is {frac:.1%} of the canvas "
                f"(floor {MIN_PLOT_AREA_FRAC:.0%}); the plot area has collapsed."]
    return []


def g_figdpi(spec, png_path):
    Image = _try_import("PIL.Image")
    if Image is None:
        return ["G-FIGDPI: DORMANT — Pillow unavailable, DPI unverifiable. "
                + PIP_INSTALL]
    d = Image.open(png_path).info.get("dpi")
    if not d or not d[0]:
        return ["G-FIGDPI: PNG carries no DPI metadata; native size is undefined. "
                "Never assume 300."]
    return []


def g_figscale(spec, png_path=None):
    """S must be 1.0, or exactly the column cap when the figure is capped."""
    s = spec.get("placement_scale")
    if s is None:
        return ["G-FIGSCALE: placement_scale not recorded; renderer did not read "
                "back the saved artefact."]
    d = float(spec.get("display_in") or 0) or None
    if d is None:
        return []
    expected = min(1.0, FIG_COLUMN_IN / d) if d > FIG_COLUMN_IN else 1.0
    if abs(s - expected) > 0.02:
        return [f"G-FIGSCALE: placement scale {s:.3f}, expected {expected:.3f}. "
                f"Labels land at {s:.2f}x their requested size."]
    return []


def g_figlabel(spec):
    """HARD, arithmetic. On-page pt == requested pt x S, both recorded."""
    f = spec.get("font_pt_native")
    s = spec.get("placement_scale")
    if not f or s is None:
        return ["G-FIGLABEL: font metrics or placement scale not recorded."]
    floor = _floor_of(spec)
    # v5.89 (G4): a native raster records the ATOM-LABEL size too, so the
    # BLOCKING label gate finally sees the text inside a structure picture.
    _sizes = [f.get(k) for k in ("small", "atom_label") if f.get(k) is not None]
    onpage = min(float(x) for x in _sizes) * s
    if onpage < floor - 1e-6:
        return [f"G-FIGLABEL: smallest label lands at {onpage:.2f} pt on page "
                f"(floor {floor} pt for class {_class_of(spec)}); scale {s:.2f}x."]
    return []


def g_figlabel_pixels(spec, png_path):
    """WARN only. Biased against superscripts/subscripts — see docstring.
    v5.99 (release 2026.12.10 R0.5b B-3): a drawing that is NOT a legacy raster and whose recorded font metrics pass
    the arithmetic label gate (g_figlabel) has its label size PROVEN — the pixel statistic (which reads bond pieces,
    subscripts and charge signs as text) is then not computed and gives no W-FIGLABELPX. The legacy-raster branch
    (G-FIGLABELPX) is unchanged."""
    try:
        _proven = (not (spec or {}).get("raster_content") and bool((spec or {}).get("font_pt_native"))
                   and (spec or {}).get("placement_scale") is not None and not g_figlabel(spec))
    except Exception:                                          # noqa: BLE001 — malformed metrics prove nothing
        _proven = False
    if _proven:
        return []
    np = _try_import("numpy")
    Image = _try_import("PIL.Image")
    _sp = _try_import("scipy.ndimage")
    if np is None or Image is None or _sp is None:
        return []          # advisory only — dormancy here is not worth a finding
    ndimage = _sp
    a = np.array(Image.open(png_path).convert("RGBA"))
    vis = a[..., 3] > 16
    rgb = a[..., :3].astype(int)
    dark = (rgb.max(2) < 160) & vis
    lab, _ = ndimage.label(dark)
    hs = []
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 5 <= h <= 90 and 2 <= w <= 90 and w / h < 5:
            hs.append(h)
    if len(hs) < 6:
        return []
    dpi = spec.get("png_dpi") or FIGURAL_DPI
    s = spec.get("placement_scale") or 1.0
    onpage = float(np.median(hs)) / dpi * 72 / 0.70 * s
    floor = _floor_of(spec)
    if onpage < floor * 0.75 and (spec or {}).get("raster_content"):
        # v5.89: a structure rasterised by the LEGACY path (degraded renderer)
        # hides its labels from G-FIGLABEL; the pixel estimate is then the only
        # witness and an illegible option is unanswerable -> repair the item.
        return [f"G-FIGLABELPX: pixel estimate {onpage:.1f} pt vs floor {floor} pt "
                f"on a rasterised structure (legacy renderer) — illegible; the "
                f"item enters the repair ladder at R1."]
    if onpage < floor * 0.75:
        return [f"W-FIGLABELPX: pixel estimate {onpage:.1f} pt vs floor {floor} pt. "
                f"ADVISORY — this statistic under-reads figures containing "
                f"superscripts or subscripts. Check g_figlabel first."]
    return []


def g_figcolour(spec, png_path):
    if _class_of(spec) not in COLOUR_REQUIRED:
        return []
    if spec.get("colour_content"):      # v5.80 Q7b.13: monochrome by design
        return []
    if spec.get("style_monochrome") is True:   # v5.89: exam measured monochrome
        return []
    frac = coloured_fraction(png_path)
    hues = dominant_hues(png_path)
    if frac is None or hues is None:
        return ["G-FIGCOLOUR: DORMANT — numpy/Pillow unavailable, colour "
                "presence unverifiable. " + PIP_INSTALL]
    out = []
    if frac < 0.005:
        out.append(f"G-FIGCOLOUR: {frac:.3%} coloured pixels (need >=0.5%) on a "
                   f"{_class_of(spec)} figure.")
    declared = len(spec.get("series") or [])
    if declared >= 2 and len(hues) < 2:
        out.append(f"G-FIGCOLOUR: {len(hues)} dominant hue(s) in the PNG but "
                   f"{declared} series declared.")
    return out


def g_figaccent(spec, png_path):
    """v5.46 (GAP-2026-08-07-FIGACCENT). Accent presence for data_single and
    schematic — the S10-6A palette column made normative and enforceable.

    Fires when a class in ACCENT_REQUIRED renders with fewer than
    ACCENT_MIN_FRAC coloured pixels, i.e. the draw_fn ignored the palette and
    drew everything in black (the pre-v5.33 "solid black" habit, RC-1).
    AMBER by construction — a fire-0-times history does not exist yet for this
    gate, so it must NOT start BLOCKING (regression-detector doctrine, and the
    owner directive that no image-COLOUR condition may ever halt a run).
    Deliberately reads coloured_fraction() only, never dominant_hues(): the
    hue detector's minimum-area cut swallows small accents. EC-V18 safe:
    a legacy spec has no class, _class_of() returns "unknown", the gate is
    silent for the ~200 pre-v5.33 exams.
    """
    if _class_of(spec) not in ACCENT_REQUIRED:
        return []
    if spec.get("colour_content"):      # v5.80 Q7b.13: monochrome by design
        return []
    # v5.89 (Q7b.8 amended, GAP-2026-11-02 F3): chemistry drawings are EXEMPT —
    # a mark appears only where the stem names a site (G-FIGMARK); and an exam
    # MEASURED monochrome has no accent to carry.
    if spec.get("chem") or is_native(spec) or spec.get("style_monochrome") is True:
        return []
    frac = coloured_fraction(png_path)
    if frac is None:
        return ["G-FIGACCENT: DORMANT — numpy/Pillow unavailable, accent "
                "presence unverifiable. " + PIP_INSTALL]
    if frac < ACCENT_MIN_FRAC:
        return [f"G-FIGACCENT: {frac:.4%} coloured pixels (floor "
                f"{ACCENT_MIN_FRAC:.2%}) on a {_class_of(spec)} figure. "
                f"Q7b.8: the interrogated item (schematic) or the series ink "
                f"(data_single) MUST carry an Okabe-Ito accent; the draw_fn "
                f"must take its accent ink from the palette argument, never "
                f"hardcode black."]
    return []


def g_figmono(spec, png_path):
    """Colour in an abstract-reasoning item can leak the answer."""
    if _class_of(spec) not in MONO_REQUIRED:
        return []
    allowed = {s.get("colour", "").lower() for s in (spec.get("series") or [])
               if s.get("accent_marker")}
    frac = coloured_fraction(png_path)
    if frac is None:
        return ["G-FIGMONO: DORMANT — numpy/Pillow unavailable, monochrome "
                "contract unverifiable. " + PIP_INSTALL]
    if frac > 0.02 and not allowed:
        return [f"G-FIGMONO: {frac:.2%} coloured pixels in a reasoning_glyph. "
                f"Colour may leak the answer; only a declared missing-element "
                f"accent is permitted."]
    return []


def g_figseries(spec):
    """Colour must never be the sole carrier of meaning."""
    ser = spec.get("series") or []
    if len(ser) < 2:
        return []
    out = []
    for i in range(len(ser)):
        for j in range(i + 1, len(ser)):
            a, b = ser[i], ser[j]
            same_ls = a.get("linestyle") == b.get("linestyle")
            same_mk = a.get("marker") == b.get("marker")
            if same_ls and same_mk:
                out.append(
                    f"G-FIGSERIES: series {a.get('id')} and {b.get('id')} differ "
                    f"only in colour. Add a distinct linestyle, marker or hatch.")
    return out


def _hex_rgb(h):
    h = (h or "").lstrip("#")
    if len(h) != 6:
        return None
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def g_figcvd(spec, png_path=None):
    """Gates the DECLARED series colours, never extracted pixels.

    Extracted hues carry quantisation and antialiasing error: the declared
    Okabe-Ito blue (0,114,178) and bluish-green (0,158,115) separate by 60.6,
    which clears DEUT_MIN_SEP — but quantised onto a 32-step cube they become
    (0,96,160) and (0,128,96), separating by 57, and the gate fired on its own
    mandated palette. That is measurement error being reported as a defect.

    Gating the declaration makes this exact and fully reproducible, which also
    closes VERIFY §9: the same figures measured by two pixel methods gave 48 %
    and 70 % collapse rates, and a HARD gate cannot rest on an unstated method.
    Whether the RENDER honoured the declaration is a different question, and
    G-FIGCOLOUR already answers it by comparing hue COUNT.

    Note the calibration: Okabe-Ito's tightest pair sits at 60.6 against a
    threshold of 60.0. The threshold is set to just admit the mandated palette,
    so it is meaningful only for an exam_config.figure_palette override.
    """
    ser = [s for s in spec.get("series", []) if not s.get("accent_marker")]
    cols = [(s.get("id", "?"), _hex_rgb(s.get("colour"))) for s in ser]
    cols = [(i, c) for i, c in cols if c]
    out = []
    for x in range(len(cols)):
        for y in range(x + 1, len(cols)):
            (ia, a), (ib, b) = cols[x], cols[y]
            if a == b:
                out.append(f"G-FIGCVD: series {ia} and {ib} declare the same colour "
                           f"{a}; they are indistinguishable.")
                continue
            da, db = _deuteranope(a), _deuteranope(b)
            sep = sum(abs(u - v) for u, v in zip(da, db))
            if sep < DEUT_MIN_SEP:
                out.append(f"G-FIGCVD: declared colours for series {ia} {a} and "
                           f"{ib} {b} collapse for a deuteranope "
                           f"(sep {sep:.0f} < {DEUT_MIN_SEP:.0f}).")
    return out


# =============================================================================
# v5.80 COLOUR ROLES — helpers (authoring) and gates (audit)
# =============================================================================
_CURRENT_SPEC = None


def _srgb_lum(h):
    """WCAG 2.x relative luminance of a #RRGGBB on-screen colour."""
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
           for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def wcag_contrast(h, background="#FFFFFF"):
    """Contrast ratio (WCAG 2.x) of colour h against background; 1.0-21.0."""
    l1, l2 = _srgb_lum(h.upper()), _srgb_lum(background.upper())
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _declare(key, value, spec=None):
    sp = spec if spec is not None else _CURRENT_SPEC
    if not isinstance(sp, dict) or not isinstance(sp.get(key), list):
        return                      # legacy / foreign sidecar: nothing to declare on
    if value not in sp[key]:
        sp[key].append(value)


def text_ink(hue, spec=None):
    """The TEXT-tier value of a palette hue (Q7b.9). Use for EVERY coloured
    label/annotation: `ax.text(..., color=fc.text_ink(palette[0]))`. Records
    the declaration on the spec being rendered so G-FIGTEXTINK can gate it.
    An unknown hue is returned unchanged and declared as itself, so the gate
    (not this helper) reports it."""
    h = str(hue).strip().upper()
    if h in ("K", "BLACK"):          # matplotlib aliases for black
        h = "#000000"
    out = ROLE_TEXT.get(h, h)
    _declare("text_colours", out, spec)
    return out


def fill_style(k, spec=None, edge="#000000"):
    """Fill k of a figure (Q7b.10/11): {facecolor, edgecolor, hatch, linewidth}
    for bar()/fill_between()/Polygon(). Fill hues are FILL-only; every fill
    carries a dark edge; hatch k gives the greyscale channel. Declared on the
    spec being rendered so G-FIGFILLADJ can gate adjacency."""
    k = int(k)
    if k < 0 or k >= len(FILLS):
        raise FiguralError(f"G-FIGFILLADJ: fill index {k} outside 0..{len(FILLS)-1}; "
                           f"a figure with more fills than that must split.")
    face, hatch = FILLS[k], HATCHES[k % len(HATCHES)]
    _declare("fills", {"colour": face, "hatch": hatch}, spec)
    return {"facecolor": face, "edgecolor": edge, "hatch": hatch,
            "linewidth": 1.0}


# Colour-as-content (Q7b.13). Word-bounded; possessive surnames (Green's,
# Black's, Brown's) excluded. Only COLOUR vocabulary triggers: the colour words
# themselves, "colour"/"colored"/"colorimetric", pigment, dye, chromophore,
# litmus and flame test. Deliberately NOT included: element names that are also
# colour words (silver, gold) and bare chemistry vocabulary (indicator,
# precipitate, complex) — those interrogate a colour only when a colour word
# accompanies them, and that word already matches. A false positive costs
# nothing (monochrome is always a valid render); a needless one would strip
# every AgNO3 question of its atom colours.
_COLOUR_CONTENT_RE = re.compile(
    r"\b(colou?r(?:ed|less|ful|s|ation|imet\w*)?|pigment\w*|dye\w*|chromophore\w*|"
    r"flame[- ]test\w*|litmus|"
    r"red|blue|green|yellow|violet|purple|orange|pink|brown|black|white|grey|gray|"
    r"crimson|scarlet|magenta|cyan|indigo|turquoise|maroon)"
    r"(?!['\u2019]s\b)\b", re.I)


def colour_is_content(stem, options=()):
    """True when the stem or an option asks about a colour — the figure must
    then render monochrome (Q7b.13). Wide by design; see _COLOUR_CONTENT_RE."""
    texts = [str(stem or "")] + [str(o or "") for o in (options or ())]
    return any(_COLOUR_CONTENT_RE.search(t) for t in texts)


def _profiled(spec):
    return isinstance(spec, dict) and spec.get("colour_profile") is not None


def g_figtextink(spec):
    """v5.80 Q7b.9. Every DECLARED text colour must clear WCAG 1.4.3 on
    white. Silent on a sidecar without colour_profile."""
    if not _profiled(spec):
        return []
    out = []
    for h in spec.get("text_colours") or []:
        try:
            c = wcag_contrast(h)
        except Exception:
            out.append(f"G-FIGTEXTINK: undecodable text colour {h!r}.")
            continue
        if c < WCAG_TEXT_MIN:
            out.append(f"G-FIGTEXTINK: text colour {h} is {c:.2f}:1 on white "
                       f"(floor {WCAG_TEXT_MIN}:1, WCAG 1.4.3). Use "
                       f"fc.text_ink(hue) — the TEXT tier of the same hue.")
    return out


def g_figseriescap(spec):
    """v5.80 Q7b.12. More than SERIES_CHROMATIC_CAP chromatic series on one
    figure. Advisory: split the figure. Silent without colour_profile."""
    if not _profiled(spec):
        return []
    n = sum(1 for s in (spec.get("series") or [])
            if isinstance(s, dict)
            and str(s.get("colour") or "").strip().upper()
            not in ("", "#000000", "K", "BLACK"))
    if n > SERIES_CHROMATIC_CAP:
        return [f"G-FIGSERIESCAP: {n} chromatic series on one figure (cap "
                f"{SERIES_CHROMATIC_CAP}). From the 5th hue every CVD-safe "
                f"palette falls below its separability floor — split into panels."]
    return []


def g_figfilladj(spec):
    """v5.80 Q7b.11. Any two DECLARED fills closer than FILL_ADJ_MIN_LUMA in
    luma must differ in hatch (greyscale channel). Silent without
    colour_profile. Reads declarations, never pixels (Q7b.3 doctrine)."""
    if not _profiled(spec):
        return []
    fills = [f for f in (spec.get("fills") or []) if isinstance(f, dict)]
    out = []
    for i in range(len(fills)):
        for j in range(i + 1, len(fills)):
            a, b = fills[i], fills[j]
            try:
                dl = abs(_luma(_hex_rgb(a["colour"])) - _luma(_hex_rgb(b["colour"])))
            except Exception:
                continue
            if dl < FILL_ADJ_MIN_LUMA and (a.get("hatch") or "") == (b.get("hatch") or ""):
                out.append(f"G-FIGFILLADJ: fills {a['colour']} and {b['colour']} "
                           f"differ by {dl:.0f} luma (< {FILL_ADJ_MIN_LUMA:.0f}) "
                           f"and share hatch {a.get('hatch')!r}; in greyscale "
                           f"they merge. Use fc.fill_style(k) with distinct k.")
    return out


def g_figcolourcontent(spec, png_path):
    """v5.80 Q7b.13. A figure whose question interrogates a colour must be
    monochrome in the PNG. Silent without colour_profile."""
    if not _profiled(spec) or not spec.get("colour_content"):
        return []
    frac = coloured_fraction(png_path)
    if frac is None:
        return ["G-FIGCOLOURCONTENT: DORMANT — numpy/Pillow unavailable. " + PIP_INSTALL]
    if frac >= ACCENT_MIN_FRAC:
        return [f"G-FIGCOLOURCONTENT: {frac:.4%} coloured pixels on a figure whose "
                f"stem/options interrogate a colour; colour is the examinable "
                f"content here and the render must be monochrome."]
    return []


def g_figoptelem(specs):
    """v5.80 Q7b.14 (set-level, like G-FIGOPTUNIF). Heteroatom colour in only
    SOME options of a set correlates colour with content. render_option_set()
    decides once for the whole set and writes element_colours on every spec;
    this gate reports a set where the decisions disagree. Silent on a set
    without colour_profile."""
    if not specs or not all(_profiled(s) for s in specs):
        return []
    vals = {s.get("element_colours") for s in specs}
    if len(vals) > 1:
        return [f"G-FIGOPTELEM: element-colour decision differs across the option "
                f"set ({sorted(str(v) for v in vals)}); heteroatom colour must be "
                f"uniform (every option or none). Re-render through "
                f"render_option_set()."]
    return []


def g_figalt(descr):
    """WARN. Alt text present and non-empty."""
    if not (descr or "").strip():
        return ["G-FIGALT: drawing carries no wp:docPr/@descr alt text."]
    return []


def g_figoptunif(specs, png_paths):
    """All option canvases in a set share size and style budget."""
    Image = _try_import("PIL.Image")
    if Image is None:
        return ["G-FIGOPTUNIF: DORMANT — Pillow unavailable, canvas sizes "
                "unverifiable. " + PIP_INSTALL]
    sizes = {Image.open(p).size for p in png_paths}
    out = []
    if len(sizes) != 1:
        out.append(f"G-FIGOPTUNIF: option canvases not uniform: {sorted(sizes)}. "
                   f"A size difference is an answer cue.")
    placed = {round(float(s.get("display_in") or 0), 4) for s in specs}
    if len(placed) != 1:
        out.append(f"G-FIGOPTUNIF: option canvases placed at differing widths: "
                   f"{sorted(placed)}.")
    return out


def g_figglyph(spec, png_path=None):
    """Tofu detection. Any glyph the figure font cannot render is a HARD fail."""
    _fm = _try_import("matplotlib.font_manager")
    _ft = _try_import("fontTools.ttLib")
    if _fm is None or _ft is None:
        return []          # tofu detection is best-effort; absence is not a defect
    findfont, FontProperties = _fm.findfont, _fm.FontProperties
    TTFont = _ft.TTFont
    texts = []
    for k in ("x", "y"):
        a = (spec.get("axes") or {}).get(k) or {}
        texts += [a.get("title") or "", a.get("units") or ""]
    texts += [s.get("label", "") for s in (spec.get("series") or [])]
    need = {ch for t in texts for ch in t if ord(ch) > 127}
    if not need:
        return []
    try:
        font = TTFont(findfont(FontProperties()), fontNumber=0)
        cmap = set()
        for table in font["cmap"].tables:
            cmap |= set(table.cmap)
    except Exception:
        return []
    missing = sorted(ch for ch in need if ord(ch) not in cmap)
    if missing:
        return [f"G-FIGGLYPH: figure font cannot render {missing}; these render "
                f"as tofu boxes."]
    return []


def g_figfit(spec):
    """HARD, arithmetic (Q10). Did the ink land inside the frame?

    Reads the fit record the renderer wrote. It is NOT a pixel gate, for the
    same reason G-FIGLABEL is not: the renderer already holds the exact
    rendered extents, and re-deriving them from pixels re-introduces the
    superscript/subscript bias Q9.6 documents. figural_core.g_figfit_pixels()
    is the WARN-level cross-check.
    """
    if is_native(spec):
        return []          # v5.89: ink inside the canvas by construction (crop)
    f = spec.get("fit")
    if f is None:
        if is_legacy(spec):
            return []                      # EC-V18 — pre-v5.55 output is silent
        return ["G-FIGFIT: no fit record; renderer did not run "
                "fit_and_deconflict(). Every label position is unverified."]
    c = float(f.get("clearance_in", -1.0))
    floor = float(f.get("clearance_floor_in", FIG_MIN_CLEARANCE_IN))
    out = []
    if c < 0:
        out.append(f"G-FIGFIT: ink lies OUTSIDE the frame by "
                   f"{abs(c):.3f} in — the frame cuts through the drawing.")
    elif c + FIG_FIT_TOL_IN < floor:      # v5.81: half a rendered pixel, not 1e-6
        out.append(f"G-FIGFIT: ink-to-frame clearance {c:.3f} in is below the "
                   f"{floor:.3f} in floor; the drawing touches its own border.")
    # For a shared-window option SET the per-option fill is legitimately below
    # the floor — the window is the UNION, so only the largest option fills it.
    # The floor is therefore evaluated on the SET. Gating it per option would
    # fire on every correctly-uniform option set, which is how a fill gate ends
    # up disabled and the waste ships anyway.
    fill = float(f.get("set_fill_frac") if f.get("window_shared")
                 else f.get("content_fill_frac", 0.0))
    if fill and fill < MIN_CONTENT_FILL_FRAC:
        out.append(f"G-FIGFIT: content fills {fill:.1%} of the canvas "
                   f"(floor {MIN_CONTENT_FILL_FRAC:.0%}); the figure is mostly "
                   f"white space and is being displayed far smaller than its "
                   f"page allocation.")
    return out


def g_figcollide(spec):
    """VOID_ITEM (Q11). Two labels overprinted, or a label over a stroke it does
    not mask. An option a candidate cannot read is not a degraded option, it is
    an unanswerable one — so the ITEM is void and regenerated. The RUN never
    halts (CLAUDE.md: silence is the defect; a halt is not the remedy)."""
    if is_native(spec) or isinstance((spec or {}).get("geometry"), dict):
        # v5.97 (GAP-2026-11-10 G-11): a native / rdkit structure raster is gated on its DRAWN 2-D coordinates —
        # draw.geometry from corpus_io (bond crossing, bond through a label, label overlap, atom clash). Label
        # overprint on a native raster stays G-FIGOVERPRINT's. A native spec with no geometry record is legacy.
        g = (spec or {}).get("geometry")
        if isinstance(g, dict) and not g.get("ok"):
            return ["G-FIGCOLLIDE: drawn structure fails its geometry gates: "
                    + "; ".join(f"{a}: {b}" for a, b in (g.get("findings") or [])[:4])
                    + " — re-depict (corpus_io.native_layout_proof) or replace the item."]
        return []
    f = spec.get("fit")
    if f is None:
        return [] if is_legacy(spec) else [
            "G-FIGCOLLIDE: no fit record; label overprints unverifiable."]
    n = int(f.get("collisions_after", 0))
    if n == 0:
        return []
    return [f"G-FIGCOLLIDE: {n} unresolved label overprint(s); worst overlap "
            f"{float(f.get('worst_overlap_frac', 0.0)):.1%} of the smaller "
            f"label box (tolerance {float(f.get('collide_tol', FIG_COLLIDE_TOL)):.1%}). "
            f"Labels were nudged up to {float(f.get('label_shift_max_in', 0.0)):.3f} in "
            f"(cap {float(f.get('label_shift_cap_in', FIG_LABEL_MAX_SHIFT_IN)):.3f} in) "
            f"and could not be separated: redraw this figure with fewer or "
            f"shorter labels, or a larger display width."]


def g_figfit_pixels(spec, png_path):
    """WARN cross-check on the SAVED artefact: ink outside the drawn frame.

    Kept advisory for the Q9.6 reason — it is a pixel statistic and inherits
    every pixel statistic's bias — but it is the check that reproduces the
    shipped defect from the delivered file alone, with no sidecar, which is
    what makes ~200 legacy exams auditable without re-rendering them.
    """
    if is_native(spec):
        return []          # v5.89: a native canvas has no frame to be outside of
    np = _try_import("numpy")
    Image = _try_import("PIL.Image")
    if np is None or Image is None:
        return ["W-FIGFITPX: DORMANT — numpy/Pillow unavailable. " + PIP_INSTALL]
    a = np.array(Image.open(png_path).convert("L")).astype(int)
    ink = a < 160
    if not ink.any():
        return []
    rowfrac = ink.mean(1)
    colfrac = ink.mean(0)
    brows = np.where(rowfrac > 0.6)[0]
    bcols = np.where(colfrac > 0.6)[0]
    if len(brows) < 2 or len(bcols) < 2:
        return []                       # no frame drawn — nothing to be outside
    t, b = int(brows.min()), int(brows.max())
    l, r = int(bcols.min()), int(bcols.max())
    out = ink.copy()
    out[max(t - 2, 0):b + 3, max(l - 2, 0):r + 3] = False
    n_out = int(out.sum())
    if n_out == 0:
        return []
    return [f"W-FIGFITPX: {n_out} px ({n_out / float(ink.sum()):.2%} of the ink) "
            f"lies outside the drawn frame in {os.path.basename(png_path)}."]


FIG_INK_TOL_PX = 4          # anti-aliasing + stroke-cap allowance, saved px
FIG_INK_EDGE_FRAC = 0.03    # frame detection: only within this band of an edge


def _ink_mask_and_frame(a, np):
    """Ink mask (L < 160) with any RENDERER FRAME removed. The frame is the
    near-solid rows/cols lying within FIG_INK_EDGE_FRAC of a canvas edge —
    restricted to the edge band so a long horizontal bond or a ring edge in
    the interior is never mistaken for a frame (W-FIGFITPX's looser rule did
    exactly that on a benzene ring)."""
    ink = a < 160
    h, w = ink.shape
    bh, bw = max(2, int(h * FIG_INK_EDGE_FRAC)), max(2, int(w * FIG_INK_EDGE_FRAC))
    rowfrac = ink.mean(1); colfrac = ink.mean(0)
    frame_rows = [r for r in range(h) if rowfrac[r] > 0.6 and (r < bh or r >= h - bh)]
    frame_cols = [c for c in range(w) if colfrac[c] > 0.6 and (c < bw or c >= w - bw)]
    content = ink.copy()

    def _grow(idx, frac, n):
        # Strip the frame line AND its anti-aliased tail: walk outward from
        # each frame row/col while the ink fraction stays above 15%.
        out = set()
        for i in idx:
            out.add(i)
            j = i - 1
            while j >= 0 and frac[j] > 0.15:
                out.add(j); j -= 1
            j = i + 1
            while j < n and frac[j] > 0.15:
                out.add(j); j += 1
        return out

    for r in _grow(frame_rows, rowfrac, h):
        content[max(r - 1, 0):r + 2, :] = False
    for c in _grow(frame_cols, colfrac, w):
        content[:, max(c - 1, 0):c + 2] = False
    return ink, content, bool(frame_rows or frame_cols)


def g_figink(spec, png_path):
    """HARD (v5.57, GAP-2026-08-20-FIGURAL-INK-CENSUS). Does every inked pixel
    lie inside the box the fitter MEASURED?

    G-FIGFIT is arithmetic over the fit record and is correct whenever its
    INPUT — the artist census — is complete. It cannot detect an incomplete
    census: ink the census never saw is ink the record never mentions, and the
    record says OK. This gate closes that by comparing the census box written
    at render time (fit.content_bbox_px) against the ink actually present in
    the saved PNG. It is NOT a pixel re-derivation of clearance (the Q9.6
    objection): the only question asked is "is there ink OUTSIDE the measured
    box?", and the superscript/subscript extent bias only ever makes the census
    box LARGER than the ink, so it can never produce a false positive here.
    Legacy output (no content_bbox_px) is silent, as every v5.57+ gate is for
    pre-v5.57 renders (EC-V18)."""
    np = _try_import("numpy")
    Image = _try_import("PIL.Image")
    if np is None or Image is None:
        return ["G-FIGINK: DORMANT — numpy/Pillow unavailable. " + PIP_INSTALL]
    f = (spec or {}).get("fit") or {}
    box = f.get("content_bbox_px")
    try:
        a = np.array(Image.open(png_path).convert("L")).astype(int)
    except Exception as e:
        return [f"G-FIGINK: DORMANT — cannot read {os.path.basename(png_path)}: {e}"]
    if is_native(spec):
        # v5.89: the canvas is the ink crop + margin, so the census box is the
        # whole canvas. The one defect left to catch is a CLIPPED stroke — ink
        # on the outermost row/column (an unframed native canvas has none).
        if (spec.get("style_option_frame") is True
                and str(spec.get("role", "")).startswith("option")):
            return []                  # the frame IS edge ink; only option canvases are framed
        edge = int((a[0] < 160).sum() + (a[-1] < 160).sum()
                   + (a[:, 0] < 160).sum() + (a[:, -1] < 160).sum())
        return [] if edge == 0 else [
            f"G-FIGINK: native raster {os.path.basename(png_path)} has {edge} ink "
            f"px on its outermost edge — a stroke was clipped by the crop."]
    ink, content, _framed = _ink_mask_and_frame(a, np)
    if not content.any():
        return []
    h, w = content.shape
    if not box:
        # LEGACY (pre-v5.57 render, no census box). The edge form of the same
        # check works on a FRAMED canvas alone: there the axes box IS the
        # canvas, the v5.55 fitter guaranteed the census box cleared it by
        # FIG_MIN_CLEARANCE_IN on every side, so content ink inside that band
        # is ink the census never saw. AMBER (W-FIGINK), the EC-V18 posture,
        # and it is what makes the ~200 delivered exams auditable for this
        # defect without re-rendering: on the reference paper it flagged five
        # option canvases whose horizontal substituent bond ran into the frame.
        if not _framed:
            return []
        rows = np.where(content.any(1))[0]; cols = np.where(content.any(0))[0]
        dpi = float((spec or {}).get("png_dpi") or FIGURAL_DPI)
        band = int(FIG_MIN_CLEARANCE_IN * dpi) - FIG_INK_TOL_PX
        margin = int(min(cols.min(), rows.min(), w - 1 - cols.max(), h - 1 - rows.max()))
        if margin >= band:
            return []
        side = ["left", "top", "right", "bottom"][int(np.argmin(
            [cols.min(), rows.min(), w - 1 - cols.max(), h - 1 - rows.max()]))]
        return [f"W-FIGINK: content ink lies {margin} px from the {side} frame "
                f"(clearance floor {band + FIG_INK_TOL_PX} px) in "
                f"{os.path.basename(png_path)} — a pre-v5.57 render whose census "
                f"missed a stroke (typically an axis-parallel bond drawn as an "
                f"annotation arrow); the stroke is clipped at the frame. "
                f"Re-render under v5.57."]
    # The census measures CONTENT, never chrome (ticks, tick labels, axis
    # titles, spines live outside or on the axes box by design — G-FIGFIT's
    # own docstring). So the comparison is confined to the axes-box INTERIOR.
    # On an axis-OFF render (every schematic / option / glyph, the class that
    # shipped Q44) no chrome can exist inside it and the gate is HARD. On an
    # axis-ON render gridlines and minor ticks may legitimately sit inside, so
    # the spine band is excluded and the finding is AMBER (W-FIGINK).
    axis_on = bool(f.get("axis_on", True))
    abox = f.get("axes_bbox_px")
    if abox:
        ax0, ay0, ax1, ay1 = abox
        shrink = 3 if axis_on else 0
        keep = np.zeros_like(content)
        keep[max(int(ay0) + shrink, 0):min(int(ay1) - shrink + 1, h),
             max(int(ax0) + shrink, 0):min(int(ax1) - shrink + 1, w)] = True
        content = content & keep
        if not content.any():
            return []
    gid = "W-FIGINK" if axis_on else "G-FIGINK"
    x0, y0, x1, y1 = box
    t = FIG_INK_TOL_PX
    lo_x, lo_y = max(int(x0 - t), 0), max(int(y0 - t), 0)
    hi_x, hi_y = min(int(x1 + t) + 1, w), min(int(y1 + t) + 1, h)
    outside = content.copy()
    outside[lo_y:hi_y, lo_x:hi_x] = False
    n_out = int(outside.sum())
    if n_out == 0:
        return []
    rows = np.where(outside.any(1))[0]; cols = np.where(outside.any(0))[0]
    sides = []
    if cols.max() >= hi_x: sides.append("right")
    if cols.min() < lo_x: sides.append("left")
    if rows.min() < lo_y: sides.append("top")
    if rows.max() >= hi_y: sides.append("bottom")
    return [f"{gid}: {n_out} px of ink ({n_out / float(content.sum()):.1%}) lie "
            f"OUTSIDE the content box the fitter measured "
            f"({', '.join(sides) or 'interior'}) in {os.path.basename(png_path)} — "
            f"the artist census missed a render path (an Annotation arrow, an "
            f"add_artist() child, a table or legend); the fitter windowed that "
            f"ink out and may have CLIPPED it at the frame."]


def g_figoptwindow(specs):
    """VOID_ITEM. Every option of a question must be drawn in the SAME data
    window on the SAME canvas.

    This is a correctness gate, not a tidiness one. When each option is fitted
    independently, a small molecule is magnified to fill its box and a large one
    is shrunk — so relative size, which in a structure question is MEANING,
    becomes an artefact of the renderer, and any option drawn at a visibly
    different scale is an answer cue. Q7b.6 already forbids a differing style
    budget; this closes the same hole on geometry.
    """
    if len(specs) < 2:
        return []
    if all(is_native(s) for s in specs):
        # v5.89: one token set (one bond length) and one canvas per set.
        tk = {json.dumps({k: (s.get("tokens") or {}).get(k)
                          for k in ("font_pt", "line_pt", "bond_pt")}, sort_keys=True)
              for s in specs}
        canv = {tuple(s.get("png_px") or ()) for s in specs}
        out = []
        if len(tk) != 1:
            out.append(f"G-FIGOPTWINDOW: native options drawn with {len(tk)} different "
                       f"token sets; bond length differs across the set (size cue).")
        if len(canv) != 1:
            out.append(f"G-FIGOPTWINDOW: native option canvases differ: {sorted(canv)}.")
        return out
    if any(is_native(s) for s in specs):
        return ["G-FIGOPTWINDOW: option set mixes native and matplotlib renders."]
    wins = []
    canv = set()
    for s in specs:
        f = s.get("fit") or {}
        w = f.get("data_window")
        if w is None:
            if is_legacy(s):
                return []
            return ["G-FIGOPTWINDOW: option set has no recorded data window; "
                    "options were fitted independently."]
        wins.append([round(float(v), 6) for v in w])
        canv.add(tuple(s.get("png_px") or ()))
    if len({tuple(w) for w in wins}) != 1:
        return [f"G-FIGOPTWINDOW: options were drawn in {len({tuple(w) for w in wins})} "
                f"different data windows; relative size is not comparable across "
                f"the option set and scale differences read as an answer cue."]
    if len(canv) != 1:
        return [f"G-FIGOPTWINDOW: option canvases differ: {sorted(canv)}."]
    return []


def render_option_set(draw_fns, out_paths, specs, palette=None):
    """Render a question's WHOLE option set in ONE shared, fitted window.

    Two passes by necessity: the common window cannot be known until every
    option has been drawn and measured once. Pass 1 fits each option alone and
    records its content window; pass 2 re-renders all of them in the UNION of
    those windows, so every option shares one canvas, one scale and one frame.

    This is the API S10-8 must call for figural options. render_figure() on its
    own is correct for a problem figure and INSUFFICIENT for an option set,
    because a per-option fit is exactly what makes the scales diverge.
    """
    if not (len(draw_fns) == len(out_paths) == len(specs)):
        raise FiguralError("G-FIGOPTWINDOW: draw_fns, out_paths and specs must "
                           "be the same length (one entry per option).")
    if len(specs) < 2:
        raise FiguralError("G-FIGOPTWINDOW: an option set needs >=2 options.")
    assert_option_identities(draw_fns)                          # v5.90 — G01 R1.2
    # v5.89: native structure options — one token set, one uniform canvas.
    if all(_is_native_draw(fn) for fn in draw_fns):
        return _render_native_option_set(draw_fns, out_paths, specs)
    if any(_is_native_draw(fn) for fn in draw_fns):
        raise FiguralError("G-FIGOPTWINDOW: an option set mixes native and "
                           "matplotlib draws; render every option the same way.")
    # v5.80 Q7b.14: ONE element-colour decision for the whole set. A draw_fn
    # made by corpus_io.structure_draw_fn exposes .coloured_elements (the set of
    # heteroatom symbols it would colour) and .set_element_colours(flag). If
    # the sets differ across options — e.g. three hydrocarbons and one alcohol
    # — heteroatom colour would single out an option, so EVERY option renders
    # black. Uniform sets keep their colours. Non-structure sets are untouched.
    # Q7b.13 first: colour_content is a property of the QUESTION, so one option
    # carrying it makes the whole set carry it (a set can never be half mono).
    if any(s.get("colour_content") for s in specs):
        for s in specs:
            if "colour_content" in s:
                s["colour_content"] = True
    _elem = [getattr(fn, "coloured_elements", None) for fn in draw_fns]
    if any(e is not None for e in _elem):
        _sets = {frozenset(e) for e in _elem if e is not None}
        _modes = {bool(getattr(fn, "element_colours", True)) for fn in draw_fns}
        _uniform = (len(_sets) == 1 and all(e is not None for e in _elem)
                    and len(_modes) == 1)
        # The set decision only ever DOWNGRADES to black. An author who drew
        # every option with element_colours=False is honoured, never recoloured.
        if not _uniform or any(s.get("colour_content") for s in specs):
            for fn in draw_fns:
                _set = getattr(fn, "set_element_colours", None)
                if callable(_set):
                    _set(False)
            _decision = "black"
        else:
            _decision = "black" if _modes == {False} else "uniform"
        for s in specs:
            if "element_colours" in s:
                s["element_colours"] = _decision
    wins, cwins = [], []
    for fn, p, s in zip(draw_fns, out_paths, specs):
        render_figure(fn, p, s, palette=palette)
        f = s.get("fit") or {}
        if f.get("data_window"):
            wins.append(f["data_window"])
        if f.get("content_window"):
            cwins.append(f["content_window"])
    if not wins:
        return specs
    # v5.61 (GAP-2026-08-22-FIGASPECT-SELF-FULFILLING). The canvas ASPECT comes
    # from the CONTENT extent, never from the fitted window. v5.55-v5.60 derived
    # it from the union of pass-1 data_windows — but apply_data_window() has
    # already inflated every one of those to the canvas aspect pass 1 rendered
    # on, so the "derivation" returned the default it started from: a square
    # molecule set stayed in a 0.72 landscape canvas, filled 41% of it, and
    # G-FIGFIT correctly BLOCKED a correct drawing. content_window is the raw
    # ink extent in data coordinates and carries no such imprint. Precedence:
    #   1. A canvas_aspect declared identically on EVERY spec of the set is the
    #      author's decision and is honoured EXACTLY — v5.60 silently clobbered
    #      it with the circular derivation, which disabled the documented
    #      workaround precisely where it was needed.
    #   2. Otherwise the aspect is derived from the union of content_windows,
    #      clamped to the [FIG_CANVAS_ASPECT_MIN, FIG_CANVAS_ASPECT_MAX] band.
    #   3. A set with no content_window at all (defensive; empty draws) keeps
    #      the v5.60 window-union derivation rather than crashing.
    # One aspect for the whole SET, so uniformity (Q4 / G-FIGOPTUNIF) is
    # preserved by construction — unchanged.
    swins = [f2 for f2 in
             ((s.get("fit") or {}).get("stroke_window") for s in specs) if f2]
    _decl = {s.get("canvas_aspect") for s in specs}
    if len(_decl) == 1 and None not in _decl:
        asp = float(_decl.pop())
    else:
        # Stroke union first: zoom-invariant pure geometry, so a square ring is
        # a square whatever canvas pass 1 happened to render on. Content union
        # (labels included) only when the set draws no strokes at all; window
        # union only in the degenerate no-measurement case.
        src = swins or cwins or wins
        cu = (min(w[0] for w in src), min(w[1] for w in src),
              max(w[2] for w in src), max(w[3] for w in src))
        cw = max(cu[2] - cu[0], 1e-9)
        ch = max(cu[3] - cu[1], 1e-9)
        asp = max(FIG_CANVAS_ASPECT_MIN, min(FIG_CANVAS_ASPECT_MAX, ch / cw))
    for s in specs:
        s["canvas_aspect"] = round(float(asp), 4)
    # Pass 2 seeds from the CONTENT union too: seeding from the pass-1 window
    # union would re-import the pass-1 canvas shape through the back door. The
    # clearance-deficit loop below grows it to the 0.05 in floor as before.
    if cwins:
        common = (min(w[0] for w in cwins), min(w[1] for w in cwins),
                  max(w[2] for w in cwins), max(w[3] for w in cwins))
    else:
        common = (min(w[0] for w in wins), min(w[1] for w in wins),
                  max(w[2] for w in wins), max(w[3] for w in wins))
    # Pass 2, with a bounded re-expansion. A shared window is applied AS GIVEN,
    # so an option whose labels moved during its own deconflict pass can still
    # sit closer to the frame than the floor. The window is then grown for ALL
    # options by the single worst factor — never per option, because a per-option
    # correction is exactly the scale divergence G-FIGOPTWINDOW exists to stop.
    for _ in range(6):
        for fn, p, s in zip(draw_fns, out_paths, specs):
            render_figure(fn, p, s, palette=palette, window=common)
        deficit = 0.0
        for s in specs:
            f = s.get("fit") or {}
            c = float(f.get("clearance_in", FIG_MIN_CLEARANCE_IN))
            deficit = max(deficit, FIG_MIN_CLEARANCE_IN - c)
        if deficit <= 1e-4:
            break
        # grow the window so the worst option gains `deficit` inches on each side
        w = common[2] - common[0]
        h = common[3] - common[1]
        gx = max(deficit / max(float(specs[0]["display_in"]), 1e-9) * w * 3.0,
                 0.004 * w)
        gy = gx * (h / max(w, 1e-9))
        common = (common[0] - gx, common[1] - gy, common[2] + gx, common[3] + gy)
    set_fill = max([float((s.get("fit") or {}).get("content_fill_frac", 0.0))
                    for s in specs] or [0.0])
    for s in specs:
        if s.get("fit"):
            s["fit"]["window_shared"] = True
            s["fit"]["set_fill_frac"] = round(set_fill, 4)
            s["fit"]["status"] = ("OK" if (s["fit"]["clearance_in"] + 1e-4
                                           >= FIG_MIN_CLEARANCE_IN
                                           and s["fit"]["collisions_after"] == 0)
                                  else "RESIDUAL")
    return specs


# =============================================================================
# v5.89 — GAP-2026-11-02 F2/F3: MARK-IFF-NAMED, OVERPRINT, BOND ORDER
# =============================================================================
# A mark (underline, asterisk, letter, arrow, bold bond) appears on a figure IF
# AND ONLY IF the stem names the site, and the stem names the SAME device that
# is drawn. Measured defect: 22 of 40 problem figures of a delivered paper were
# marked though no stem named a site, and several marks pointed at the answer
# (stereocentres circled in "count the stereoisomers"; the CH2 that loses
# hydride). The author DECLARES marked_sites=[{site, device, stem_phrase}] at S7;
# this gate verifies the declaration against the stem and against what the
# renderer actually drew. English default lexicon; Step 5 may extend it from the
# exam's own stems (FIGURE_STYLE_PROFILE.site_mark_lexicon_extra).
SITE_MARK_LEXICON = {
    "underline": r"\bunderlined?\b",
    "highlight": r"\bhighlighted\b|\bshown in (bold|colou?r)\b|\bin bold\b",
    # 2026.11.02 B1: a mark word names a SITE only beside a site noun ("the carbon
    # indicated", "marked by an arrow"); bare "indicated" / "arrow" is ordinary
    # reaction wording ("the reagent over the arrow", "the reaction indicated below").
    "marked": (r"\b(atoms?|carbons?|bonds?|protons?|hydrogens?|sites?|positions?|groups?)\s+"
               r"(marked|indicated|pointed\s+(out|to)|shown\s+by\s+(an?\s+)?arrows?)\b"
               r"|\b(marked|indicated|pointed)\s+(by|with)\s+(an?\s+)?arrows?\b"
               r"|\b(encircled|circled)\b"),
    "asterisk": r"\(\s*\*\s*\)|\basterisk(ed)?\b|\bstarred\b",
    "letters": (r"\b(sites?|positions?|protons?|carbons?|bonds?|hydrogens?)\s+"
                r"(\(?[a-h]\)?(\s*,\s*|\s+and\s+|\s+or\s+))+\(?[a-h]\)?\b"
                r"|\bH\s?[a-h]\b|\bH_?\{?[a-h]\}?\b"),
    # B1: only C-numbered locants ("the C2–C3 bond", "carbon C-4", "the C3 carbon");
    # "position 2 of pyridine" is nomenclature, not a drawn site.
    "locants": (r"\bC-?\d+\s*[-–]\s*C-?\d+\s+bond\b|\b(carbon|atom)\s+C-?\d+\b"
                r"|\bC-?\d+\s+(carbon|atom)\b"),
    "isotope_label": (r"\b(¹⁴C|13C|¹³C|14C|D|²H|¹⁸O|18O|deuterium|tritium)[- ]?"
                      r"label(l)?ed\b"),
}
CASE_SENSITIVE_LEXICON = ("letters",)
# drawn device -> lexicon entries whose words may name it in the stem (F2 e.3)
DEVICE_WORDS = {
    "underline": ("underline",),
    "asterisk": ("asterisk", "isotope_label"),
    "letter": ("letters", "locants"),
    "arrow": ("marked",),
    "bold": ("highlight", "marked"),
}
MARK_DEVICES = tuple(DEVICE_WORDS)


def _lexicon(extra=None):
    lex = dict(SITE_MARK_LEXICON)
    for i, rx in enumerate(extra if isinstance(extra, (list, tuple)) else ()):
        if isinstance(rx, str) and rx:
            lex[f"extra_{i}"] = rx
    return lex


def stem_site_matches(stem, lexicon_extra=None):
    """[(lexicon_key, matched_text)] for every site-naming phrase in the stem.
    Case-insensitive except 'letters' (so placeholder A / B / P never match)."""
    out = []
    for k, rx in _lexicon(lexicon_extra).items():
        flags = 0 if k in CASE_SENSITIVE_LEXICON else re.IGNORECASE
        try:
            for m in re.finditer(rx, stem if isinstance(stem, str) else "", flags):
                out.append((k, m.group(0)))
        except re.error:
            continue
    return out


def stem_names_site(stem, lexicon_extra=None):
    return bool(stem_site_matches(stem, lexicon_extra))


def _mark_ix(v):
    """An index / tile as its canonical text: 1 and 1.0 (a JSON round trip of a
    float) are the same site; anything else keeps str()."""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v)


def _mark_key(m):
    m = m if isinstance(m, dict) else {}
    site = m.get("site") if isinstance(m.get("site"), dict) else {}
    dev = str(m.get("device"))
    # v5.89: a letter mark is identified by its letter too ("carbon b" != drawn "a").
    txt = str((m or {}).get("text") or "").strip() if dev == "letter" else ""
    # 2026.11.02 B3: a scheme mark is identified by its TILE too (index into
    # render_scheme's .tiles); a single-molecule figure has none. A missing tile
    # reads as None on BOTH sides, so an untiled declaration still matches a
    # single-molecule figure and never matches a tile mark of a scheme.
    tile = (m or {}).get("tile", site.get("tile") if isinstance(site, dict) else None)
    return (str(site.get("kind")), _mark_ix(site.get("index", site.get("name"))), dev, txt,
            "" if tile is None else _mark_ix(tile))


def g_figmark(spec, stem=None, lexicon_extra=None):
    """VOID_ITEM -> repair ladder R1 (MARK-IFF-NAMED, Q7b.8'). Checks:
    (i)   every declared stem_phrase occurs verbatim in the stem;
    (ii)  the picture carries exactly the declared marks (renderer record);
    (iii) an empty declaration means the picture carries NO mark of any kind;
    (iv)  a stem that names a site (lexicon) has a declared phrase covering it;
    (v)   the device word in each stem_phrase names the device drawn;
    plus  any mark the renderer could not place clear of labels (marks_failed).
    2026.11.02 B3: a scheme's marks carry 'tile' (render_scheme .tiles index) and
    are matched with it; a declaration without 'tile' matches an untiled mark only.
    Silent on sidecars written before v5.89 and on non-chemistry figures that
    declare nothing (EC-V18).
    A malformed sidecar (native_meta / marks_drawn / marks_failed / highlight of the
    wrong JSON type, a non-text stem) is a FINDING, never an exception."""
    sp = spec if isinstance(spec, dict) else {}
    if "render_mode" not in sp:
        return []                                   # pre-v5.89 sidecar
    declared = sp.get("marked_sites")
    if declared is None and not (sp.get("chem") or is_native(sp)):
        return []
    out = []
    stem = stem if stem is not None else sp.get("stem")
    if stem is not None and not isinstance(stem, str):
        out.append(f"G-FIGMARK: stem is not text ({type(stem).__name__}); the stem checks "
                   f"could not run.")
        stem = None
    if declared is None:
        declared = []
        out.append("G-FIGMARK: chemistry figure carries no marked_sites declaration "
                   "(S7 must declare [] when the stem names no site).")
    # a malformed declaration is a FINDING (ladder R1), never a crash that would drop the
    # whole figure from the audit
    if not isinstance(declared, list):
        out.append(f"G-FIGMARK: marked_sites is not a list ({type(declared).__name__}).")
        declared = []
    _bad_decl = [m for m in declared
                 if not isinstance(m, dict) or not isinstance(m.get("site"), dict)]
    if _bad_decl:
        out.append(f"G-FIGMARK: malformed declaration(s) {_bad_decl[:3]!r} — each entry is "
                   f"{{'site': {{'kind', 'index'|'name'}}, 'device', 'stem_phrase'}}.")
        declared = [m for m in declared if m not in _bad_decl]
    meta = sp.get("native_meta") or {}
    if not isinstance(meta, dict):
        out.append(f"G-FIGMARK: native_meta is not a dict ({type(meta).__name__}).")
        meta = {}
    drawn = meta.get("marks_drawn") or sp.get("marks_drawn") or []
    if not isinstance(drawn, (list, tuple)):
        out.append(f"G-FIGMARK: marks_drawn is not a list ({type(drawn).__name__}).")
        drawn = []
    drawn = list(drawn)
    legacy_hl = sp.get("highlight") or {}
    if isinstance(legacy_hl, dict) and (legacy_hl.get("atoms") or legacy_hl.get("bonds")):
        _hl = {}
        for _k in ("bonds", "atoms"):
            _v = legacy_hl.get(_k) or []
            if not isinstance(_v, (list, tuple)):
                out.append(f"G-FIGMARK: highlight.{_k} is not a list ({type(_v).__name__}).")
                _v = []
            _hl[_k] = _v
        drawn += [{"site": {"kind": "bond", "index": b}, "device": "bold"}
                  for b in _hl["bonds"]]
        drawn += [{"site": {"kind": "atom", "index": a}, "device": "asterisk"}
                  for a in _hl["atoms"]]
    for m in declared:
        ph = (m or {}).get("stem_phrase") or ""
        if not isinstance(ph, str):
            out.append(f"G-FIGMARK: stem_phrase {ph!r} is not text.")
            ph = ""
        dev = (m or {}).get("device")
        if dev not in MARK_DEVICES:
            out.append(f"G-FIGMARK: declared device {dev!r} is not one of {MARK_DEVICES}.")
            continue
        if stem is not None and (not ph or ph not in stem):
            out.append(f"G-FIGMARK: stem_phrase {ph!r} does not occur verbatim in the stem.")
        if dev == "letter":
            txt = str((m or {}).get("text") or "").strip()
            if not txt:
                out.append("G-FIGMARK: a letter mark declares no 'text' (the letter the stem names).")
            elif not re.search(r"(?:(?<![A-Za-z])|(?<=H))" + re.escape(txt) + r"(?![A-Za-z])", ph):
                out.append(f"G-FIGMARK: letter {txt!r} does not occur in its stem_phrase {ph!r}.")
        keys = {k for k, _ in stem_site_matches(ph, lexicon_extra)}
        if ph and not keys & set(DEVICE_WORDS[dev]):
            out.append(f"G-FIGMARK: stem_phrase {ph!r} does not name the drawn device "
                       f"{dev!r} (allowed words: {DEVICE_WORDS[dev]}).")
    dset = {_mark_key(m) for m in declared}
    rset = {_mark_key(m) for m in drawn}
    if not declared and drawn:
        out.append(f"G-FIGMARK: {len(drawn)} mark(s) drawn but the stem names no site "
                   f"— an unnamed mark is an answer cue (Q7b.8').")
    elif dset != rset:
        out.append(f"G-FIGMARK: drawn marks {sorted(rset)} differ from declared "
                   f"{sorted(dset)}.")
    _mf = meta.get("marks_failed")
    if _mf and not isinstance(_mf, (list, tuple)):
        out.append(f"G-FIGMARK: marks_failed is not a list ({type(_mf).__name__}).")
    elif _mf:
        out.append(f"G-FIGMARK: {len(_mf)} declared mark(s) could not "
                   f"be placed clear of labels and bonds.")
    if stem is not None:
        named = stem_site_matches(stem, lexicon_extra)
        covered = " ".join(str((m or {}).get("stem_phrase") or "") for m in declared
                       if isinstance((m or {}).get("stem_phrase") or "", str))
        for k, txt in named:
            if txt not in covered:
                out.append(f"G-FIGMARK: the stem names a site ({txt!r}, {k}) that no "
                           f"declared stem_phrase covers.")
                break
    return out


def _meta_count(v):
    """A sidecar pixel / band / line count -> (int, None), or (None, why) when it is
    not a finite whole number (str 'x', inf, nan, a list...). Never raises: a
    malformed sidecar is a finding, not an exception (fuzz 2026-11-02)."""
    if v is None or v == "":
        return 0, None
    try:
        if isinstance(v, float) and not math.isfinite(v):
            raise ValueError("non-finite")
        if isinstance(v, (list, tuple, dict, set)):
            raise TypeError(type(v).__name__)
        return int(v), None
    except (TypeError, ValueError, OverflowError):
        return None, f"{v!r}"[:40]


def _native_meta_dict(sp, gate, out):
    meta = sp.get("native_meta") or {}
    if not isinstance(meta, dict):
        out.append(f"{gate}: native_meta is not a dict ({type(meta).__name__}) — "
                   f"re-render natively.")
        return {}
    return meta


def g_figoverprint(spec):
    """VOID_ITEM -> ladder R1. Differential render: pixels inside any atom-label
    box that change when the marks are drawn (corpus_io computes overprint_px
    from the marked vs unmarked native renders at the renderer's own label
    coordinates). Legacy highlighted structures are reported AMBER. An
    unreadable overprint_px (str / inf / nan) is a finding, never an exception."""
    sp = spec if isinstance(spec, dict) else {}
    if is_native(sp):
        out = []
        n, bad = _meta_count(_native_meta_dict(sp, "G-FIGOVERPRINT", out).get("overprint_px"))
        if bad is not None:
            return out + [f"G-FIGOVERPRINT: overprint_px {bad} is not a pixel count — "
                          f"the overprint check could not run; re-render natively."]
        return out if n == 0 else out + [
            f"G-FIGOVERPRINT: a mark changes {n} px inside atom-label boxes — a "
            f"label is overprinted."]
    hl = sp.get("highlight") or {}
    if "render_mode" in sp and isinstance(hl, dict) and (hl.get("atoms") or hl.get("bonds")):
        return ["W-FIGOVERPRINT: legacy opaque highlight band (6x line width) on a "
                "structure — may overprint atom labels; re-render natively."]
    return []


def g_figbondorder(spec):
    """VOID_ITEM -> ladder R1. A highlighted single bond must never read as a
    double bond. The native renderer draws NO highlight bands and a 'bold'
    mark as ONE line, so highlight_bands must be 0. Legacy highlighted bonds
    are reported AMBER (they are the measured defect: Q13/Q24/Q32).
    Unreadable numeric fields (str / inf / nan) are findings, never exceptions."""
    sp = spec if isinstance(spec, dict) else {}
    if is_native(sp):
        out = []
        meta = _native_meta_dict(sp, "G-FIGBONDORDER", out)
        n, bad = _meta_count(meta.get("highlight_bands"))
        if bad is not None:
            out.append(f"G-FIGBONDORDER: highlight_bands {bad} is not a count — the "
                       f"band check could not run; re-render natively.")
        elif n != 0:
            out.append(
            f"G-FIGBONDORDER: {n} highlight band(s) on a native structure — a "
            f"single bond can read as a double bond.")
        # 2026.11.02 B2: the converse defect. ONE thick bar laid along a double /
        # triple bond fills the gap between its lines, so C=C prints as a single
        # bar. corpus_io records the bond's drawn line count ('bond_lines') and
        # how many lines the bold mark thickened ('bold_lines'); fewer bold lines
        # than drawn lines means the multiple bond was overpainted as one.
        _md = meta.get("marks_drawn") or []
        if not isinstance(_md, (list, tuple)):
            out.append(f"G-FIGBONDORDER: marks_drawn is not a list ({type(_md).__name__}).")
            _md = []
        for m in _md:
            if not isinstance(m, dict) or m.get("device") != "bold":
                continue
            _site = m.get("site") if isinstance(m.get("site"), dict) else {}
            if _site.get("kind") != "bond":
                continue
            lines = m.get("bond_lines")
            if lines is None:
                try:
                    order = float(m.get("bond_order") or 0)
                except (TypeError, ValueError, OverflowError):
                    order = 0.0
                if not math.isfinite(order):
                    order = 0.0
                lines = int(round(order)) if order >= 2 else 1
            lines, bad_l = _meta_count(lines or 1)
            bold, bad_b = _meta_count(m.get("bold_lines") or 1)
            if bad_l is not None or bad_b is not None:
                out.append(f"G-FIGBONDORDER: bold mark on bond {_site.get('index')!r} has an "
                           f"unreadable line count (bond_lines {bad_l or lines!r}, bold_lines "
                           f"{bad_b or bold!r}) — re-render natively.")
                continue
            if lines >= 2 and bold < lines:
                out.append(f"G-FIGBONDORDER: bold mark on bond "
                           f"{_site.get('index')} drawn as one bar "
                           f"over a {lines}-line bond — the multiple bond reads "
                           f"as a single bond.")
        return out
    hl = sp.get("highlight") or {}
    if "render_mode" in sp and isinstance(hl, dict) and hl.get("bonds"):
        return [f"W-FIGBONDORDER: {len(hl['bonds'])} legacy highlight band(s) on bonds "
                f"— a single bond may read as a double bond; re-render natively."]
    return []


def g_orgproof(spec):
    """VOID_ITEM (v5.97 — GAP-2026-11-10 G-12 F-12.5, LAW-ORG-8 DIAGRAM-PROOF). An ORGANIC figure (spec['organic']
    True) certifies only with all three proofs in spec['proof']: identity_ok (the molecule re-perceived from the
    drawn coordinates / projection rules equals the intended one), vision_ok (C_VISION_READS fresh vision
    read-backs equal it) and gates_ok (geometry + drawing-chemistry + size gates). A non-organic figure is
    out of scope. The ITEM is replaced; the run never halts."""
    sp = spec or {}
    if sp.get("organic") is not True:
        return []
    pr = sp.get("proof") if isinstance(sp.get("proof"), dict) else {}
    miss = [k for k in ("identity_ok", "vision_ok", "gates_ok") if pr.get(k) is not True]
    if not miss:
        return []
    return [f"G-ORGPROOF: organic figure lacks {', '.join(miss)} — re-depict / re-read, else replace the item "
            f"(LAW-ORG-8)."]


def audit_figure(spec, png_path, descr=None, stem=None, lexicon_extra=None):
    """Run every gate. Returns (hard_failures, warnings).
    v5.89: stem / lexicon_extra feed G-FIGMARK (the sidecar's own stem is used
    when stem is None)."""
    hard = []
    hard += g_figdpi(spec, png_path)
    hard += g_figdegen(spec, png_path)
    hard += g_figscale(spec, png_path)
    hard += g_figlabel(spec)
    hard += g_figfit(spec)                 # v5.55 Q10 — ink inside the frame
    _ink = g_figink(spec, png_path)        # v5.57 — census == pixels
    hard += [x for x in _ink if x.startswith("G-FIGINK") and "DORMANT" not in x]
    hard += g_figcollide(spec)             # v5.55 Q11 — no overprinted labels
    hard += g_orgproof(spec)               # v5.97 G-12 — identity + vision + gates proofs
    hard += g_figcolour(spec, png_path)
    hard += g_figaccent(spec, png_path)
    hard += g_figmono(spec, png_path)
    hard += g_figseries(spec)
    hard += g_figcvd(spec, png_path)
    hard += g_figglyph(spec, png_path)
    hard += g_figtextink(spec)              # v5.80 Q7b.9
    hard += g_figseriescap(spec)            # v5.80 Q7b.12
    hard += g_figfilladj(spec)              # v5.80 Q7b.11
    hard += g_figcolourcontent(spec, png_path)   # v5.80 Q7b.13
    # v5.89 GAP-2026-11-02: MARK-IFF-NAMED, overprint, bond order. A W-* line
    # (legacy highlight) is advisory and goes to warn.
    for _g in (g_figmark(spec, stem, lexicon_extra), g_figoverprint(spec),
               g_figbondorder(spec)):
        hard += [x for x in _g if not x.startswith("W-")]
    _adv = [x for x in g_figoverprint(spec) + g_figbondorder(spec) if x.startswith("W-")]
    warn = list(_adv)
    _lpx = g_figlabel_pixels(spec, png_path)
    hard += [x for x in _lpx if x.startswith("G-FIGLABELPX")]
    warn += [x for x in _lpx if not x.startswith("G-FIGLABELPX")]
    warn += [x for x in _ink if not (x.startswith("G-FIGINK") and "DORMANT" not in x)]
    warn += g_figfit_pixels(spec, png_path)   # v5.55 — legacy-auditable
    warn += g_figalt(descr)
    return hard, warn


# =============================================================================
# SELF-TEST — python3 figural_core.py --self-test  →  "SELF-TEST: N/N PASS"
#
# CLAUDE.md: "that self-test MUST contain a fixture that fails on the defect it
# was written for. A regression test that passes on the broken code tests
# nothing." Fixtures D1/D2/D5 below reproduce the SHIPPED defects and assert
# that the gates catch them.
# =============================================================================
def self_test():
    import tempfile
    passed = total = 0
    fails = []

    def check(name, cond):
        nonlocal passed, total
        total += 1
        if cond:
            passed += 1
        else:
            fails.append(name)

    tmp = tempfile.mkdtemp()

    def draw2(ax, series, palette):
        xs = list(range(0, 11))
        for i, s in enumerate(series):
            ax.plot(xs, [(i + 1) * v ** 0.5 for v in xs],
                    color=s["colour"], linestyle=s["linestyle"],
                    marker=s["marker"], label=s["label"])
        ax.set_xlabel("PPFD (µmol photons m⁻² s⁻¹)")
        ax.set_ylabel("Net CO₂ assimilation (µmol m⁻² s⁻¹)")
        ax.legend()

    # ---- the corrected path must be clean --------------------------------
    spec = make_figure_spec(
        4, "data_series", FIG_PROBLEM_DISPLAY_IN,
        series=series_defaults(2),
        axes={"x": {"title": "PPFD", "units": "µmol photons m⁻² s⁻¹"},
              "y": {"title": "Net CO₂ assimilation", "units": "µmol m⁻² s⁻¹"}},
        key_mode="legend")
    png = os.path.join(tmp, "ok.png")
    render_figure(draw2, png, spec)

    check("scale_is_exactly_one", abs(spec["placement_scale"] - 1.0) <= 0.02)
    check("saved_px_is_deterministic",
          spec["png_px"][0] == round(FIG_PROBLEM_DISPLAY_IN * FIGURAL_DPI))
    hard, warn = audit_figure(spec, png, descr=alt_text(spec))
    check("corrected_render_has_no_hard_failure", hard == [])
    check("alt_text_non_empty", bool(alt_text(spec).strip()))
    check("headroom_is_retired", FIG_NATIVE_HEADROOM == 1.0)

    # ---- FIXTURE D-1: monochrome data figure (the JAM defect) -------------
    # 0 of 55 shipped images contained a single coloured pixel.
    mono_spec = make_figure_spec(4, "data_series", FIG_PROBLEM_DISPLAY_IN,
                                 series=series_defaults(2, monochrome=True),
                                 key_mode="legend")
    mono_png = os.path.join(tmp, "mono.png")
    render_figure(draw2, mono_png, mono_spec)
    check("D1_monochrome_data_figure_is_caught",
          any("G-FIGCOLOUR" in m for m in g_figcolour(mono_spec, mono_png)))

    # ---- FIXTURE D-7 (v5.46): all-black schematic / data_single -----------
    # GAP-2026-08-07-FIGACCENT. IIT JAM PHYSICS Mock01 shipped 16/16 figures
    # at 0.0000% coloured pixels while IIT JAM BIOTECH Mock01 shipped accented
    # ones; both passed every gate. This fixture reproduces the shipped defect
    # (a schematic drawn entirely in black) and asserts G-FIGACCENT catches
    # it; the accented render of the SAME geometry must pass.
    def draw_schem(ax, series, palette, ink="#000000"):
        ax.plot([0, 1, 2], [0, 1, 0], color="#000000", lw=FIG_MIN_STROKE_PT)
        ax.plot([0.8, 1.2], [0.5, 0.5], color=ink, lw=3.0)   # interrogated item
        ax.set_xlabel("position"); ax.set_ylabel("level")
    schem_black = make_figure_spec(7, "schematic", FIG_PROBLEM_DISPLAY_IN,
                                   series=series_defaults(1, monochrome=True))
    p_black = os.path.join(tmp, "schem_black.png")
    render_figure(lambda ax, s, pal: draw_schem(ax, s, pal, "#000000"),
                  p_black, schem_black)
    check("D7_all_black_schematic_is_caught",
          any("G-FIGACCENT" in m for m in g_figaccent(schem_black, p_black)))
    schem_acc = make_figure_spec(7, "schematic", FIG_PROBLEM_DISPLAY_IN,
                                 series=series_defaults(1))
    p_acc = os.path.join(tmp, "schem_acc.png")
    render_figure(lambda ax, s, pal: draw_schem(ax, s, pal, pal[0]),
                  p_acc, schem_acc)
    check("D7_accented_schematic_passes", g_figaccent(schem_acc, p_acc) == [])
    # data_series is G-FIGCOLOUR territory, never G-FIGACCENT's — no double gate
    check("D7_accent_gate_ignores_data_series",
          g_figaccent(mono_spec, mono_png) == [])
    # reasoning_glyph is exempt: monochrome there is MANDATORY (G-FIGMONO)
    check("D7_accent_gate_ignores_reasoning_glyph",
          g_figaccent({"class": "reasoning_glyph"}, p_black) == [])
    # EC-V18: a legacy figure with no sidecar must stay silent
    check("D7_accent_gate_is_legacy_safe", g_figaccent({}, p_black) == [])
    # WIRING, not just logic: the audit pipeline reaches this gate ONLY through
    # audit_figure(). Found by mutation testing 2026-08-07 — with the += line
    # deleted every fixture stayed green, the exact hollow-branch class
    # audit_mutation.py exists for. This fixture kills that mutant.
    _h7, _w7 = audit_figure(schem_black, p_black)
    check("D7_accent_finding_flows_through_audit_figure",
          any("G-FIGACCENT" in m for m in _h7))
    _h7c, _w7c = audit_figure(schem_acc, p_acc)
    check("D7_accented_is_clean_through_audit_figure",
          not any("G-FIGACCENT" in m for m in _h7c))
    check("D7_accent_gate_never_blocks",
          severity_of("G-FIGACCENT") == "AMBER"
          and "G-FIGACCENT" in NEVER_BLOCKING_ON_COLOUR
          and AUDIT_GATE_ID["G-FIGACCENT"] == "A-FIGACCENT")
    # v5.46 palette plumbing: an override must reach the draw and stay
    # backwards compatible when omitted
    ovr_spec = make_figure_spec(7, "schematic", FIG_PROBLEM_DISPLAY_IN,
                                series=series_defaults(1))
    p_ovr = os.path.join(tmp, "schem_ovr.png")
    render_figure(lambda ax, s, pal: draw_schem(ax, s, pal, pal[0]),
                  p_ovr, ovr_spec, palette=["#D55E00"])
    check("D7_palette_override_reaches_draw_fn",
          g_figaccent(ovr_spec, p_ovr) == [])

    # ---- FIXTURE D-2: headroom halving (S = 0.500 on 24/24 option canvases)
    halved = dict(spec)
    halved["placement_scale"] = 0.500
    check("D2_halved_placement_is_caught",
          any("G-FIGSCALE" in m for m in g_figscale(halved)))

    # ---- FIXTURE D-5: label below the on-page floor -----------------------
    tiny = dict(spec)
    tiny["placement_scale"] = 0.500
    tiny["font_pt_native"] = {"body": 10.0, "small": 9.0, "floor": 9.0}
    check("D5_sub_floor_label_is_caught",
          any("G-FIGLABEL" in m for m in g_figlabel(tiny)))
    check("D5_gate_is_arithmetic_not_pixels",
          g_figlabel(tiny) and "pt on page" in g_figlabel(tiny)[0])

    # ---- the long-label false positive that sank the GAP-R2 renderer ------
    # Identical font request, long scientific axis titles. Must NOT hard-fail.
    check("long_scientific_labels_do_not_hard_fail", hard == [])

    # ---- colour-only encoding --------------------------------------------
    colour_only = make_figure_spec(9, "data_series", 4.0, series=[
        {"id": "a", "label": "A", "colour": "#0072B2", "linestyle": "-", "marker": "o"},
        {"id": "b", "label": "B", "colour": "#D55E00", "linestyle": "-", "marker": "o"}])
    check("colour_only_encoding_is_caught",
          any("G-FIGSERIES" in m for m in g_figseries(colour_only)))
    check("redundant_encoding_passes", g_figseries(spec) == [])

    # ---- CVD ---------------------------------------------------------------
    check("okabe_ito_pairs_are_cvd_safe", g_figcvd(spec) == [])
    check("duplicate_declared_colour_is_caught",
          any("same colour" in m for m in g_figcvd(
              {"series": [{"id": "a", "colour": "#0072B2"},
                          {"id": "b", "colour": "#0072B2"}]})))
    check("cvd_gate_is_pixel_free_and_reproducible",
          g_figcvd(spec) == g_figcvd(spec) == [])
    check("cvd_constants_are_pinned",
          all(isinstance(v, (int, float)) for v in
              (CVD_QUANT, CVD_MIN_AREA, CVD_SAT_MIN, LUMA_ADVISORY_SEP, DEUT_MIN_SEP)))

    # ---- reasoning glyphs stay monochrome ---------------------------------
    def draw_glyph(ax, series, palette):
        ax.add_patch(__import__("matplotlib").patches.Rectangle(
            (0.1, 0.1), 0.8, 0.8, fill=False, lw=FIG_MIN_STROKE_PT,
            edgecolor=palette[0]))
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    gspec = make_figure_spec(1, "reasoning_glyph", FIG_OPT_DISPLAY_IN,
                             role="option")
    gpng = os.path.join(tmp, "glyph.png")
    render_figure(draw_glyph, gpng, gspec)
    check("reasoning_glyph_renders_monochrome",
          coloured_fraction(gpng) < 0.005)
    check("reasoning_glyph_exempt_from_colour_gate",
          g_figcolour(gspec, gpng) == [])
    check("option_canvas_scale_is_one",
          abs(gspec["placement_scale"] - 1.0) <= 0.02)

    # ---- option canvas uniformity ------------------------------------------
    g2 = make_figure_spec(1, "reasoning_glyph", FIG_OPT_DISPLAY_IN, role="option")
    gpng2 = os.path.join(tmp, "glyph2.png")
    render_figure(draw_glyph, gpng2, g2)
    check("uniform_option_canvases_pass",
          g_figoptunif([gspec, g2], [gpng, gpng2]) == [])
    g3 = make_figure_spec(1, "reasoning_glyph", 2.0, role="option")
    gpng3 = os.path.join(tmp, "glyph3.png")
    render_figure(draw_glyph, gpng3, g3)
    check("non_uniform_option_canvases_are_caught",
          g_figoptunif([gspec, g3], [gpng, gpng3]) != [])

    # ---- class discipline ---------------------------------------------------
    try:
        make_figure_spec(1, "chart", 4.0)
        check("unknown_class_is_hard", False)
    except FiguralError:
        check("unknown_class_is_hard", True)
    try:
        make_figure_spec(1, "data_series", 4.0, series=series_defaults(1))
        check("data_series_needs_two_series", False)
    except FiguralError:
        check("data_series_needs_two_series", True)

    # ---- OWNER DIRECTIVE: no colour condition may ever halt ----------------
    for g in ("G-FIGCOLOUR", "G-FIGCVD", "G-FIGSERIES", "G-FIGMONO"):
        check(f"colour_gate_never_blocking_{g}",
              severity_of(g) != "BLOCKING")
    check("mono_leak_voids_item_not_run", severity_of("G-FIGMONO") == "VOID_ITEM")
    check("triage_never_raises",
          isinstance(triage(["G-FIGCOLOUR: x", "G-FIGSCALE: y"], spec), dict))
    check("triage_puts_colour_in_amber",
          "G-FIGCOLOUR: x" in triage(["G-FIGCOLOUR: x"], spec)["AMBER"])
    # EC-V18: legacy output (no sidecar) must never hit a BLOCKING verdict
    _legacy = triage(["G-FIGSCALE: s=0.500", "G-FIGCOLOUR: mono"], None)
    check("EC-V18_legacy_downgrades_to_amber", _legacy["BLOCKING"] == [])
    check("EC-V18_legacy_still_reports_loudly", len(_legacy["AMBER"]) == 2)
    # v5.33 output DOES trip the regression detector
    _regressed = dict(spec); _regressed["placement_scale"] = 0.5
    check("v533_regression_is_blocking",
          triage(g_figscale(_regressed), _regressed)["BLOCKING"] != [])

    # ---- DEPENDENCY ABSENCE MUST NEVER RAISE IN AN AUDIT --------------------
    # Step 0 installs python-docx only. Every gate must survive a missing
    # package, because an audit that dies takes ~200 projects with it.
    # Blocks importlib.import_module too, which a builtins.__import__ hook does
    # NOT: import_module drives the import system directly. An earlier version
    # of this fixture patched __import__ only, so nothing was ever blocked and
    # all six cases passed against unguarded code — a test that proves nothing.
    import sys as _sys

    class _Blocker:
        def __init__(self, names):
            self.names = tuple(names)

        def find_module(self, fullname, path=None):
            return self.find_spec(fullname, path)

        def find_spec(self, fullname, path=None, target=None):
            if fullname.split(".")[0] in self.names:
                raise ImportError(f"blocked {fullname}")
            return None

    for _blocked in (("numpy",), ("PIL",), ("scipy",), ("fontTools",),
                     ("numpy", "PIL"), ("numpy", "PIL", "scipy", "fontTools")):
        _evicted = {k: v for k, v in _sys.modules.items()
                    if k.split(".")[0] in _blocked}
        for k in _evicted:
            del _sys.modules[k]
        _bl = _Blocker(_blocked)
        _sys.meta_path.insert(0, _bl)
        try:
            _h, _w = audit_figure(spec, png, descr="x")
            _ok_run, _t = True, triage(_h + _w, spec)
        except Exception:                                      # noqa: BLE001
            _ok_run, _t = False, None
        finally:
            _sys.meta_path.remove(_bl)
            _sys.modules.update(_evicted)
        _tag = "_".join(_blocked)
        check(f"audit_survives_missing_{_tag}", _ok_run)
        check(f"missing_{_tag}_never_blocks",
              _ok_run and _t["BLOCKING"] == [])
        check(f"missing_{_tag}_is_reported_not_silent",
              _ok_run and (len(_t["AMBER"]) > 0
                           or _blocked in (("scipy",), ("fontTools",))))

    check("preflight_never_raises", isinstance(preflight(), dict))
    check("preflight_names_missing_packages",
          "missing" in preflight() and "pip" in preflight())
    check("dependencies_are_declared", set(DEPENDENCIES) >= {
        "matplotlib", "PIL", "numpy", "scipy", "fontTools"})
    check("dormant_findings_route_to_amber",
          triage(["G-FIGDPI: DORMANT — Pillow unavailable"], spec)["AMBER"] != [])
    check("dormant_findings_never_block",
          triage(["G-FIGDPI: DORMANT — x", "G-FIGSCALE: DORMANT — y"],
                 spec)["BLOCKING"] == [])

    # ---- EC-V18: a gate must NEVER raise on legacy output (no sidecar) ------
    # An earlier draft indexed spec["class"] and raised KeyError on the first
    # delivered drawing, which would have crashed the audit for ~200 exams.
    _raised = None
    try:
        _h, _w = audit_figure({}, png, descr=None)
    except Exception as _e:                                    # noqa: BLE001
        _raised = _e
    check("legacy_empty_spec_does_not_raise", _raised is None)
    check("legacy_empty_spec_still_returns_findings",
          _raised is None and isinstance(_h, list))
    check("legacy_empty_spec_never_blocks",
          _raised is None and triage(_h + _w, {})["BLOCKING"] == [])
    for _partial in ({"class": "data_series"}, {"series": []},
                     {"display_in": 4.0}, {"class": "bogus"},
                     {"placement_scale": None}, {"font_pt_native": {}}):
        try:
            audit_figure(_partial, png, descr=None)
            _pok = True
        except Exception:                                      # noqa: BLE001
            _pok = False
        check(f"partial_spec_tolerated_{sorted(_partial)[0]}", _pok)
    check("alt_text_tolerates_empty_spec", isinstance(alt_text({}), str))
    # ---- v5.98 (GAP-2026-11-21 C-E1 / OD-P2 / C-S5) --------------------------
    def _p1_draw(ax, series, palette):
        ax.plot([0, 1], [0, 1], color="#0072B2", lw=2)
        ax.add_patch(__import__("matplotlib").patches.Circle((0.5, 0.5), 0.1, facecolor="#0072B2"))
        ax.text(0.1, 0.9, "m₁"); ax.annotate("θ", (0.5, 0.2)); ax.text(0.8, 0.1, "30°"); ax.text(0.2, 0.2, "  ")
    _p1s = make_figure_spec(44, "schematic", FIG_PROBLEM_DISPLAY_IN, series=series_defaults(1))
    render_figure(_p1_draw, os.path.join(tmp, "p1_plain.png"), _p1s)
    check("p1_fn10_label_record_in_draw_order", _p1s.get("text_labels") == ["m₁", "θ", "30°"])
    _p1c = make_figure_spec(44, "schematic", FIG_PROBLEM_DISPLAY_IN, series=series_defaults(1))
    _p1c["chem"] = True
    render_figure(_p1_draw, os.path.join(tmp, "p1_chem.png"), _p1c)
    check("p1_no_label_record_for_chemistry", "text_labels" not in _p1c)
    _p1m = make_figure_spec(44, "schematic", FIG_PROBLEM_DISPLAY_IN, series=series_defaults(1))
    _p1m.update({"style_monochrome": True, "math_labels": True})
    _p1mp = os.path.join(tmp, "p1_math.png")
    render_figure(_p1_draw, _p1mp, _p1m)
    _cf = coloured_fraction(_p1mp)
    check("p1_odp2_math_labels_and_line_art", _p1m.get("text_labels") == ["$m_{1}$", "$\\theta$", "30°"]
          and (_cf is None or _cf < 0.0005) and g_figaccent(_p1m, _p1mp) == []
          and (coloured_fraction(os.path.join(tmp, "p1_plain.png")) or 1) > 0.0005)
    check("p1_c_s5_alt_plain", alt_text({"question": 44, "class": "schematic", "alt_plain": True,
                                         "description": "A bead on a hoop turning about its vertical diameter."})
          == "Question 44 problem figure. A bead on a hoop turning about its vertical diameter."
          and "class schematic" in alt_text({"question": 44, "class": "schematic"})
          and "series 1" not in alt_text({"question": 1, "class": "data_series", "alt_plain": True,
                                         "series": [{"label": "series 1"}]}).lower())

    # ---- audit-id mapping must be total and A-* prefixed --------------------
    check("every_gate_has_an_audit_id",
          set(AUDIT_GATE_ID) == set(SEVERITY))
    check("audit_ids_are_all_A_prefixed",
          all(v.startswith("A-") for v in AUDIT_GATE_ID.values()))
    check("audit_ids_are_unique",
          len(set(AUDIT_GATE_ID.values())) == len(AUDIT_GATE_ID))
    check("audit_ids_match_M_GATE_catalogue_regex",
          all(__import__("re").fullmatch(r"A-[A-Z]+(?:-[A-Z]+)*", v)
              for v in AUDIT_GATE_ID.values()))
    check("audit_gate_id_maps_a_finding",
          audit_gate_id("G-FIGCOLOUR: 0.000% coloured") == "A-FIGCOLOUR")
    # v5.55: 13 -> 17 (+G-FIGFIT, +G-FIGCOLLIDE, +G-FIGOPTWINDOW, +W-FIGFITPX).
    # v5.57: 17 -> 19 (+G-FIGINK, +W-FIGINK). v5.80: 19 -> 24 (+G-FIGTEXTINK,
    # +G-FIGSERIESCAP, +G-FIGFILLADJ, +G-FIGCOLOURCONTENT, +G-FIGOPTELEM).
    # v5.89: 24 -> 30 (+G-FIGMARK, +G-FIGOVERPRINT, +W-FIGOVERPRINT,
    # +G-FIGBONDORDER, +W-FIGBONDORDER, +G-FIGLABELPX).
    # The count is asserted, not hardcoded in prose, so a gate added without a
    # severity cannot ship silently at the default.
    # v5.97: 30 -> 31 (+G-ORGPROOF, GAP-2026-11-10 G-12).
    check("gate_count_is_thirty_one", len(SEVERITY) == 31)
    check("v597_orgproof", g_orgproof({"organic": True, "proof": {"identity_ok": True, "vision_ok": True,
                                                                   "gates_ok": True}}) == []
          and g_orgproof({"organic": True, "proof": {"identity_ok": True}}) != []
          and g_orgproof({"organic": False}) == [] and g_orgproof(None) == [])
    check("v597_native_geometry_gate", g_figcollide({"render_mode": "native_raster",
                                                     "geometry": {"ok": False, "findings": [["G-BONDCROSS", "x"]]}}) != []
          and g_figcollide({"render_mode": "native_raster", "geometry": {"ok": True}}) == []
          and g_figcollide({"render_mode": "native_raster"}) == [])
    # Every id a gate can EMIT must be registered. The alt-text gate once
    # emitted "W-FIGALT" while SEVERITY keyed "G-FIGALT", so a real alt-text
    # failure mapped to no catalogue gate and was reported under an id the audit
    # spec does not document. An unregistered id degrades silently to AMBER,
    # which is the safe direction and therefore the easy one to miss.
    _emitted_ids = set()
    _probe_specs = [spec, mono_spec, gspec, {}, colour_only]
    for _ps in _probe_specs:
        for _fn, _args in ((g_figdpi, (_ps, png)), (g_figdegen, (_ps, png)),
                           (g_figscale, (_ps,)), (g_figlabel, (_ps,)),
                           (g_figcolour, (_ps, png)), (g_figmono, (_ps, png)),
                           (g_figseries, (_ps,)), (g_figcvd, (_ps,)),
                           (g_figglyph, (_ps, png)),
                           (g_figlabel_pixels, (_ps, png)),
                           (g_figalt, (None,))):
            try:
                for _m in _fn(*_args):
                    _emitted_ids.add(_m.split(":")[0].strip())
            except Exception:                                  # noqa: BLE001
                pass
    _unregistered = sorted(_emitted_ids - set(SEVERITY))
    check("every_emitted_id_is_registered_in_SEVERITY", _unregistered == [])
    check("every_emitted_id_maps_to_an_audit_gate",
          all(audit_gate_id(i + ": x").startswith("A-") for i in _emitted_ids))

    # ---- G-FIGCVD must not flag the palette the spec mandates --------------
    _cvdfired = 0
    for _k in (2, 3, 4, 5, 8):
        _s = make_figure_spec(1, "data_series", 4.0, series=series_defaults(_k),
                              axes={"x": {"title": "t"}, "y": {"title": "y"}},
                              key_mode="legend")
        _p = os.path.join(tmp, f"cvd{_k}.png")
        render_figure(draw2, _p, _s)
        _cvdfired += len(g_figcvd(_s, _p))
    check("okabe_ito_does_not_trip_its_own_cvd_gate", _cvdfired == 0)

    # ---- degeneracy: bounded at the producer -------------------------------
    try:
        make_figure_spec(1, "data_series", 1.3, series=series_defaults(2))
        check("data_class_below_min_width_is_refused", False)
    except FiguralError:
        check("data_class_below_min_width_is_refused", True)
    check("degeneracy_gate_passes_a_good_figure", g_figdegen(spec, png) == [])

    # ---- layout regression: the fix must not inflate the page --------------
    # D := min(N, C) would place a 1.3 in option canvas at 2.6 in, making a
    # four-option stack 10.4 in against a ~9.0 in page text height.
    check("option_display_width_is_preserved",
          FIG_OPT_DISPLAY_IN == 1.3 and gspec["placed_in"] == 1.3)
    check("four_option_stack_fits_a_page",
          4 * FIG_OPT_DISPLAY_IN < 9.0)

    # ---- v5.55 GAP-2026-08-19-FIGFIT regression fixtures -------------------
    # CLAUDE.md: "that self-test MUST contain a fixture that fails on the defect
    # it was written for. A regression test that passes on the broken code tests
    # nothing." D6-D11 reproduce the SHIPPED defects measured on
    # IIT_JAM_CHEMISTRY Mock01 and assert the new gates catch them.

    # D6 — ink outside the frame (Q3 opt A: 4.06% of the ink beyond the border).
    _outside = dict(gspec)
    _outside["fit"] = {"clearance_in": -0.031, "clearance_floor_in": 0.05,
                       "content_fill_frac": 0.62, "collisions_after": 0,
                       "worst_overlap_frac": 0.0}
    check("D6_figfit_catches_ink_outside_frame",
          any("OUTSIDE the frame" in f for f in g_figfit(_outside)))

    # D7 — content touching the frame (10 of 24 delivered canvases, < 0.04 in).
    _touch = dict(gspec)
    _touch["fit"] = {"clearance_in": 0.008, "clearance_floor_in": 0.05,
                     "content_fill_frac": 0.62, "collisions_after": 0,
                     "worst_overlap_frac": 0.0}
    check("D7_figfit_catches_content_touching_frame",
          any("below the" in f for f in g_figfit(_touch)))

    # D8 — wasted page allocation (delivered median ink bbox 29.6% of canvas).
    _waste = dict(gspec)
    _waste["fit"] = {"clearance_in": 0.09, "clearance_floor_in": 0.05,
                     "content_fill_frac": 0.296, "collisions_after": 0,
                     "worst_overlap_frac": 0.0}
    check("D8_figfit_catches_wasted_canvas",
          any("white space" in f for f in g_figfit(_waste)))

    # D9 — CH3 printed on top of CH3 (Q11 opts C and D).
    _coll = dict(gspec)
    _coll["fit"] = {"clearance_in": 0.09, "clearance_floor_in": 0.05,
                    "content_fill_frac": 0.62, "collisions_after": 2,
                    "worst_overlap_frac": 0.97, "collide_tol": FIG_COLLIDE_TOL,
                    "label_shift_max_in": 0.10, "label_shift_cap_in": 0.10}
    check("D9_figcollide_catches_overprinted_labels", g_figcollide(_coll) != [])
    check("D9_figcollide_is_void_item_never_blocking",
          SEVERITY["G-FIGCOLLIDE"] == "VOID_ITEM"
          and triage(g_figcollide(_coll), _coll)["BLOCKING"] == [])

    # D10 — options fitted independently: divergent scales are an answer cue.
    _a = dict(gspec); _a["fit"] = {"data_window": [0, 0, 1, 1]}
    _b = dict(gspec); _b["fit"] = {"data_window": [0, 0, 2, 2]}
    check("D10_figoptwindow_catches_divergent_scale",
          g_figoptwindow([_a, _b]) != [])
    _c = dict(gspec); _c["fit"] = {"data_window": [0, 0, 1, 1]}
    check("D10_figoptwindow_passes_a_shared_window",
          g_figoptwindow([_a, _c]) == [])

    # D11 — EC-V18: pre-v5.55 output has no fit record and MUST stay silent, or
    # ~200 existing exams fail their next audit on a gate that did not exist
    # when they were rendered.
    check("D11_legacy_spec_is_silent_under_figfit", g_figfit({}) == [])
    check("D11_legacy_spec_is_silent_under_figcollide", g_figcollide({}) == [])
    _nofit = dict(gspec); _nofit["fit"] = None
    check("D11_new_output_without_fit_record_is_loud",
          (not is_legacy(_nofit)) and g_figfit(_nofit) != [])
    check("D11_figfit_blocking_downgrades_for_legacy",
          triage(["G-FIGFIT: ink lies OUTSIDE the frame by 0.031 in."],
                 {})["BLOCKING"] == [])

    # D12 — the fitter actually repairs a real overflow. Not a mocked record:
    # this renders a draw_fn that puts a label far outside the authored window
    # (the shipped shape) and asserts the saved artefact clears the frame.
    if _have("matplotlib"):
        _fp = os.path.join(tempfile.mkdtemp(), "q1_opt1.png")

        def _runaway(ax, series, palette):
            ax.plot([0, 1], [0, 1], color="#000000", lw=FIG_MIN_STROKE_PT)
            ax.text(3.4, 3.4, "OH", fontsize=10, color=palette[0])
            ax.text(-2.6, -2.2, "CH$_3$", fontsize=10, color=palette[0])

        _rs = make_figure_spec(1, "option_canvas", FIG_OPT_DISPLAY_IN,
                               role="option")
        render_figure(_runaway, _fp, _rs)
        check("D12_fitter_brings_runaway_labels_inside_the_frame",
              g_figfit(_rs) == [] or "OUTSIDE" not in " ".join(g_figfit(_rs)))
        check("D12_fit_record_is_written", (_rs.get("fit") or {}).get("engine")
              == "fit_and_deconflict/v5.57")
        check("D12_renderer_frame_is_not_overprinted",
              g_figfit_pixels(_rs, _fp) == [])
        check("D12_placement_scale_is_still_one", _rs["placement_scale"] == 1.0)

    # D13 — v5.57 GAP-2026-08-20-FIGURAL-INK-CENSUS. Reproduces the shipped
    # Q44 shape: a ring plus a substituent bond drawn with the empty-text
    # annotate idiom. Through v5.56 the census never saw the bond, the window
    # was symmetric about the ring, the bond was clipped at the frame, the fit
    # record said OK and no gate fired. The fixtures assert (a) the census now
    # sees the arrow, (b) the saved artefact carries the whole bond, (c) G-FIGINK
    # is silent on a conformant render, (d) G-FIGINK FIRES when ink is forced
    # outside the measured box, (e) legacy specs stay silent.
    if _have("matplotlib") and _have("numpy") and _have("PIL.Image"):
        import numpy as _np
        from PIL import Image as _Im

        def _ring(ax):
            pts = [(math.cos(math.radians(60 * i)), math.sin(math.radians(60 * i)))
                   for i in range(7)]
            ax.plot([p[0] for p in pts], [p[1] for p in pts],
                    color="#000000", lw=FIG_MIN_STROKE_PT)
            ax.set_axis_off()          # as every Step-7 schematic draw_fn does
            # (no set_aspect: the fitter owns the window/aspect — apply_data_window)

        def _q44_shape(ax, series, palette):
            _ring(ax)
            ax.annotate("", xy=(1.0, 0.0), xytext=(1.55, 0.0),
                        arrowprops=dict(arrowstyle="-", color=palette[0],
                                        lw=FIG_MIN_STROKE_PT))

        _d13 = os.path.join(tempfile.mkdtemp(), "q44_problem.png")
        _s13 = make_figure_spec(44, "schematic", 4.0, series=[], axes={})
        _s13["role"] = "problem"
        render_figure(_q44_shape, _d13, _s13)
        _w13 = _s13["fit"]["data_window"]
        check("D13_census_sees_annotation_arrow",
              _w13[2] > 1.5 and (_w13[2] - 1.0) > (-_w13[0] - 1.0) + 0.2)
        _a13 = _np.array(_Im.open(_d13).convert("L"))
        _ink13, _c13, _ = _ink_mask_and_frame(_a13, _np)
        _cols13 = _np.where(_c13.any(0))[0]
        check("D13_bond_not_clipped_at_frame",
              _cols13.max() < _a13.shape[1] - 1 - FIG_INK_TOL_PX)
        check("D13_figink_silent_on_conformant_render", g_figink(_s13, _d13) == [])
        check("D13_fit_record_carries_content_bbox_px",
              isinstance(_s13["fit"].get("content_bbox_px"), list)
              and len(_s13["fit"]["content_bbox_px"]) == 4)
        # (d) force the defect: a window that windows the bond out.
        _d13b = os.path.join(tempfile.mkdtemp(), "q44_clipped.png")
        _s13b = make_figure_spec(44, "schematic", 4.0, series=[], axes={})
        _s13b["role"] = "problem"
        render_figure(_q44_shape, _d13b, _s13b, window=(-1.3, -1.0, 1.3, 1.0))
        # the census box is now the full (clipped) content; shrink it to what a
        # blind census would have recorded (the ring only) and the gate must fire.
        _bb = list(_s13b["fit"]["content_bbox_px"])
        _ax0, _ay0, _ax1, _ay1 = _s13b["fit"]["axes_bbox_px"]
        _s13b["fit"]["content_bbox_px"] = [_bb[0], _bb[1],
                                           _bb[0] + 0.78 * (_bb[2] - _bb[0]), _bb[3]]
        _f13 = g_figink(_s13b, _d13b)
        check("D13_figink_fires_on_ink_outside_measured_box",
              len(_f13) == 1 and "OUTSIDE" in _f13[0] and "right" in _f13[0])
        check("D13_figink_is_blocking_on_new_output",
              triage(_f13, _s13b)["BLOCKING"] == _f13)
        check("D13_figink_legacy_unframed_is_silent", g_figink({}, _d13b) == []
              and g_figink({"fit": {"clearance_in": 0.06}}, _d13b) == [])
        # legacy FRAMED canvas with a clipped stroke: AMBER edge form fires;
        # a clean legacy framed canvas stays silent.
        _d13e = os.path.join(tempfile.mkdtemp(), "q1_opt_legacy.png")
        _s13e = make_figure_spec(1, "option_canvas", FIG_OPT_DISPLAY_IN, role="option")
        render_figure(_q44_shape, _d13e, _s13e, window=(-1.3, -1.0, 1.3, 1.0))
        _leg_e = {"png_dpi": FIGURAL_DPI, "fit": {"clearance_in": 0.06}}
        _f13e = g_figink(_leg_e, _d13e)
        check("D13_legacy_framed_clip_is_amber",
              len(_f13e) == 1 and _f13e[0].startswith("W-FIGINK")
              and "right" in _f13e[0] and triage(_f13e, {})["BLOCKING"] == [])
        check("D13_figink_maps_to_audit_id",
              audit_gate_id("G-FIGINK: x") == "A-FIGINK"
              and audit_gate_id("W-FIGINK: x") == "A-FIGINKPX")
        # axis-ON render (ticks, spines are legitimate chrome): the same
        # forced clip is reported AMBER, never BLOCKING, and chrome alone
        # never fires.
        def _q44_axis_on(ax, series, palette):
            _q44_shape(ax, series, palette)
            ax.set_axis_on()
        _d13d = os.path.join(tempfile.mkdtemp(), "q44_axis_on.png")
        _s13d = make_figure_spec(44, "schematic", 4.0, series=[], axes={})
        _s13d["role"] = "problem"
        render_figure(_q44_axis_on, _d13d, _s13d)
        check("D13_axis_on_chrome_never_fires", g_figink(_s13d, _d13d) == [])
        _bbd = list(_s13d["fit"]["content_bbox_px"])
        _s13d["fit"]["content_bbox_px"] = [_bbd[0], _bbd[1],
                                           _bbd[0] + 0.78 * (_bbd[2] - _bbd[0]), _bbd[3]]
        _f13d = g_figink(_s13d, _d13d)
        check("D13_axis_on_clip_is_amber_not_blocking",
              len(_f13d) == 1 and _f13d[0].startswith("W-FIGINK")
              and triage(_f13d, _s13d)["BLOCKING"] == []
              and triage(_f13d, _s13d)["AMBER"] == _f13d)
        _hd, _wd = audit_figure(_s13d, _d13d, "x")
        check("D13_audit_figure_routes_w_figink_to_warn",
              not any("FIGINK" in x for x in _hd) and any("W-FIGINK" in x for x in _wd))
        # (f) a framed option render with a real label stays clean end to end.
        def _opt_shape(ax, series, palette):
            _ring(ax)
            ax.plot([1.0, 1.5], [0.0, 0.0], color=palette[0], lw=FIG_MIN_STROKE_PT)
            ax.text(1.6, 0.0, "COOH", color=palette[0], fontsize=10, va="center")
        _d13c = os.path.join(tempfile.mkdtemp(), "q1_opt1.png")
        _s13c = make_figure_spec(1, "option_canvas", FIG_OPT_DISPLAY_IN, role="option")
        render_figure(_opt_shape, _d13c, _s13c)
        _h13c, _ = audit_figure(_s13c, _d13c, "ring with carboxyl")
        check("D13_legacy_framed_clean_is_silent", g_figink(_leg_e, _d13c) == [])
        check("D13_framed_option_with_label_is_silent_under_figink",
              [x for x in _h13c if "FIGINK" in x] == []
              and (_s13c["fit"].get("content_bbox_px") or [0, 0, 0, 0])[2] > 300)

        # ── R2 (v5.61, GAP-2026-08-22-FIGASPECT-SELF-FULFILLING) ────────────
        # The defect, pinned: v5.60 derived the option-set canvas aspect from
        # the union of pass-1 data_windows, which apply_data_window() had
        # already inflated to the canvas pass 1 rendered on — so the derivation
        # returned its own assumption. Measured on this exact fixture: a square
        # hexagon set derived 0.69, filled 41% (< the 45% floor), and G-FIGFIT
        # BLOCKED a correct drawing. The aspect now comes from zoom-invariant
        # STROKE geometry; a unanimous author declaration is honoured exactly.
        import math as _math
        def _hexopt(tag):
            def _d(ax, series, palette):
                _pts = [( _math.cos(a), _math.sin(a))
                        for a in [_math.pi / 6 + i * _math.pi / 3 for i in range(6)]]
                for i in range(6):
                    _x0, _y0 = _pts[i]; _x1, _y1 = _pts[(i + 1) % 6]
                    ax.plot([_x0, _x1], [_y0, _y1], color="black", lw=2.0)
                ax.text(0, 1.25, "CH3", ha="center", va="bottom", fontsize=9)
                ax.text(1.15, 0, tag, ha="left", va="center", fontsize=9)
            return _d
        _r2d = tempfile.mkdtemp()
        _r2s = [make_figure_spec(7, "option_canvas", FIG_OPT_DISPLAY_IN,
                                 role="option") for _ in range(2)]
        render_option_set([_hexopt("Cl"), _hexopt("Br")],
                          [os.path.join(_r2d, f"r2_{i}.png") for i in range(2)],
                          _r2s)
        # v5.90 (GAP-2026-11-03 G01 R1.2) — two draws that are ONE entity are refused
        # BEFORE rendering, with the ladder message; draws without .canonical are
        # untouched (no identity_fn -> reviewer), and an E/Z pair is distinct.
        _dupA, _dupB = _hexopt("Cl"), _hexopt("Br")
        _dupA.canonical, _dupB.canonical = "C/C=C/C=C\\C", "C\\C=C/C=C/C"
        try:
            render_option_set([_dupA, _dupB],
                              [os.path.join(_r2d, f"dup_{i}.png") for i in range(2)],
                              [make_figure_spec(7, "option_canvas", FIG_OPT_DISPLAY_IN, role="option") for _ in range(2)])
            check("optdistinct_render_refuses_one_entity", _try_import("rdkit.Chem") is None)
        except FiguralError as _e90:
            check("optdistinct_render_refuses_one_entity",
                  "LADDER-REPAIR R2o G-OPTDISTINCT" in str(_e90) and "options 1 and 2" in str(_e90))
        _ezA, _ezB = _hexopt("Cl"), _hexopt("Br")
        _ezA.canonical, _ezB.canonical = "C/C=C/C", "C/C=C\\C"
        _ezX = _hexopt("I"); _ezX.identity_exempt = True
        check("option_identities_identity_exempt_is_none", option_identities([_ezX])[0] is None)
        _ids90 = option_identities([_ezA, _ezB, _hexopt("I")])
        check("optdistinct_EZ_distinct_and_no_canonical_is_none",
              _ids90[2] is None and (_try_import("rdkit.Chem") is None or (_ids90[0] and _ids90[0] != _ids90[1])))
        _asp = _r2s[0]["canvas_aspect"]
        check("R2_square_strokes_get_square_canvas",
              1.05 <= _asp <= 1.25 and _r2s[1]["canvas_aspect"] == _asp)
        check("R2_square_set_fill_clears_floor",
              _r2s[0]["fit"]["set_fill_frac"] >= MIN_CONTENT_FILL_FRAC
              and not [x for x in g_figfit(_r2s[0]) if "fills" in x])
        check("R2_fit_records_both_windows",
              _r2s[0]["fit"].get("stroke_window") is not None
              and _r2s[0]["fit"].get("content_window") is not None)
        _sw, _cw2, _dw = (_r2s[0]["fit"]["stroke_window"],
                          _r2s[0]["fit"]["content_window"],
                          _r2s[0]["fit"]["data_window"])
        check("R2_windows_nest_stroke_content_data",
              _dw[0] <= _cw2[0] <= _sw[0] + 1e-6 and _dw[1] <= _cw2[1] <= _sw[1] + 1e-6
              and _sw[2] - 1e-6 <= _cw2[2] <= _dw[2] and _sw[3] - 1e-6 <= _cw2[3] <= _dw[3])
        # unanimous declaration: honoured EXACTLY, never clobbered (v5.60 bug 2)
        _r2b = [make_figure_spec(7, "option_canvas", FIG_OPT_DISPLAY_IN,
                                 role="option", canvas_aspect=0.8) for _ in range(2)]
        render_option_set([_hexopt("F"), _hexopt("I")],
                          [os.path.join(_r2d, f"r2b_{i}.png") for i in range(2)],
                          _r2b)
        check("R2_unanimous_declared_aspect_honoured",
              all(x["canvas_aspect"] == 0.8 for x in _r2b))
        # wide strokes clamp at the band floor; a non-unanimous declaration is
        # NOT a set decision and falls through to content derivation
        def _chain(tag):
            def _d(ax, series, palette):
                ax.plot([0, 8], [0, 0.6], color="black", lw=2.0)
                ax.text(4, 0.75, tag, ha="center", fontsize=9)
            return _d
        _r2c = [make_figure_spec(8, "option_canvas", FIG_OPT_DISPLAY_IN,
                                 role="option",
                                 canvas_aspect=(0.9 if i == 0 else None))
                for i in range(2)]
        render_option_set([_chain("A"), _chain("B")],
                          [os.path.join(_r2d, f"r2c_{i}.png") for i in range(2)],
                          _r2c)
        check("R2_wide_clamps_and_mixed_declaration_ignored",
              _r2c[0]["canvas_aspect"] == FIG_CANVAS_ASPECT_MIN
              and _r2c[1]["canvas_aspect"] == FIG_CANVAS_ASPECT_MIN)
        # an all-text set has no strokes: content fallback, no crash, in-band
        def _txt(tag):
            def _d(ax, series, palette):
                ax.text(0.5, 0.5, tag, ha="center", va="center", fontsize=11)
            return _d
        _r2e = [make_figure_spec(9, "option_canvas", FIG_OPT_DISPLAY_IN,
                                 role="option") for _ in range(2)]
        render_option_set([_txt("syn"), _txt("anti")],
                          [os.path.join(_r2d, f"r2e_{i}.png") for i in range(2)],
                          _r2e)
        check("R2_textonly_set_falls_back_in_band",
              FIG_CANVAS_ASPECT_MIN <= _r2e[0]["canvas_aspect"]
              <= FIG_CANVAS_ASPECT_MAX
              and _r2e[0]["fit"].get("stroke_window") is None)

    # ── v5.81 FITTER ASPECT (GAP-2026-08-30-FITTER-ASPECT) ──────────────────
    # FA1. THE DEFECT: a bar chart with x in 0..3 and y in 0..60 on an 'auto'
    #      axes collapsed to a sliver (content_fill 4%, coloured 0.06%) because
    #      the window's data-unit aspect was forced to the box aspect.
    def _bars(ax, series, pal):
        xs = [0, 1, 2, 3]
        ax.bar([x - 0.18 for x in xs], [45, 30, 60, 25], 0.36, color=pal[0])
        ax.bar([x + 0.18 for x in xs], [38, 35, 52, 30], 0.36, color=pal[1])
        ax.set_xticks(xs, list("ABCD")); ax.set_xlabel("Site"); ax.set_ylabel("Count")
    _fa1 = make_figure_spec(40, "data_series", FIG_PROBLEM_DISPLAY_IN,
                            series=series_defaults(2))
    _pfa1 = os.path.join(tmp, "fa1.png")
    render_figure(_bars, _pfa1, _fa1)
    check("FA1_auto_axes_chart_not_squeezed",
          _fa1["fit"]["content_fill_frac"] >= MIN_CONTENT_FILL_FRAC
          and coloured_fraction(_pfa1) >= 0.005
          and g_figfit(_fa1) == [])
    # FA2. UNCHANGED for aspect-locked axes: the window is still grown to the
    #      box aspect (the v5.55 contract schematics and imshow structures rely on).
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as _plt
    _f2, _a2 = _plt.subplots(figsize=(4, 3)); _a2.set_aspect("equal")
    _w2 = apply_data_window(_a2, (0.0, 0.0, 10.0, 1.0), 0.75)
    check("FA2_locked_axes_window_forced_to_box_aspect",
          abs(((_w2[3] - _w2[1]) / (_w2[2] - _w2[0])) - 0.75) < 1e-9)
    _f3, _a3 = _plt.subplots(figsize=(4, 3))
    _w3 = apply_data_window(_a3, (0.0, 0.0, 10.0, 1.0), 0.75)
    check("FA2_auto_axes_window_applied_as_given",
          _w3 == (0.0, 0.0, 10.0, 1.0) and _a3.get_xlim() == (0.0, 10.0)
          and _a3.get_ylim() == (0.0, 1.0))
    _plt.close(_f2); _plt.close(_f3)
    # FA3. G-FIGFIT tolerates half a rendered pixel, no more.
    _ok = {**_fa1, "fit": {**_fa1["fit"], "clearance_in": FIG_MIN_CLEARANCE_IN - 0.0010,
                            "clearance_floor_in": FIG_MIN_CLEARANCE_IN}}
    _bad = {**_fa1, "fit": {**_fa1["fit"], "clearance_in": FIG_MIN_CLEARANCE_IN - 0.0040,
                             "clearance_floor_in": FIG_MIN_CLEARANCE_IN}}
    check("FA3_figfit_half_pixel_tolerance",
          g_figfit(_ok) == [] and any("below the" in m for m in g_figfit(_bad)))
    # FA4. A line chart with unequal ranges (years vs population) fills the box.
    def _lines(ax, series, pal):
        for i, s_ in enumerate(series):
            ax.plot([1, 2, 3, 4, 5, 6], [20 + 12 * i + 10 * j for j in range(6)],
                    color=s_["colour"], linestyle=s_["linestyle"], marker=s_["marker"])
        ax.set_xlabel("Year"); ax.set_ylabel("Population")
    _fa4 = make_figure_spec(41, "data_series", FIG_PROBLEM_DISPLAY_IN,
                            series=series_defaults(2))
    _pfa4 = os.path.join(tmp, "fa4.png"); render_figure(_lines, _pfa4, _fa4)
    check("FA4_unequal_range_line_chart_fills_box",
          _fa4["fit"]["content_fill_frac"] >= MIN_CONTENT_FILL_FRAC and g_figfit(_fa4) == [])

    # FA6. An inverted 'auto' axis (depth profile) stays inverted through the fit;
    #      a degenerate window never reaches matplotlib as identical limits.
    _f6, _a6 = _plt.subplots(figsize=(4, 3)); _a6.invert_yaxis()
    apply_data_window(_a6, (0.0, 0.0, 10.0, 25.0), 0.75)
    check("FA6_inverted_auto_axis_preserved",
          _a6.yaxis_inverted() and _a6.get_ylim() == (25.0, 0.0))
    _w6 = apply_data_window(_a6, (5.0, 5.0, 5.0, 5.0), 0.75)
    check("FA6_degenerate_window_padded", _w6[2] > _w6[0] and _w6[3] > _w6[1])
    _plt.close(_f6)
    # FA5. PER-AXIS SCALING on an 'auto' axes: ink that overflows the box
    #      HORIZONTALLY only must widen x, and must NOT stretch y with it.
    _f5, _a5 = _plt.subplots(figsize=(FIG_PROBLEM_DISPLAY_IN, FIG_PROBLEM_DISPLAY_IN * 0.72),
                             dpi=FIGURAL_DPI)
    _a5.plot([0, 1, 2, 3], [0, 1, 2, 3], color="#0072B2")
    _a5.text(3.0, 1.5, "a long label sticking out of the right edge", fontsize=10)
    _a5.set_xlim(0, 3); _a5.set_ylim(0, 3)
    _fa5 = make_figure_spec(42, "data_single", FIG_PROBLEM_DISPLAY_IN, series=series_defaults(1))
    fit_and_deconflict(_f5, _a5, _fa5)
    _xw = _a5.get_xlim()[1] - _a5.get_xlim()[0]; _yw = _a5.get_ylim()[1] - _a5.get_ylim()[0]
    check("FA5_auto_axes_scale_each_axis_independently",
          _xw > 3.6 and _yw < 3.6)
    _plt.close(_f5)

    # ── v5.80 COLOUR ROLES (GAP-2026-08-29-FIGURE-COLOUR-ROLES) ──────────────
    # C0. ADDITIVE BY CONSTRUCTION: nothing pre-v5.80 moved.
    check("C0_okabe_ito_unchanged",
          OKABE_ITO == ["#0072B2", "#D55E00", "#009E73", "#CC79A7",
                        "#E69F00", "#56B4E9", "#F0E442", "#000000"])
    check("C0_series_defaults_unchanged",
          [x["colour"] for x in series_defaults(4)] == OKABE_ITO[:4]
          and [x["linestyle"] for x in series_defaults(2)] == LINESTYLES[:2])
    check("C0_new_sidecar_carries_profile",
          make_figure_spec(1, "schematic", FIG_PROBLEM_DISPLAY_IN)["colour_profile"]
          == COLOUR_PROFILE)
    _legacy = {"class": "data_series", "series": series_defaults(6)}
    check("C0_all_role_gates_silent_on_legacy",
          g_figtextink({"text_colours": ["#F0E442"]}) == []
          and g_figseriescap(_legacy) == []
          and g_figfilladj({"fills": [{"colour": "#56B4E9", "hatch": ""},
                                      {"colour": "#E69F00", "hatch": ""}]}) == []
          and g_figcolourcontent({"colour_content": True}, p_acc) == []
          and g_figoptelem([{"element_colours": "uniform"},
                            {"element_colours": "black"}]) == [])
    check("C0_new_gates_never_block",
          all(SEVERITY[g] != "BLOCKING" and g in NEVER_BLOCKING_ON_COLOUR
              for g in ("G-FIGTEXTINK", "G-FIGSERIESCAP", "G-FIGFILLADJ",
                        "G-FIGCOLOURCONTENT", "G-FIGOPTELEM")))
    # C1. TEXT tier (Q7b.9): every text value clears 4.5:1; the base line hues
    #     other than blue do NOT — that is the defect the tier exists for.
    check("C1_text_tier_clears_wcag_aa",
          all(wcag_contrast(v) >= WCAG_TEXT_MIN for v in ROLE_TEXT.values()))
    check("C1_line_hues_alone_fail_text_floor",
          all(wcag_contrast(h) < WCAG_TEXT_MIN for h in OKABE_ITO[1:4]))
    check("C1_line_hues_clear_graphic_floor",
          all(wcag_contrast(h) >= WCAG_GRAPHIC_MIN for h in ROLE_LINE))
    check("C1_fill_hues_are_fill_only",
          all(wcag_contrast(h) < WCAG_GRAPHIC_MIN for h in ROLE_FILL))
    _c1 = make_figure_spec(1, "schematic", FIG_PROBLEM_DISPLAY_IN)
    _c1["text_colours"] = ["#D55E00"]
    check("C1_bad_text_ink_is_caught",
          any("G-FIGTEXTINK" in m for m in g_figtextink(_c1)))
    _c1["text_colours"] = [text_ink("#D55E00", _c1)]
    check("C1_text_ink_helper_passes", g_figtextink(_c1) == [])
    check("C1_wiring_through_audit_figure",
          any("G-FIGTEXTINK" in m for m in
              audit_figure({**schem_acc, "text_colours": ["#D55E00"]}, p_acc)[0]))
    # C1b. The helper DECLARES while draw_fn runs (the _CURRENT_SPEC channel).
    _c1b = make_figure_spec(1, "schematic", FIG_PROBLEM_DISPLAY_IN,
                            series=series_defaults(1))
    _p1b = os.path.join(tmp, "c1b.png")
    render_figure(lambda ax, s_, pal: (ax.plot([0, 1], [0, 1], color=pal[0]),
                                       ax.text(0.5, 0.5, "k", color=text_ink(pal[0]))),
                  _p1b, _c1b)
    check("C1b_text_ink_declares_during_render",
          _c1b["text_colours"] == ["#0072B2"] and _CURRENT_SPEC is None)
    # C2. Series cap (Q7b.12): 5 chromatic fires, 4 passes, black never counts.
    _c2 = make_figure_spec(2, "data_series", FIG_PROBLEM_DISPLAY_IN,
                           series=series_defaults(5))
    check("C2_fifth_chromatic_series_is_caught",
          any("G-FIGSERIESCAP" in m for m in g_figseriescap(_c2)))
    _c2["series"] = series_defaults(4)
    check("C2_four_chromatic_pass", g_figseriescap(_c2) == [])
    _c2["series"] = series_defaults(4) + [{"colour": "#000000"}]
    check("C2_black_series_not_counted", g_figseriescap(_c2) == [])
    # C3. Fill adjacency (Q7b.11): sky/orange are 4 luma apart — same hatch is
    #     caught, distinct hatch passes; sky/yellow (55 apart) pass unhatched.
    _c3 = make_figure_spec(3, "schematic", FIG_PROBLEM_DISPLAY_IN)
    _c3["fills"] = [{"colour": "#56B4E9", "hatch": ""}, {"colour": "#E69F00", "hatch": ""}]
    check("C3_equiluminant_fills_same_hatch_caught",
          any("G-FIGFILLADJ" in m for m in g_figfilladj(_c3)))
    _c3["fills"] = [{"colour": "#56B4E9", "hatch": ""}, {"colour": "#E69F00", "hatch": "//"}]
    check("C3_distinct_hatch_passes", g_figfilladj(_c3) == [])
    _c3["fills"] = [{"colour": "#56B4E9", "hatch": ""}, {"colour": "#F0E442", "hatch": ""}]
    check("C3_luma_separated_fills_pass", g_figfilladj(_c3) == [])
    _c3b = make_figure_spec(3, "schematic", FIG_PROBLEM_DISPLAY_IN)
    _fs = fill_style(1, _c3b)
    check("C3_fill_style_declares_and_edges",
          _c3b["fills"] == [{"colour": "#E69F00", "hatch": "//"}]
          and _fs["edgecolor"] == "#000000" and _fs["hatch"] == "//")
    try:
        fill_style(len(FILLS)); check("C3_fill_index_overflow_raises", False)
    except FiguralError:
        check("C3_fill_index_overflow_raises", True)
    # C4. Colour-as-content (Q7b.13).
    check("C4_detector_positive",
          colour_is_content("Which complex is green?")
          and colour_is_content("stem", ["a red precipitate", "x"])
          and colour_is_content("The colour of the flame"))
    check("C4_detector_negative",
          not colour_is_content("Apply Green's theorem to the region")
          and not colour_is_content("Greenhouse gases and redox potential")
          and not colour_is_content("Find the equilibrium constant")
          and not colour_is_content("silver nitrate gives a precipitate")
          and not colour_is_content("an indicator species; the golden ratio"))
    check("C1_text_ink_black_alias", text_ink("k") == "#000000"
          and g_figtextink({"colour_profile": 2, "text_colours": [text_ink("black")]}) == [])
    check("C2_series_without_colour_not_chromatic",
          g_figseriescap({"colour_profile": 2, "series": [{}, {}, {}, {}, {}]}) == [])
    check("C2_malformed_series_entries_never_raise",
          g_figseriescap({"colour_profile": 2, "series": [None, "s", 3, {"colour": None}]}) == [])
    check("C3_tints_are_exact_35pct_over_white",
          FILL_TINTS == tuple("#%02X%02X%02X" % tuple(round(0.35 * c + 0.65 * 255)
                              for c in _hex_rgb(h)) for h in (OKABE_ITO[2], OKABE_ITO[3])))
    _c4 = make_figure_spec(4, "schematic", FIG_PROBLEM_DISPLAY_IN,
                           series=series_defaults(1), colour_content=True)
    _p4 = os.path.join(tmp, "c4.png")
    render_figure(lambda ax, s_, pal: draw_schem(ax, s_, pal, pal[0]), _p4, _c4)
    check("C4_colour_content_renders_monochrome",
          coloured_fraction(_p4) < ACCENT_MIN_FRAC
          and g_figcolourcontent(_c4, _p4) == []
          and g_figaccent(_c4, _p4) == [])
    # The S8-6 template draws from series[i]["colour"], NOT from palette —
    # the defect execution-testing found on 2026-08-29: palette-only
    # blackening left the figure coloured. Fixture reproduces exactly that.
    _c4s = make_figure_spec(4, "data_series", FIG_PROBLEM_DISPLAY_IN,
                            series=series_defaults(2), colour_content=True)
    _p4s = os.path.join(tmp, "c4s.png")
    render_figure(draw2, _p4s, _c4s)          # draw2 uses s["colour"]
    check("C4_series_colour_draw_fn_renders_monochrome",
          coloured_fraction(_p4s) < ACCENT_MIN_FRAC
          and [x["colour"] for x in _c4s["series"]] == OKABE_ITO[:2]   # declaration kept
          and g_figcolourcontent(_c4s, _p4s) == [] and g_figcvd(_c4s, _p4s) == [])
    check("C4_coloured_render_on_colour_content_is_caught",
          any("G-FIGCOLOURCONTENT" in m for m in g_figcolourcontent(_c4, p_acc)))
    check("C4_data_series_exempt_from_colour_gate_when_content",
          g_figcolour({**mono_spec, "colour_content": True}, mono_png) == [])
    # C5. Option-set element uniformity (Q7b.14): the set decides ONCE.
    def _fake_struct(elems, log):
        def _d(ax, series=None, palette=None):
            ax.plot([0, 1], [0, 1], color="#000000")
        _d.coloured_elements = frozenset(elems)
        _d.set_element_colours = lambda flag: log.append(flag)
        return _d
    _log = []
    _c5 = [make_figure_spec(5, "option_canvas", FIG_OPT_DISPLAY_IN, role="option")
           for _ in range(3)]
    _c5d = os.path.join(tmp, "c5"); os.makedirs(_c5d, exist_ok=True)
    render_option_set([_fake_struct({"O"}, _log), _fake_struct(set(), _log),
                       _fake_struct({"O"}, _log)],
                      [os.path.join(_c5d, f"o{i}.png") for i in range(3)], _c5)
    check("C5_divergent_set_renders_black",
          _log[:3] == [False, False, False]
          and all(s_["element_colours"] == "black" for s_ in _c5))
    _log2 = []
    _c5u = [make_figure_spec(5, "option_canvas", FIG_OPT_DISPLAY_IN, role="option")
            for _ in range(2)]
    render_option_set([_fake_struct({"O", "N"}, _log2), _fake_struct({"N", "O"}, _log2)],
                      [os.path.join(_c5d, f"u{i}.png") for i in range(2)], _c5u)
    check("C5_uniform_set_keeps_colour",
          _log2 == []                                  # never touched, never upgraded
          and all(s_["element_colours"] == "uniform" for s_ in _c5u))
    check("C5_gate_catches_disagreement",
          any("G-FIGOPTELEM" in m for m in
              g_figoptelem([{**_c5u[0], "element_colours": "uniform"},
                            {**_c5u[1], "element_colours": "black"}]))
          and g_figoptelem(_c5u) == [])
    # An authored all-black set is honoured, never upgraded to colour.
    _log3 = []
    def _fake_black(elems, log):
        d = _fake_struct(elems, log); d.element_colours = False; return d
    _c5b = [make_figure_spec(5, "option_canvas", FIG_OPT_DISPLAY_IN, role="option")
            for _ in range(2)]
    render_option_set([_fake_black({"O"}, _log3), _fake_black({"O"}, _log3)],
                      [os.path.join(_c5d, f"b{i}.png") for i in range(2)], _c5b)
    check("C5_authored_black_set_never_upgraded",
          _log3 == [] and all(s_["element_colours"] == "black" for s_ in _c5b))
    # colour_content on ONE option spreads to the set and blacks every structure.
    _log4 = []
    _c5c = [make_figure_spec(5, "option_canvas", FIG_OPT_DISPLAY_IN, role="option",
                             colour_content=(i == 1)) for i in range(2)]
    render_option_set([_fake_struct({"O"}, _log4), _fake_struct({"O"}, _log4)],
                      [os.path.join(_c5d, f"cc{i}.png") for i in range(2)], _c5c)
    check("C5_colour_content_propagates_across_set",
          all(s_["colour_content"] for s_ in _c5c) and False in _log4
          and all(s_["element_colours"] == "black" for s_ in _c5c))
    # a colour-content PROBLEM figure asks its structure draw_fn for black atoms
    _log5 = []
    _c5e = make_figure_spec(6, "schematic", FIG_PROBLEM_DISPLAY_IN,
                            series=series_defaults(1), colour_content=True)
    render_figure(_fake_struct({"O"}, _log5), os.path.join(tmp, "c5e.png"), _c5e)
    check("C5_colour_content_blacks_structure_problem_figure", False in _log5)
    check("C5_non_structure_set_untouched",
          all(s_["element_colours"] is None for s_ in _r2e))
    # C6. Atom palette: every coloured symbol is TEXT-tier and CVD-family-true.
    check("C6_atom_palette_is_text_tier",
          all(wcag_contrast("#%02X%02X%02X" % tuple(int(round(c * 255)) for c in v))
              >= WCAG_TEXT_MIN for v in ATOM_PALETTE.values()))

    # ======================================================================
    # v5.89 — GAP-2026-11-02-QUESTION-AND-FIGURE-FIDELITY fixtures. Every
    # fixture reproduces the shipped defect and asserts the gate catches it.
    # ======================================================================
    _csir = {"schema": 1, "evidence": {"status": "measured", "pictures": 110},
             "monochrome": True, "option_frame": False,
             "problem": {"n": 26, "placement_imposed": True,
                         "cap_pt": {"p10": 5.2, "p50": 6.4, "p90": 8.3}},
             "option": {"n": 84, "placement_imposed": False,
                        "cap_pt": {"p10": 6.2, "p50": 11.1, "p90": 13.2}},
             "cap_stroke_pooled": {"p10": 6.2, "p50": 7.3, "p90": 8.5}}
    _tp = structure_tokens(_csir, "problem")
    _to = structure_tokens(_csir, "option")
    _td = structure_tokens(None, "option")
    check("N1_tokens_placement_imposed_role_uses_target",
          _tp["font_pt"] == ONPAGE_TARGET_PT and _tp["source"] == "default")
    check("N1_tokens_measured_option_role",
          abs(_to["font_pt"] - 15.612) < 0.01 and abs(_to["line_pt"] - 1.521) < 0.01
          and abs(_to["bond_pt"] - 1.44 * _to["font_pt"]) < 0.01)
    check("N1_tokens_no_evidence_defaults",
          _td["font_pt"] == 10.0 and abs(_td["line_pt"] - 1.016) < 0.01
          and _td["bond_pt"] == 14.4 and _td["monochrome"] is True)
    _blk = ("x\nFIGURE_STYLE_PROFILE: {\"monochrome\":false,\"evidence\":{\"status\":\"measured\"}}\n"
            "FIGURE_STYLE_PROFILE: {\"monochrome\":true,\"evidence\":{\"status\":\"measured\"}}\n")
    check("N2_parse_reads_last_block", parse_figure_style_block(_blk)["monochrome"] is True)
    check("N2_legacy_rules_give_defaults",
          load_style_profile("## no profile block here\n")["evidence"]["status"] == "none"
          and load_style_profile(None)["monochrome"] is True)
    check("N2_malformed_block_is_none",
          parse_figure_style_block("FIGURE_STYLE_PROFILE: {not json\n") is None)
    check("N3_unmeasured_profile_leaves_non_chem_untouched",
          style_flags(None) == {"profile_status": "none", "monochrome_generic": None,
                                "option_frame": None})
    # The writer-side parser in analyse_engine and this reader must be byte-
    # identical (one artefact, one reader; drift-locked).
    # Read the WRITER's source as text (never imported: analyse_engine is a Step-5
    # engine and is not routed to the Create/Explain triggers that load this file).
    try:
        import inspect as _insp
        _ae_txt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "analyse_engine.py"), encoding="utf-8").read()
        _mine = _insp.getsource(parse_figure_style_block)
        _same = _mine in _ae_txt
    except Exception:                                          # noqa: BLE001
        _same = False
    check("N2_style_block_parser_drift_lock", _same)

    def _fake_native(width_in, atom_pt, tokens=None, meta_extra=None, edge_ink=False):
        from PIL import Image as _I, ImageDraw as _D
        import io as _io

        def _d(ax=None, series=None, palette=None):
            raise AssertionError("native draw must not be drawn by matplotlib")
        _d.render_mode = "native_raster"
        _d.tokens = dict(tokens or {"font_pt": atom_pt, "line_pt": 1.0,
                                    "bond_pt": 1.44 * atom_pt, "monochrome": True})

        def _np(dpi=300):
            W = int(round(width_in * dpi)); H = int(round(0.6 * dpi))
            im = _I.new("L", (W, H), 255); dr = _D.Draw(im)
            dr.line([W // 4, H // 2, 3 * W // 4, H // 2], fill=0, width=4)
            if edge_ink:
                dr.line([0, 0, 0, H - 1], fill=0, width=2)
            b = _io.BytesIO(); im.save(b, "PNG", dpi=(dpi, dpi))
            meta = {"atom_label_pt": atom_pt, "highlight_bands": 0, "overprint_px": 0,
                    "marks_drawn": [], "marks_failed": []}
            meta.update(meta_extra or {})
            return b.getvalue(), W / float(dpi), meta
        _d.native_png = _np
        return _d
    _ns = make_figure_spec(7, "schematic", 6.0, chem=True, marked_sites=[],
                           stem="Identify the major product, P.")
    _np1 = os.path.join(tmp, "n4.png")
    render_figure(_fake_native(3.2, 10.0), _np1, _ns)
    _h4, _w4 = audit_figure(_ns, _np1, descr="x")
    check("N4_native_is_placed_at_natural_size",
          _ns["render_mode"] == "native_raster" and _ns["placement_scale"] == 1.0
          and abs(_ns["placed_in"] - 3.2) < 0.01 and _ns["font_pt_native"]["atom_label"] == 10.0)
    check("N4_native_clean_render_passes_every_gate", _h4 == [])
    _no = make_figure_spec(7, "option_canvas", FIG_OPT_DISPLAY_IN, role="option",
                           chem=True, marked_sites=[])
    render_figure(_fake_native(1.3, 2.3), os.path.join(tmp, "n5.png"), _no)
    check("N5_shipped_2pt_option_label_is_caught",
          any("G-FIGLABEL" in m for m in g_figlabel(_no)))
    _no2 = make_figure_spec(7, "option_canvas", FIG_OPT_DISPLAY_IN, role="option",
                            chem=True, marked_sites=[])
    render_figure(_fake_native(1.6, 15.6), os.path.join(tmp, "n5b.png"), _no2)
    check("N5_measured_option_label_passes", g_figlabel(_no2) == [])
    # N5 (2026.11.02 review): the ATOM-LABEL term is what makes the gate see text
    # inside a structure picture. A native record whose reagent/body text is large
    # but whose atom labels print at 2.3 pt must fire; reading 'small' alone (the
    # pre-v5.89 gate) passes it.
    _no3 = {**_no2, "font_pt_native": {**_no2["font_pt_native"], "small": 15.6,
                                       "body": 15.6, "atom_label": 2.3}}
    check("N5_atom_label_term_is_read",
          any("G-FIGLABEL" in m for m in g_figlabel(_no3))
          and g_figlabel({**_no3, "font_pt_native": {**_no3["font_pt_native"],
                                                     "atom_label": 15.6}}) == [])
    _nw = make_figure_spec(7, "schematic", 6.0, chem=True, marked_sites=[])
    render_figure(_fake_native(8.0, 10.0), os.path.join(tmp, "n6.png"), _nw)
    check("N6_overwide_native_scaled_below_floor_is_caught",
          abs(_nw["placement_scale"] - 0.75) < 0.01
          and any("G-FIGLABEL" in m for m in g_figlabel(_nw))
          and g_figscale(_nw) == [])
    _os = [make_figure_spec(8, "option_canvas", FIG_OPT_DISPLAY_IN, role="option",
                            chem=True, marked_sites=[]) for _ in range(3)]
    _od = os.path.join(tmp, "n7"); os.makedirs(_od, exist_ok=True)
    _op = [os.path.join(_od, f"o{i}.png") for i in range(3)]
    render_option_set([_fake_native(w, 15.6) for w in (1.1, 1.9, 1.4)], _op, _os)
    check("N7_native_option_set_uniform_canvas",
          len({tuple(s_["png_px"]) for s_ in _os}) == 1
          and g_figoptwindow(_os) == [] and g_figoptunif(_os, _op) == [])
    try:
        render_option_set([_fake_native(1.1, 15.6), _fake_native(1.2, 12.0)],
                          _op[:2], _os[:2])
        _raised = False
    except FiguralError:
        _raised = True
    check("N7_native_set_with_two_bond_lengths_refused", _raised)
    # R1.1 fix 4 (release 2026.12.13): blueprint_core.fig_scale_unfixable reads the column as FIG_SCALE_COLUMN_IN —
    # it must equal FIG_COLUMN_IN (read as text: the thin core is never imported here)
    try:
        import re as _re11
        _bcp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blueprint_core.py")
        _m11 = _re11.search(r"^FIG_SCALE_COLUMN_IN = ([0-9.]+)", open(_bcp, encoding="utf-8").read(), _re11.M)
        check("R11_fig_scale_column_matches_FIG_COLUMN_IN", bool(_m11) and float(_m11.group(1)) == FIG_COLUMN_IN)
    except OSError:
        check("R11_fig_scale_column_matches_FIG_COLUMN_IN", True)      # blueprint_core not beside this file
    # N22 (2026.11.02 pass-2): a single native figure whose stem interrogates colour
    # renders black even under colour tokens (Q7b.13 on the native path).
    _c22 = _fake_native(1.2, 10.0, tokens={"font_pt": 10.0, "line_pt": 1.0, "bond_pt": 14.4,
                                           "monochrome": False})
    _calls22 = []
    _c22.set_element_colours = lambda v: _calls22.append(v)
    _s22 = make_figure_spec(22, "schematic", 6.0, chem=True, marked_sites=[], colour_content=True)
    render_figure(_c22, os.path.join(tmp, "n22.png"), _s22)
    check("N22_native_colour_content_renders_black",
          _calls22 == [False] and _s22.get("element_colours") == "black")
    # N23: a single FRAMED native option records its framed width and shifted boxes.
    _s23 = make_figure_spec(23, "option_canvas", FIG_OPT_DISPLAY_IN, role="option",
                            chem=True, marked_sites=[])
    _s23["style_option_frame"] = True
    _p23 = os.path.join(tmp, "n23.png")
    render_figure(_fake_native(1.1, 15.6, meta_extra={"label_boxes_px": [[10, 10, 20, 20]]}), _p23, _s23)
    from PIL import Image as _I23
    check("N23_single_framed_option_width_and_coordinates_are_final",
          abs(_s23["placed_in"] - _I23.open(_p23).width / float(FIGURAL_DPI)) < 1e-3
          and (_s23["native_meta"].get("label_boxes_px") or [[0]])[0][0] > 10)
    # N21 (2026.11.02 review): a FRAMED native option set records the framed width and
    # gate coordinates in the final canvas (centring offset + frame pad).
    _fs21 = [make_figure_spec(21, "option_canvas", FIG_OPT_DISPLAY_IN, role="option",
                              chem=True, marked_sites=[]) for _ in range(2)]
    for _s21 in _fs21:
        _s21["style_option_frame"] = True
    _p21 = [os.path.join(_od, f"f{i}.png") for i in range(2)]
    render_option_set([_fake_native(1.1, 15.6, meta_extra={"label_boxes_px": [[10, 10, 20, 20]]}),
                       _fake_native(1.5, 15.6, meta_extra={"label_boxes_px": [[10, 10, 20, 20]]})],
                      _p21, _fs21)
    from PIL import Image as _I21
    _w21 = _I21.open(_p21[0]).width
    _lb0 = _fs21[0]["native_meta"].get("label_boxes_px") or [[0, 0, 0, 0]]
    _lb1 = _fs21[1]["native_meta"].get("label_boxes_px") or [[0, 0, 0, 0]]
    check("N21_framed_option_set_width_and_coordinates_are_final",
          abs(_fs21[0]["placed_in"] - _w21 / float(FIGURAL_DPI)) < 1e-3
          and _lb0[0][0] > _lb1[0][0] > 10)
    _bad = [dict(_os[0]), dict(_os[1])]
    _bad[1]["tokens"] = {**_bad[1]["tokens"], "bond_pt": 9.0}
    check("N7_optwindow_catches_differing_tokens",
          any("G-FIGOPTWINDOW" in m for m in g_figoptwindow(_bad)))
    # N8 MARK-IFF-NAMED. The 18 owner fixtures (GAP-2026-11-02 F3(g)).
    _cases = [
        ("In which of the following compounds, the underlined proton possesses the lowest pKa value?", True),
        ("In ¹H NMR, the multiplicity pattern expected for the highlighted protons in the following compounds is", True),
        ("The isopentenyl pyrophosphate formed through mevalonate pathway using acetyl CoA containing a ¹⁴C labelled (*) carbonyl carbon is", True),
        ("The number of optically active stereoisomers for the following compound is", False),
        ("Which of the following compounds exhibit R-configuration?", False),
        ("Identify the products A and B in the following reaction.", False),
        ("Identify the major product, P formed in the following reaction.", False),
        ("The correct sequence of reagents to effect the following transformation is", False),
        ("The total number of stereoisomers possible for pentane-2,3,4-triol (shown) is", False),
        ("Cycloheptatriene (shown) is treated with triphenylmethyl tetrafluoroborate in CH2Cl2. The major product is", False),
        ("The bond marked in bold in the following compound is cleaved on heating. The product is", True),
        ("The carbon indicated by the arrow in the following carbocation migrates to give", True),
        ("The relative rates of deprotonation at sites a, b and c of the compound shown are", True),
        ("Arrange the protons Ha, Hb and Hc in the following compound in decreasing order of chemical shift.", True),
        ("The C2–C3 bond of the diene shown rotates during", True),
        ("Compound A on heating gives B. Identify A.", False),
        ("Match List I with List II.", False),
        ("The deuterium-labelled benzaldehyde shown undergoes the Cannizzaro reaction. The alcohol formed is", True),
    ]
    check("N8_stem_lexicon_18_of_18",
          all(stem_names_site(st) == exp for st, exp in _cases))
    _q37 = "The total number of stereoisomers possible for pentane-2,3,4-triol (shown) is"
    _m_unnamed = make_figure_spec(37, "schematic", 6.0, chem=True, marked_sites=[], stem=_q37)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "atom", "index": 2}, "device": "asterisk"}]}),
        os.path.join(tmp, "n8a.png"), _m_unnamed)
    check("N8_unnamed_mark_is_caught (Q37 circled stereocentres)",
          any("G-FIGMARK" in m for m in g_figmark(_m_unnamed)))
    _q41 = "In which of the following compounds, the underlined proton possesses the lowest pKa value?"
    _decl = [{"site": {"kind": "atom", "index": 4}, "device": "underline",
              "stem_phrase": "the underlined proton"}]
    _m_ok = make_figure_spec(41, "schematic", 6.0, chem=True, marked_sites=_decl, stem=_q41)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "atom", "index": 4}, "device": "underline"}]}),
        os.path.join(tmp, "n8b.png"), _m_ok)
    check("N8_declared_named_mark_passes", g_figmark(_m_ok) == [])
    _m_dev = make_figure_spec(41, "schematic", 6.0, chem=True, stem=_q41,
                              marked_sites=[{**_decl[0], "device": "bold"}])
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "atom", "index": 4}, "device": "bold"}]}),
        os.path.join(tmp, "n8c.png"), _m_dev)
    check("N8_device_word_mismatch_is_caught",
          any("does not name the drawn device" in m for m in g_figmark(_m_dev)))
    _m_miss = make_figure_spec(41, "schematic", 6.0, chem=True, marked_sites=[], stem=_q41)
    render_figure(_fake_native(2.0, 10.0), os.path.join(tmp, "n8d.png"), _m_miss)
    check("N8_named_site_without_declaration_is_caught",
          any("no declared stem_phrase covers" in m for m in g_figmark(_m_miss)))
    _m_fail = make_figure_spec(41, "schematic", 6.0, chem=True, marked_sites=_decl, stem=_q41)
    render_figure(_fake_native(2.0, 10.0, meta_extra={
        "marks_drawn": [{"site": {"kind": "atom", "index": 4}, "device": "underline"}],
        "marks_failed": [{"site": {"kind": "atom", "index": 4}, "device": "underline"}]}),
        os.path.join(tmp, "n8e.png"), _m_fail)
    check("N8_unplaceable_mark_is_caught",
          any("could not be placed" in m for m in g_figmark(_m_fail)))
    check("N8_legacy_sidecar_is_silent", g_figmark({"class": "schematic"}) == [])
    # N18 (v5.89 review): a letter mark carries ITS letter; drawn letters must match.
    _q18 = "The protons a and b in the compound shown are"
    _d18 = [{"site": {"kind": "atom", "index": 1}, "device": "letter", "text": "a",
             "stem_phrase": "protons a and b"},
            {"site": {"kind": "atom", "index": 2}, "device": "letter", "text": "b",
             "stem_phrase": "protons a and b"}]
    _m18 = make_figure_spec(18, "schematic", 6.0, chem=True, marked_sites=_d18, stem=_q18)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "atom", "index": 1}, "device": "letter", "text": "a"},
        {"site": {"kind": "atom", "index": 2}, "device": "letter", "text": "b"}]}),
        os.path.join(tmp, "n18a.png"), _m18)
    check("N18_letter_marks_with_their_letters_pass", g_figmark(_m18) == [])
    _m18b = make_figure_spec(18, "schematic", 6.0, chem=True, marked_sites=_d18, stem=_q18)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "atom", "index": 1}, "device": "letter", "text": "a"},
        {"site": {"kind": "atom", "index": 2}, "device": "letter", "text": "a"}]}),
        os.path.join(tmp, "n18b.png"), _m18b)
    check("N18_drawn_letter_differing_from_declared_is_caught",
          any("G-FIGMARK" in m for m in g_figmark(_m18b)))
    _d18c = [dict(_d18[0], text=""), _d18[1]]
    check("N18_letter_without_text_is_caught",
          any("declares no 'text'" in m for m in g_figmark(
              make_figure_spec(18, "schematic", 6.0, chem=True, marked_sites=_d18c, stem=_q18))))
    _d18d = [dict(_d18[0], text="c"), _d18[1]]
    check("N18_letter_absent_from_phrase_is_caught",
          any("does not occur in its stem_phrase" in m for m in g_figmark(
              make_figure_spec(18, "schematic", 6.0, chem=True, marked_sites=_d18d, stem=_q18))))
    check("N18_letter_after_H_counts",
          not any("does not occur in its stem_phrase" in m for m in g_figmark(
              make_figure_spec(18, "schematic", 6.0, chem=True, stem="Ha is the most acidic",
                               marked_sites=[{"site": {"kind": "atom", "index": 1},
                                              "device": "letter", "text": "a",
                                              "stem_phrase": "Ha"}]))))
    # N19 (v5.89 review): an option canvas defaults to an EMPTY declaration (no mark).
    _m24 = make_figure_spec(24, "schematic", 6.0, chem=True, stem="The underlined proton is",
                            marked_sites=[{"site": "C3", "device": "underline",
                                           "stem_phrase": "The underlined proton"}])
    render_figure(_fake_native(2.0, 10.0), os.path.join(tmp, "n24.png"), _m24)
    try:
        _r24 = g_figmark(_m24)
        _ok24 = any("malformed declaration" in m for m in _r24)
    except Exception:                                          # noqa: BLE001
        _ok24 = False
    check("N24_malformed_mark_declaration_is_a_finding_not_a_crash", _ok24)
    _m24b = make_figure_spec(24, "schematic", 6.0, chem=True, stem="The underlined proton is",
                             marked_sites=[{"site": {"kind": "atom", "index": 1}, "device": "underline",
                                            "stem_phrase": 7}])
    render_figure(_fake_native(2.0, 10.0), os.path.join(tmp, "n24b.png"), _m24b)
    try:
        _ok24b = any("is not text" in m for m in g_figmark(_m24b))
    except Exception:                                          # noqa: BLE001
        _ok24b = False
    check("N24_non_text_stem_phrase_is_a_finding_not_a_crash", _ok24b)
    _s25 = make_figure_spec(25, "schematic", 6.0, chem=True, marked_sites=[])
    _p25 = os.path.join(tmp, "n25.png")
    render_figure(_fake_native(1.5, 10.0, edge_ink=True), _p25, _s25)
    _s25["style_option_frame"] = True          # an exam that frames its OPTIONS
    check("N25_problem_figure_clip_check_not_skipped_by_option_frame_flag",
          any("outermost edge" in m for m in g_figink(_s25, _p25)))
    check("N19_option_role_defaults_to_no_mark_declaration",
          make_figure_spec(19, "schematic", 1.3, chem=True, role="option")["marked_sites"] == []
          and make_figure_spec(19, "schematic", 6.0, chem=True)["marked_sites"] is None)
    _m_ov = make_figure_spec(7, "schematic", 6.0, chem=True, marked_sites=[])
    render_figure(_fake_native(2.0, 10.0, meta_extra={"overprint_px": 37,
                                                      "highlight_bands": 2}),
                  os.path.join(tmp, "n9.png"), _m_ov)
    check("N9_overprint_is_caught", any("G-FIGOVERPRINT" in m for m in g_figoverprint(_m_ov)))
    check("N10_highlight_band_is_caught",
          any("G-FIGBONDORDER" in m for m in g_figbondorder(_m_ov)))
    _leg_hl = {**make_figure_spec(7, "schematic", 6.0), "highlight": {"atoms": [], "bonds": [3]}}
    check("N10_legacy_highlight_band_reported_amber",
          [m[:16] for m in g_figbondorder(_leg_hl)] == ["W-FIGBONDORDER: "]
          and severity_of("W-FIGBONDORDER") == "AMBER")
    _chem_black = make_figure_spec(7, "schematic", FIG_PROBLEM_DISPLAY_IN,
                                   series=series_defaults(1), chem=True)
    # 2026.11.02 review: the drawing must be GENUINELY accent-free (draw2 inked its
    # series from series[i]["colour"], so the old fixture passed with or without the
    # chem exemption). The non-chem control on the SAME PNG proves it would fire.
    render_figure(lambda ax, s_, pal: draw_schem(ax, s_, pal, "#000000"),
                  os.path.join(tmp, "n11.png"), _chem_black)
    check("N11_chemistry_exempt_from_accent_presence",
          g_figaccent(_chem_black, os.path.join(tmp, "n11.png")) == []
          and any("G-FIGACCENT" in m for m in
                  g_figaccent({**_chem_black, "chem": False}, os.path.join(tmp, "n11.png"))))
    _mono_prof = {"evidence": {"status": "measured"}, "monochrome": True,
                  "option_frame": False, "option_frame_share": 0.0}
    _ms = make_figure_spec(4, "data_series", FIG_PROBLEM_DISPLAY_IN,
                           series=series_defaults(2), key_mode="legend",
                           style_profile=_mono_prof)
    _mp = os.path.join(tmp, "n12.png")
    render_figure(draw2, _mp, _ms)
    check("N12_measured_monochrome_exam_renders_black",
          coloured_fraction(_mp) < ACCENT_MIN_FRAC and g_figcolour(_ms, _mp) == []
          and g_figseries(_ms) == [])
    _fs = [make_figure_spec(5, "option_canvas", FIG_OPT_DISPLAY_IN, role="option",
                            style_profile=_mono_prof) for _ in range(2)]
    _fp = [os.path.join(tmp, f"n13_{i}.png") for i in range(2)]
    render_option_set([_fake_struct({"O"}, []), _fake_struct({"O"}, [])], _fp, _fs)
    _np_ = _try_import("numpy"); _PI = _try_import("PIL.Image")
    _framed13 = _ink_mask_and_frame(_np_.array(_PI.open(_fp[0]).convert("L")).astype(int),
                                    _np_)[2]
    check("N13_measured_unframed_exam_draws_no_option_frame", _framed13 is False)
    _ec = make_figure_spec(7, "schematic", 6.0, chem=True, marked_sites=[])
    _ecp = os.path.join(tmp, "n14.png")
    render_figure(_fake_native(2.0, 10.0, edge_ink=True), _ecp, _ec)
    check("N14_clipped_native_stroke_is_caught",
          any(m.startswith("G-FIGINK") for m in g_figink(_ec, _ecp)))
    check("N15_new_gates_void_the_item_never_block",
          all(severity_of(g) == "VOID_ITEM" for g in
              ("G-FIGMARK", "G-FIGOVERPRINT", "G-FIGBONDORDER", "G-FIGLABELPX")))
    _rs = {**make_figure_spec(7, "option_canvas", FIG_OPT_DISPLAY_IN, role="option"),
           "raster_content": True, "png_dpi": 300, "placement_scale": 1.0}
    _rp = os.path.join(tmp, "n16.png")
    _PI.new("L", (390, 280), 255).save(_rp, dpi=(300, 300))
    from PIL import ImageDraw as _PD
    _ri = _PI.open(_rp).convert("L"); _rd = _PD.Draw(_ri)
    from PIL import ImageFont as _PF
    try:
        import matplotlib.font_manager as _fmx
        _fnt = _PF.truetype(_fmx.findfont("DejaVu Sans"), 11)   # ~2.6 pt at 300 dpi
    except Exception:                                          # noqa: BLE001
        _fnt = None
    for _k in range(12):
        _rd.text((20 + 28 * _k, 120), "O", fill=0, font=_fnt)
    _ri.save(_rp, dpi=(300, 300))
    check("N16_legacy_raster_tiny_labels_enter_ladder",
          any(m.startswith("G-FIGLABELPX") for m in g_figlabel_pixels(_rs, _rp)))
    # v5.99 (R0.5b B-3): a native drawing whose recorded label metrics pass g_figlabel gives no W-FIGLABELPX on the
    # same tiny-blob image; metrics below the floor / not recorded keep the advisory; a legacy raster keeps G-FIGLABELPX
    _ns = {k: v for k, v in _rs.items() if k != "raster_content"}
    _ns_ok = dict(_ns, font_pt_native={"atom_label": 9.466, "small": 9.466, "body": 9.466})
    _ns_low = dict(_ns, font_pt_native={"atom_label": 5.0, "small": 5.0, "body": 5.0})
    _w_before = g_figlabel_pixels(dict(_ns_low), _rp)
    check("B3_native_metrics_pass_no_pixel_warning",
          g_figlabel(_ns_ok) == [] and g_figlabel_pixels(_ns_ok, _rp) == [])
    check("B3_metrics_below_floor_keep_warning",
          g_figlabel(_ns_low) != [] and any(m.startswith("W-FIGLABELPX") for m in _w_before))
    check("B3_metrics_not_recorded_keep_warning",
          any(m.startswith("W-FIGLABELPX") for m in g_figlabel_pixels(dict(_ns), _rp)))
    check("B3_legacy_raster_unchanged_even_with_metrics",
          any(m.startswith("G-FIGLABELPX") for m in g_figlabel_pixels(dict(_rs, font_pt_native=_ns_ok["font_pt_native"]),
                                                                       _rp)))
    try:
        _odd = g_figlabel_pixels({"font_pt_native": {"atom_label": "x"}, "placement_scale": 1.0}, _rp)
        _odd_ok = isinstance(_odd, list)
    except Exception:                                          # noqa: BLE001
        _odd_ok = False
    check("B3_malformed_metrics_never_raise", _odd_ok)
    # N20 (v5.89 review): structure_tokens never raises on malformed evidence, and a
    # profile that is not 'measured' never yields 'measured' tokens.
    _bad_profiles = [{"problem": {"n": "12.5", "cap_pt": {"p50": 7.0}}},
                     {"problem": {"n": "x", "cap_pt": [1, 2]}},
                     {"problem": {"n": 30, "cap_pt": "7"}, "cap_stroke_pooled": {"p50": "y"}},
                     {"problem": [], "option": None}, "junk", None]
    _ok20 = True
    for _bpf in _bad_profiles:
        try:
            _t20 = structure_tokens(_bpf)
            _ok20 = _ok20 and _t20["source"] == "default" and _t20["font_pt"] == ONPAGE_TARGET_PT
        except Exception:                                      # noqa: BLE001
            _ok20 = False
    check("N20_structure_tokens_never_raises_and_never_fakes_measured", _ok20)
    # ======================================================================
    # 2026.11.02 review fixtures (B1, B2, B3, B6, B8). Each FAILS on the code
    # before the fix it names.
    # ======================================================================
    # B1 ordinary reaction wording names no site; the real site phrases still do.
    _fp_stems = ["The reagent required over the arrow in the following conversion is",
                 "Identify the reagents indicated for the following transformation.",
                 "The product of the reaction indicated below is",
                 "Substitution at position 2 of pyridine gives"]
    _ok_b1 = True
    for _i, _st in enumerate(_fp_stems):
        _sb1 = make_figure_spec(70 + _i, "schematic", 6.0, chem=True, marked_sites=[], stem=_st)
        render_figure(_fake_native(2.0, 10.0), os.path.join(tmp, f"b1_{_i}.png"), _sb1)
        _ok_b1 = _ok_b1 and g_figmark(_sb1) == [] and not stem_names_site(_st)
    check("B1_reaction_wording_is_not_a_site_name", _ok_b1)
    check("B1_site_phrases_still_named",
          stem_names_site("The C2–C3 bond of the diene shown rotates during")
          and stem_names_site("The substituent on carbon C-4 is")
          and stem_names_site("The C3 carbon of the ring is")
          and stem_names_site("The proton marked with an asterisk is")
          and stem_names_site("The group indicated by an arrow is")
          and stem_names_site("The encircled atom is")
          and {"locants"} <= {k for k, _ in stem_site_matches("The C2–C3 bond of the diene")}
          and {"marked"} <= {k for k, _ in stem_site_matches("the bond marked in bold")})
    # B2 a bold mark recorded as ONE bar over a two-line bond is caught natively.
    _b2 = make_figure_spec(80, "schematic", 6.0, chem=True)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "bond", "index": 0}, "device": "bold", "bond_order": 2.0,
         "bond_lines": 2, "bold_lines": 1}]}), os.path.join(tmp, "b2a.png"), _b2)
    _b2ok = make_figure_spec(80, "schematic", 6.0, chem=True)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "bond", "index": 0}, "device": "bold", "bond_order": 2.0,
         "bond_lines": 2, "bold_lines": 2},
        {"site": {"kind": "bond", "index": 1}, "device": "bold", "bond_order": 1.0,
         "bond_lines": 1, "bold_lines": 1}]}), os.path.join(tmp, "b2b.png"), _b2ok)
    _b2leg = make_figure_spec(80, "schematic", 6.0, chem=True)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "bond", "index": 0}, "device": "bold", "bond_order": 3.0}]}),
        os.path.join(tmp, "b2c.png"), _b2leg)
    check("B2_bold_bar_over_multiple_bond_is_caught",
          any("G-FIGBONDORDER" in m and "one bar" in m for m in g_figbondorder(_b2))
          and any("G-FIGBONDORDER" in m for m in g_figbondorder(_b2leg))
          and g_figbondorder(_b2ok) == []
          and any("G-FIGBONDORDER" in m for m in audit_figure(_b2, os.path.join(tmp, "b2a.png"))[0]))
    # B3 a scheme's marks carry their tile; an untiled declaration matches only an
    # untiled (single-molecule) record.
    _q63 = "The bond marked in bold in the following scheme is cleaved."
    _decl3 = [{"site": {"kind": "bond", "index": 1}, "device": "bold",
               "stem_phrase": "The bond marked in bold", "tile": 0}]
    _drawn3 = [{"site": {"kind": "bond", "index": 1}, "device": "bold", "tile": 0}]
    _s3 = make_figure_spec(63, "schematic", 6.0, chem=True, marked_sites=_decl3, stem=_q63)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": _drawn3}),
                  os.path.join(tmp, "b3a.png"), _s3)
    _s3u = make_figure_spec(63, "schematic", 6.0, chem=True, stem=_q63,
                            marked_sites=[{k: v for k, v in _decl3[0].items() if k != "tile"}])
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": _drawn3}),
                  os.path.join(tmp, "b3b.png"), _s3u)
    _s3w = make_figure_spec(63, "schematic", 6.0, chem=True, marked_sites=_decl3, stem=_q63)
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [dict(_drawn3[0], tile=2)]}),
                  os.path.join(tmp, "b3c.png"), _s3w)
    _s3m = make_figure_spec(63, "schematic", 6.0, chem=True, stem=_q63,
                            marked_sites=[{k: v for k, v in _decl3[0].items() if k != "tile"}])
    render_figure(_fake_native(2.0, 10.0, meta_extra={"marks_drawn": [
        {"site": {"kind": "bond", "index": 1}, "device": "bold"}]}),
        os.path.join(tmp, "b3d.png"), _s3m)
    check("B3_scheme_marks_matched_by_tile",
          g_figmark(_s3) == [] and g_figmark(_s3m) == []
          and any("differ from declared" in m for m in g_figmark(_s3u))
          and any("differ from declared" in m for m in g_figmark(_s3w))
          and _mark_key({"site": {"kind": "atom", "index": 1}, "device": "asterisk"})
          == _mark_key({"site": {"kind": "atom", "index": 1}, "device": "asterisk", "tile": None}))
    # B6 a colour (monochrome=False) native option set keeps RGB; a set whose options
    # differ in coloured elements is switched black ONCE for the whole set; the
    # monochrome default is unchanged (greyscale, "black").
    def _fake_colour(elems, log, width_in=1.2):
        from PIL import Image as _I6, ImageDraw as _D6
        import io as _io6
        st = {"c": True}

        def _d(ax=None, series=None, palette=None):
            raise AssertionError("native draw must not be drawn by matplotlib")
        _d.render_mode = "native_raster"
        _d.tokens = {"font_pt": 15.6, "line_pt": 1.0, "bond_pt": 22.5, "monochrome": False}
        _d.coloured_elements = frozenset(elems)
        _d.element_colours = True

        def _sec(flag):
            log.append(bool(flag)); st["c"] = bool(flag); _d.element_colours = bool(flag)
        _d.set_element_colours = _sec

        def _np6(dpi=300):
            W6, H6 = int(width_in * dpi), int(0.5 * dpi)
            im6 = _I6.new("RGB", (W6, H6), (255, 255, 255)); dr6 = _D6.Draw(im6)
            dr6.line([W6 // 4, H6 // 2, 3 * W6 // 4, H6 // 2], fill=(0, 0, 0), width=4)
            dr6.rectangle([W6 // 2 - 20, H6 // 2 - 30, W6 // 2 + 20, H6 // 2 - 10],
                          fill=(213, 94, 0) if st["c"] else (0, 0, 0))
            b6 = _io6.BytesIO(); im6.save(b6, "PNG", dpi=(dpi, dpi))
            return b6.getvalue(), W6 / float(dpi), {"atom_label_pt": 15.6, "marks_drawn": [],
                                                     "marks_failed": []}
        _d.native_png = _np6
        return _d
    _l6u, _l6d = [], []
    _s6u = [make_figure_spec(66, "option_canvas", FIG_OPT_DISPLAY_IN, role="option", chem=True)
            for _ in range(2)]
    _p6u = [os.path.join(tmp, f"b6u{i}.png") for i in range(2)]
    render_option_set([_fake_colour({"O"}, _l6u), _fake_colour({"O"}, _l6u, 1.5)], _p6u, _s6u)
    _s6d = [make_figure_spec(66, "option_canvas", FIG_OPT_DISPLAY_IN, role="option", chem=True)
            for _ in range(2)]
    _p6d = [os.path.join(tmp, f"b6d{i}.png") for i in range(2)]
    render_option_set([_fake_colour({"O"}, _l6d), _fake_colour({"Br"}, _l6d)], _p6d, _s6d)
    _s6m = [make_figure_spec(66, "option_canvas", FIG_OPT_DISPLAY_IN, role="option", chem=True)
            for _ in range(2)]
    _p6m = [os.path.join(tmp, f"b6m{i}.png") for i in range(2)]
    render_option_set([_fake_native(1.2, 15.6), _fake_native(1.4, 15.6)], _p6m, _s6m)
    check("B6_colour_native_option_set_keeps_rgb_and_decides_once",
          all(_PI.open(p_).mode == "RGB" for p_ in _p6u + _p6d)
          and all(coloured_fraction(p_) > ACCENT_MIN_FRAC for p_ in _p6u)
          and all(s_["element_colours"] == "uniform" for s_ in _s6u) and _l6u == []
          and _l6d == [False, False] and all(s_["element_colours"] == "black" for s_ in _s6d)
          and all(coloured_fraction(p_) < ACCENT_MIN_FRAC for p_ in _p6d)
          and g_figoptelem(_s6u) == [] and g_figoptelem(_s6d) == [])
    check("B6_monochrome_native_option_set_unchanged",
          all(_PI.open(p_).mode == "L" for p_ in _p6m)
          and all(s_["element_colours"] == "black" for s_ in _s6m))
    # B8 the measured option-frame flag touches OPTION canvases only, and is evidence
    # only when option_frame_share was measured.
    _b8 = make_figure_spec(88, "reasoning_glyph", 2.0, style_profile=_mono_prof)
    _b8p = os.path.join(tmp, "b8.png")
    render_figure(lambda ax, s_, pal: ax.plot([0.2, 0.8], [0.5, 0.5], color="#000000"), _b8p, _b8)
    _framed_b8 = _ink_mask_and_frame(_np_.array(_PI.open(_b8p).convert("L")).astype(int), _np_)[2]
    check("B8_problem_glyph_keeps_frame_under_unframed_option_profile",
          _b8["style_option_frame"] is False and _framed_b8 is True)
    check("B8_option_frame_flag_needs_measured_share",
          style_flags({"evidence": {"status": "measured"}, "option_frame": False})["option_frame"] is None
          and style_flags({"evidence": {"status": "measured"}, "option_frame": True})["option_frame"] is None
          and style_flags({"evidence": {"status": "measured"}, "option_frame": False,
                           "option_frame_share": 0.05})["option_frame"] is False
          and style_flags({"evidence": {"status": "measured"}, "option_frame": True,
                           "option_frame_share": 0.9})["option_frame"] is True)
    check("N17_option_display_invariant_now_scoped_to_non_native",
          FIG_OPT_DISPLAY_IN == 1.3 and _no2["placed_in"] != FIG_OPT_DISPLAY_IN)

    # ── property-fuzz hardening (2026.11.02 pass-3); each FAILS on the pre-fix engine ──
    def _never(fn):
        try:
            return fn()
        except Exception as _e:                                # noqa: BLE001
            return _e
    # D6: U+0085 / U+2028 / U+2029 inside a value — the reader splits on '\n' only
    check("FZ_style_block_reader_ignores_unicode_line_separators",
          _never(lambda: parse_figure_style_block(
              'x\nFIGURE_STYLE_PROFILE: {"abbreviation_labels":["a\x85b","c\u2028d"]}\nmore'))
          == {"abbreviation_labels": ["a\x85b", "c\u2028d"]})
    # D7: a measured count of inf / JSON Infinity never raises OverflowError
    _t7 = _never(lambda: structure_tokens(
        'FIGURE_STYLE_PROFILE: {"evidence":{"status":"measured"},"problem":{"n":Infinity}}'))
    _t7b = _never(lambda: structure_tokens({"evidence": {"status": "measured"},
                                            "problem": {"n": float("inf"), "cap_pt": {"p50": 7}},
                                            "cap_stroke_pooled": {"p50": "inf"}}))
    check("FZ_structure_tokens_non_finite_counts",
          isinstance(_t7, dict) and isinstance(_t7b, dict) and _t7b["font_pt"] == ONPAGE_TARGET_PT
          and _t7b["cap_stroke"] == CAP_STROKE_DEFAULT and _never(lambda: _nint("1e309")) == 0)
    # D7 (_pct): a measured role with ENOUGH pictures but a non-finite cap height keeps the
    # default font (the n-path alone cannot reach this: n is large and finite here)
    _t7c = _never(lambda: structure_tokens({"evidence": {"status": "measured"},
                                            "problem": {"n": 50, "cap_pt": {"p50": float("inf")}}}))
    _t7d = structure_tokens({"evidence": {"status": "measured"},
                             "option": {"n": 10.0}, "cap_stroke_pooled": {"p50": 7.47e-78}})
    check("FZ_structure_tokens_implausible_cap_stroke_is_default",
          _t7d["cap_stroke"] == CAP_STROKE_DEFAULT and _t7d["cap_stroke"] > 0)
    check("FZ_structure_tokens_non_finite_cap_height_keeps_default",
          isinstance(_t7c, dict) and _t7c["font_pt"] == ONPAGE_TARGET_PT and _t7c["source"] == "default")
    # D14: malformed sidecars are findings; index 1 and 1.0 are the same site
    _f14 = [_never(lambda sp=sp: g_figmark(sp)) for sp in (
        {"render_mode": "native_raster", "chem": True, "marked_sites": [], "native_meta": True},
        {"render_mode": "native_raster", "chem": True, "marked_sites": [], "native_meta": {"marks_drawn": 3}},
        {"render_mode": "native_raster", "chem": True, "marked_sites": [], "native_meta": {"marks_failed": 2}},
        {"render_mode": "native_raster", "chem": True, "marked_sites": [], "stem": 5},
        {"render_mode": "matplotlib", "chem": True, "marked_sites": [], "highlight": {"atoms": True}})]
    check("FZ_g_figmark_malformed_sidecar_is_finding",
          all(isinstance(f, list) and any(x.startswith("G-FIGMARK") for x in f) for f in _f14))
    _m14 = {"site": {"kind": "atom", "index": 1}, "device": "asterisk",
            "stem_phrase": "the atom marked (*)"}
    check("FZ_g_figmark_int_and_float_index_match",
          _never(lambda: g_figmark({"render_mode": "native_raster", "chem": True, "marked_sites": [_m14],
                                    "stem": "Consider the atom marked (*).",
                                    "native_meta": {"marks_drawn": [dict(_m14, site={"kind": "atom",
                                                                                     "index": 1.0})],
                                                    "marks_failed": []}})) == [])
    # D15: str / inf / nan numeric fields -> a finding, never an exception
    _f15 = [_never(lambda sp=sp: g_figoverprint(sp) + g_figbondorder(sp)) for sp in (
        {"render_mode": "native_raster", "native_meta": {"overprint_px": "x", "highlight_bands": float("nan")}},
        {"render_mode": "native_raster", "native_meta": {"overprint_px": float("inf")}},
        {"render_mode": "native_raster", "native_meta": {"marks_drawn": [
            {"device": "bold", "site": {"kind": "bond", "index": 0}, "bond_order": float("inf"),
             "bold_lines": "x"}]}},
        {"render_mode": "native_raster", "native_meta": [1]})]
    check("FZ_overprint_bondorder_numeric_fields_are_findings",
          all(isinstance(f, list) and f for f in _f15))
    # Low: malformed endpoint entries are carried, never raised; non-dict profile -> defaults
    _sh = _never(lambda: _shift_native_meta({"marks_drawn": [{"bond_px_endpoints": [1, [2, 3]],
                                                              "bold_line_endpoints": [5, [[0, 0], [1, 1]]]}]},
                                            2, 3))
    check("FZ_shift_native_meta_malformed_endpoints",
          isinstance(_sh, dict) and _sh["marks_drawn"][0]["bond_px_endpoints"] == [1, [4, 6]]
          and _sh["marks_drawn"][0]["bold_line_endpoints"] == [5, [[2, 3], [3, 4]]])
    check("FZ_style_flags_non_dict_profile_defaults",
          _never(lambda: style_flags([1, 2])) == style_flags(None)
          and _never(lambda: style_flags({"evidence": [1]})) == style_flags(None))
    # release 2026.11.24 (C3): a rendered data figure carries its plotted series as 'data'
    try:
        with tempfile.TemporaryDirectory() as _td:
            _sp = make_figure_spec(1, "data_single", 3.0, series=[{"label": "A", "x": [1, 2, 3], "y": [2.0, 4.0, 6.0]}],
                                   axes={"x": "t / s", "y": "c / M"})
            _out = render_figure(lambda ax, s, pal: ax.plot(s[0]["x"], s[0]["y"]), _td + "/q1_f1.png", _sp)
        _c3 = isinstance(_out.get("data"), dict) and _out["data"]["series"][0]["y"][1] == 4.0
    except Exception as _e:                                 # noqa: BLE001
        _c3 = "matplotlib" in str(_e) or "G-FIGDEP" in str(_e)
    check("v124_figure_record_carries_plotted_data", _c3)

    print(f"SELF-TEST: {passed}/{total} PASS")
    if fails:
        print("FAILED: " + ", ".join(fails))
    return passed == total


if __name__ == "__main__":
    import sys
    if "--self-test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    print("figural_core.py — shared figure renderer + gates. Run with --self-test.")
