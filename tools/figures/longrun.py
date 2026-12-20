"""Static, paper-style flowchart of how a long-running task runs.

Usage: python3 tools/figures/longrun.py OUT_DIR  ->  longrun-wide.svg / longrun-narrow.svg
Colors come from CSS tokens (--fig-*) so the figure follows the site's light/dark theme.
"""
import html
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pipelines import NARROW_W  # noqa: E402

COLORS = {k: f"var(--fig-{k})" for k in ("blue", "violet", "teal", "red", "orange", "green")}
COLORS["muted"] = "var(--muted)"
LABEL = ("How a long-running task runs. todo, status and CLAUDE.md are always in the main agent's context. The user "
         "gives todo and CLAUDE.md, which maps to the sections of the rules, read when needed; the user's feedback goes to the main agent, which "
         "updates the rules. "
         "The main agent updates status by itself whenever the state changes: work assigned, a job queued, a run "
         "finished. The main agent only coordinates and keeps one context. It asks a checker subagent, which reads only the roadmap "
         "partition with the matching tag, and the rules if needed, and answers with suggestions: a task done before goes straight back to the "
         "main agent, a new one goes on, and only what is still open is asked to the user. Hooks block the two "
         "shortcuts: without the check the main agent can neither hand work to the workers nor ask the user. The main "
         "agent assigns the work to worker subagents, which check their own work, and queues jobs on the machine's "
         "priority queue while a script waits for the run. A reviewer subagent judges the results: after a pass it writes the "
         "roadmap entry; a failed result goes back to the workers. Once the roadmap is updated, "
         "the main agent takes the next task.")

# 24 x 24 line icons; "@" marks a filled shape
ICONS = {
    "agent": ['<rect x="5" y="9" width="14" height="11" rx="3"/>', '<path d="M12 9V5.6"/>',
              '@<circle cx="12" cy="4.4" r="1.3"/>', '@<circle cx="9.4" cy="14" r="1.2"/>',
              '@<circle cx="14.6" cy="14" r="1.2"/>', '<path d="M2.6 13v3M21.4 13v3"/>'],
    "search": ['<circle cx="10.5" cy="10.5" r="6.4"/>', '<path d="M15.3 15.3l5.5 5.5"/>',
               '<path d="M7.8 9.2h5.4M7.8 11.9h5.4"/>'],
    "code": ['<path d="M8.6 7.6L4.2 12l4.4 4.4M15.4 7.6l4.4 4.4-4.4 4.4M13.4 5.6l-2.8 12.8"/>'],
    "queue": ['<path d="M5.4 18.4V5.8M2.8 8.4l2.6-2.6L8 8.4"/>', '<path d="M11 7h9.4M11 12h6.6M11 17h3.8"/>'],
    "chip": ['<rect x="6.5" y="6.5" width="11" height="11" rx="1.6"/>',
             '<rect x="10" y="10" width="4" height="4" rx="0.6"/>',
             '<path d="M9.5 6.5V3.4M12 6.5V3.4M14.5 6.5V3.4M9.5 20.6v-3.1M12 20.6v-3.1M14.5 20.6v-3.1'
             'M6.5 9.5H3.4M6.5 12H3.4M6.5 14.5H3.4M20.6 9.5h-3.1M20.6 12h-3.1M20.6 14.5h-3.1"/>'],
    "wait": ['<path d="M6.6 3.4h10.8M6.6 20.6h10.8"/>',
             '<path d="M8 3.4v3c0 2.6 4 3.6 4 5.6s-4 3-4 5.6v3M16 3.4v3c0 2.6-4 3.6-4 5.6s4 3 4 5.6v3"/>'],
    "eye": ['<path d="M2.4 12c2.8-4.8 6-7 9.6-7s6.8 2.2 9.6 7c-2.8 4.8-6 7-9.6 7s-6.8-2.2-9.6-7z"/>',
            '<circle cx="12" cy="12" r="3"/>'],
    "person": ['<circle cx="12" cy="8" r="3.7"/>', '<path d="M4.6 20.6c0-4.4 3.2-6.6 7.4-6.6s7.4 2.2 7.4 6.6"/>'],
    "page": ['<path d="M5.5 2.5h8.3l4.7 4.7V21.5H5.5z"/>', '<path d="M13.8 2.5v4.7h4.7"/>',
             '<path d="M8.6 12h6.8M8.6 15.4h6.8"/>'],
}
T = 44          # side of an icon tile
MONO = 6.3      # advance of one character of a file name


class Fig:
    def __init__(self, prefix):
        self.p, self.parts = prefix, []

    def text(self, x, y, s, cls="d-title", anchor="middle", turn=False):
        rot = f' transform="rotate(-90 {x:g} {y:g})"' if turn else ""
        self.parts.append(f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" class="{cls}"{rot}>{html.escape(s)}</text>')

    def icon(self, cx, cy, name, color, scale):
        c, body = COLORS[color], ""
        for s in ICONS[name]:
            body += s[1:].replace("/>", f' fill="{c}" stroke="none"/>') if s[0] == "@" else s
        self.parts.append(f'<g transform="translate({cx - 12 * scale:g} {cy - 12 * scale:g}) scale({scale})" '
                          f'fill="none" stroke="{c}" stroke-width="{1.4 / scale:.3f}" stroke-linecap="round" '
                          f'stroke-linejoin="round">{body}</g>')

    def tile(self, cx, cy, name, color, dx=0, dy=0):
        self.parts.append(f'<rect x="{cx - T / 2 + dx:g}" y="{cy - T / 2 + dy:g}" width="{T}" height="{T}" rx="6" '
                          f'fill="var(--paper)" stroke="{COLORS[color]}" stroke-width="1.4"/>')
        if name:
            self.icon(cx, cy, name, color, 1.25)

    def diamond(self, cx, cy, color, ask, r=26):
        self.parts.append(f'<path d="M{cx - r},{cy} L{cx},{cy - r} L{cx + r},{cy} L{cx},{cy + r} Z" '
                          f'fill="var(--paper)" stroke="{COLORS[color]}" stroke-width="1.4"/>')
        self.text(cx, cy + 4.5, ask)

    def dot(self, cx, cy, color):
        self.parts.append(f'<circle cx="{cx:g}" cy="{cy:g}" r="3.6" fill="{COLORS[color]}"/>')

    def chip(self, x, cy, name):
        """A file: a small page and its name, starting at x. Returns its width."""
        self.icon(x + 10, cy, "page", "teal", 0.85)
        self.text(x + 25, cy + 3.5, name, "d-code", "start")
        return 25 + len(name) * MONO

    def line(self, d, color="muted", dashed=False, head=True, both=False, width=1.4):
        dash = ' stroke-dasharray="4 3"' if dashed else ""
        end = f' marker-end="url(#{self.p}-{color})"' if head else ""
        start = f' marker-start="url(#{self.p}-{color})"' if both else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{COLORS[color]}" stroke-width="{width}"{dash}{end}{start}/>')

    def cross(self, x, y, color="red", d=5):
        self.parts.append(f'<path d="M{x - d},{y - d} L{x + d},{y + d} M{x - d},{y + d} L{x + d},{y - d}" fill="none" '
                          f'stroke="{COLORS[color]}" stroke-width="2.2" stroke-linecap="round"/>')

    def svg(self, w, h, cls, top=0):
        defs = "".join(
            f'<marker id="{self.p}-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for k, c in COLORS.items())
        return (f'<svg class="loops {cls}" viewBox="0 {top:g} {w:g} {h - top:g}" role="img" aria-label="{html.escape(LABEL)}">'
                f'<defs>{defs}</defs>' + "".join(self.parts) + "</svg>")


def band(x, y, w, h, color):
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="6" fill="var(--fig-{color})" '
            f'fill-opacity="0.07" stroke="var(--fig-{color})" stroke-width="1.4"/>')


def files(f, cx, top, names):
    """A dashed box of stacked files centered on cx. Returns (left, right, bottom)."""
    w = max(25 + len(n) * MONO for n in names) + 12
    h = 24 * len(names) + 4
    f.parts.append(f'<rect x="{cx - w / 2:g}" y="{top}" width="{w:g}" height="{h}" rx="5" fill="none" '
                   f'stroke="var(--fig-teal)" stroke-width="1.2" stroke-dasharray="3 3"/>')
    for i, n in enumerate(names):
        f.chip(cx - w / 2 + 6, top + 14 + 24 * i, n)
    return cx - w / 2, cx + w / 2, top + h


def sections(f, x0, cy, names):
    """One file split into named parts, the second of them picked out."""
    f.parts.append(f'<rect x="{x0}" y="{cy - 31}" width="76" height="62" rx="4" fill="var(--paper)" '
                   f'stroke="var(--fig-teal)" stroke-width="1.2"/>')
    f.parts.append(f'<rect x="{x0 + 4}" y="{cy - 15}" width="68" height="15" rx="3" fill="var(--fig-teal)" '
                   f'fill-opacity="0.16" stroke="var(--fig-teal)" stroke-width="1.2"/>')
    for name, dy in zip(names, (-22, -7.5, 8)):
        f.text(x0 + 9, cy + dy + 3.5, name, "d-code", "start")
        f.parts.append(f'<path d="M{x0 + 30},{cy + dy} H{x0 + 66}" stroke="var(--muted)" stroke-width="1.2" '
                       f'stroke-linecap="round"/>')
    f.text(x0 + 38, cy + 23, "...", "d-code")


def roadmap(f, x0, cy):
    """The roadmap, split by tag; the checker reads the part whose tag matches, and sections of the rules."""
    sections(f, x0, cy, ("G2", "N0", "T1"))
    f.text(x0 + 38, cy + 45, "roadmap", "d-code")
    f.chip(x0 + 10, cy + 66, "rules")


def context_box(f, x, y, w, h):
    f.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="none" stroke="var(--fig-teal)" '
                   f'stroke-width="1.2" stroke-dasharray="3 3"/>')


def context_arrow(f, x, y0, y1, side_x, side_y):
    """One thick arrow into the main agent; status, whose box starts at side_x, joins it at side_y."""
    f.line(f"M{x},{y0} V{y1 - 8}", "teal", head=False, width=3.5)
    f.line(f"M{side_x},{side_y} H{x}", "teal", head=False, width=3.5)
    f.parts.append(f'<path d="M{x - 6.5},{y1 - 10} H{x + 6.5} L{x},{y1} Z" fill="var(--fig-teal)"/>')


def rules(f, x1, y1, x2, x0, cy, label_y):
    """CLAUDE.md points to the sections of the rules, read when needed, so the rules sit outside the context box."""
    sections(f, x0, cy, ("\u00a71", "\u00a72", "\u00a73"))
    f.text(x0 + 38, label_y, "rules", "d-code")
    f.line(f"M{x1},{y1} V{cy - 8} H{x2}", "teal", dashed=True)
    f.text((x1 + x2) / 2, cy - 14, "points to", "d-note")


def badge(f, x, y, name, color):
    f.parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="12" fill="var(--paper)" stroke="{COLORS[color]}" stroke-width="1.4"/>')
    f.icon(x, y, name, color, 0.68)


def wide():
    f = Fig("lrw")
    r, q = T / 2, 26                                   # half a tile; half a decision diamond
    ys, ya = 208, 298                                  # rows: main agent, then subagents and machine
    c1, ck, dn, c6, c7a, c7b, cw, c8, ps, end = 120, 250, 346, 424, 546, 624, 686, 760, 824, 935
    f.parts.append(band(8, ys - 44, 972, 88, "blue"))
    f.parts.append(band(44, ya - 34, 424, 114, "violet"))
    f.parts.append(band(476, ya - 34, 240, 114, "orange"))
    f.parts.append(band(724, ya - 34, 132, 114, "violet"))
    f.text(26, ys, "Main agent", "d-head", turn=True)
    f.text(62, ya + 12, "Subagents", "d-head", turn=True)
    f.text(494, ya + 12, "Machine", "d-head", turn=True)

    # given by the user: CLAUDE.md (maps to the rules), todo, and the feedback that the rules grow from
    top, u, yr = 56, 337, 108
    context_box(f, 94, top - 17, 166, 34)
    f.chip(114, top, "CLAUDE.md")
    f.chip(204, top, "todo")
    rules(f, 154, top - 9, 82, 4, 24, -13)
    f.line(f"M{u - r},{top} H262", "green")
    f.text(290, top - 6, "maintain", "d-note")
    f.line(f"M{u - r},{top + 15} H285 V{ys - 17} H{c1 + r + 2}", "green")
    f.text(280, 96, "feedback", "d-note", "end")
    f.line(f"M{c1 - r},{ys - 12} H42 V57", "blue")
    f.text(48, 78, "update", "d-note", "start")
    context_arrow(f, c1 - 14, 74, ys - r - 1, 114, yr)
    f.text(c1 - 23, 126, "always in", "d-note", "end")
    f.text(c1 - 23, 139, "context", "d-note", "end")
    # status: updated by the main agent itself at every change of state, and always in context too
    context_box(f, 114, yr - 13, 76, 26)
    f.chip(120, yr, "status")
    f.line(f"M{cw},{ys} V{yr} H192", "blue")
    for x in (c6 + 14, c7a):
        f.line(f"M{x},{ys} V{yr}", "blue", head=False)
        f.dot(x, yr, "blue")
    f.text((c6 + c7a) / 2 + 6, yr - 6, "auto-update", "d-note")
    # not allowed (a hook blocks it): asking the user without the check
    f.line(f"M{c1 + r},{ys - 8} H{u - 15} V{top + r + 2}", "red", dashed=True)
    f.cross(u - 15, 120)
    f.text(u - 25, 124, "hook", "d-note", "end")

    # main agent -> checker (reads one tagged partition of the roadmap) -> decide; skip: straight back
    f.line(f"M{c1 + r},{ys + 2} H{ck} V{ya - r - 2}")
    f.text(c1 + r + 5, ys + 14, "ask", "d-note", "start")
    x0 = 96
    roadmap(f, x0, ya)
    f.line(f"M{x0 + 78},{ya - 7} H{ck - r - 2}", dashed=True)
    f.line(f"M{x0 + 70},{ya + 66} H204 V{ya + 10} H{ck - r - 2}", dashed=True)
    f.text(209, ya + 70, "by section", "d-note", "start")
    f.text((x0 + 78 + ck - r) / 2, ya - 13, "by tag", "d-note")
    f.line(f"M{ck + r},{ya} H{dn} V{ys + q + 2}", "violet")
    f.text((ck + r + dn) / 2, ya - 6, "suggestions", "d-note")
    f.line(f"M{dn - 6},{ys - q + 6} V150 H{c1 + 18} V{ys - r - 2}")
    f.text(304, 146, "skip", "d-note")
    f.line(f"M{dn + 6},{ys - q + 6} V{top + r + 2}", "green")               # still open after the check: ask the user
    f.text(dn + 13, 96, "ask user", "d-note", "start")

    # go: on along the main agent's one context
    f.line(f"M{dn + q},{ys} H{c8} V{ya - r - 2}")
    f.text(dn + q - 2, ys - 6, "go", "d-note", "start")

    # not allowed (a hook blocks it): the main agent handing work to the workers without the check
    f.line(f"M{c1},{ys + r} V{ys + 38} H{c6 - 14} V{ya - r - 2}", "red", dashed=True)
    f.cross((c1 + ck) / 2, ys + 38)
    f.text((c1 + ck) / 2 + 12, ys + 34, "hook", "d-note", "start")

    # workers check their own work
    f.line(f"M{c6},{ys + 6} V{ya - r - 2}", both=True)
    f.text(c6 + 6, ys + 38, "assign", "d-note", "start")
    f.line(f"M{c6 - r},{ya + 10} H{c6 - r - 14} V{ya - 6} H{c6 - r - 2}", "violet")
    f.text(c6 - r - 4, ya + 28, "self-check", "d-note", "end")

    # the machine: a priority queue, and a script that waits for the run
    f.line(f"M{c7a},{ys + 4} V{ya - r - 2}")
    f.text(c7a + 6, ys + 38, "queue", "d-note", "start")
    f.line(f"M{c7a + r},{ya} H{c7b - r - 2}")
    f.line(f"M{c7b + r},{ya} H{cw} V{ys + 6}")
    badge(f, cw, ya, "wait", "orange")
    f.text(cw, ya + 25, "wait", "d-note")
    f.text(cw, ya + 37, "script", "d-note")

    # the reviewer judges the results.  no: back to the workers; yes: it writes the roadmap entry, then the next task
    f.text(c8 + 6, ys + 38, "results", "d-note", "start")
    f.line(f"M{c8 + r},{ya} H{ps - q - 2}", "violet")
    f.line(f"M{ps},{ya - q} V150 H{c6} V{ys - 6}")
    f.text(ps + 6, ya - q + 2, "no", "d-note", "start")
    left, _, _ = files(f, end, ya - 14, ["roadmap"])
    f.line(f"M{ps + q},{ya} H{left - 2:g}", "violet")
    f.text((856 + left) / 2, ya - 6, "yes", "d-note")
    f.text((856 + left) / 2, ya + 14, "update", "d-note")
    f.line(f"M{end},{ya - 14} V132 H{c1 + 8} V{ys - r - 2}")
    f.text((c1 + end) / 2 + 263, 128, "next task", "d-note")

    for x in (c6, c7a, cw):
        f.dot(x, ys, "blue")
    f.tile(c1, ys, "agent", "blue")
    f.tile(u, top, "person", "muted")
    f.text(u + r + 7, top + 4, "user", "d-title", "start")
    f.diamond(dn, ys, "blue", "decide")
    f.diamond(ps, ya, "violet", "pass?")
    f.tile(ck, ya, "search", "violet")
    for d in (10, 5):
        f.tile(c6, ya, "", "violet", d, d)
    f.tile(c6, ya, "code", "violet")
    f.tile(c8, ya, "eye", "violet")
    f.text(c8, ya + r + 25, "reviewer")
    f.tile(c7a, ya, "queue", "orange")
    f.tile(c7b, ya, "chip", "orange")
    lab = ya + r + 25
    f.text(ck, lab, "checker")
    f.text(c6 + 5, lab, "workers")
    f.text(c7a, lab, "priority queue")
    f.text(c7b, lab, "run")
    return f.svg(988, ya + 86, "loops-wide", -24)


def narrow():
    f = Fig("lrn")
    r, q = T / 2, 26
    xm, xs, xq = 68, 182, 298                          # columns: main agent, subagents, machine
    y1, y2, y3, y4, y5, y6, y7, yp, y8 = 188, 260, 332, 404, 492, 570, 646, 730, 816
    f.parts.append(band(14, 158, 96, 612, "blue"))
    f.parts.append(band(146, 230, 80, 534, "violet"))
    f.parts.append(band(254, 442, 88, 178, "orange"))
    f.text(38, (y5 + y6) / 2, "Main agent", "d-head", turn=True)
    f.text(219, (y5 + y6) / 2, "Subagents", "d-head", turn=True)
    f.text(334, (y5 + y6) / 2, "Machine", "d-head", turn=True)

    # given by the user: todo, CLAUDE.md (maps to the rules), and the feedback that the rules grow from
    top, uy, yr, rail = 32, 106, 130, 100
    context_box(f, 10, top - 17, 166, 34)
    f.chip(16, top, "todo")
    f.chip(73, top, "CLAUDE.md")
    rules(f, 115, top - 9, 194, 196, 10, 55)
    f.line(f"M{xs - 10},{uy - r} V66 H120 V51", "green")
    f.text(146, 62, "maintain", "d-note")
    f.line(f"M203,{uy + r} V{y1 - 9} H{xm + r + 2}", "green")
    f.text(209, 148, "feedback", "d-note", "start")
    f.line(f"M{xm + r},{y1 - 1} H300 V10 H274", "blue")
    f.text(250, y1 - 7, "update", "d-note", "start")
    context_arrow(f, xm - 14, 50, y1 - r - 1, 59, yr)
    f.text(xm - 7, 80, "always in", "d-note", "start")
    f.text(xm - 7, 93, "context", "d-note", "start")
    # status: updated by the main agent itself at every change of state, and always in context too
    context_box(f, 59, yr - 13, 75, 26)
    f.chip(65, yr, "status")
    f.line(f"M{rail},{y6} V{yr + 15}", "blue")
    f.text(rail - 5, (y4 + y5) / 2, "auto-update", "d-note", turn=True)
    # not allowed (a hook blocks it): asking the user without the check
    f.line(f"M{xm + r},{y1 - 17} H166 V{uy + r + 2}", "red", dashed=True)
    f.cross(166, 153)
    f.text(175, 157, "hook", "d-note", "start")

    # main agent -> checker (reads one tagged partition of the roadmap) -> decide; skip: straight back
    f.line(f"M{xm + r},{y1 + 7} H{xs} V{y2 - r - 2}")
    f.text(142, y1 + 19, "ask", "d-note", "start")
    roadmap(f, 264, y2)
    f.line(f"M262,{y2 - 7} H{xs + r + 2}", dashed=True)
    f.line(f"M272,{y2 + 66} H238 V{y2 + 10} H{xs + r + 2}", dashed=True)
    f.text(228, y2 + 82, "by section", "d-note", "start")
    f.text(245, y2 - 13, "by tag", "d-note")
    f.line(f"M{xs},{y2 + r + 22} V{y3} H{xm + q + 2}", "violet")
    f.text(xs, y3 + 14, "suggestions", "d-note")
    f.line(f"M{xm - q},{y3} H20 V{y1 + 8} H{xm - r - 2}")
    f.text(31, y3 - 6, "skip", "d-note")
    f.line(f"M{xm},{y3 - q} V{y3 - 42} H138 V{uy} H{xs - r - 2}", "green")   # still open after the check: ask the user
    f.text(154, uy - 12, "ask user", "d-note", "end")

    # go: on down the main agent's one context
    f.line(f"M{xm},{y3 + q} V{y7} H{xs - r - 2}")
    f.text(xm + 7, y3 + q + 7, "go", "d-note", "start")

    # workers check their own work
    f.line(f"M{xm + 6},{y4} H{xs - r - 2}", both=True)
    f.text(128, y4 + 15, "assign", "d-note")
    f.line(f"M{xs + r + 10},{y4 + 14} H{xs + r + 34} V{y4 - 4} H{xs + r + 12}", "violet")
    f.text(xs + r + 40, y4 + 7, "self-check", "d-note", "start")
    # not allowed (a hook blocks it): the main agent handing work to the workers without the check
    f.line(f"M{xm + r},{y1 + 15} H124 V{y4 - 14} H{xs - r - 2}", "red", dashed=True)
    f.cross(124, y2)
    # the machine: a priority queue, and a script that waits for the run
    f.line(f"M{xm + 4},{y5} H{xq - r - 2}")
    f.text(xm + 45, y5 - 6, "queue", "d-note", "start")
    f.line(f"M{xq},{y5 + r} V{y6 - r - 2}")
    f.line(f"M{xq - r},{y6} H{xm + 6}")
    badge(f, xs, y6, "wait", "orange")
    f.text(xs, y6 + 28, "wait script", "d-note")

    # the reviewer judges the results.  no: back to the workers; yes: it writes the roadmap entry, then the next task
    f.text(128, y7 - 6, "results", "d-note")
    f.line(f"M{xs},{y7 + r + 21} V{yp - q - 1}", "violet", head=False)
    f.line(f"M{xs - q},{yp} H20 V{y4} H{xm - 6}")
    f.text(148, yp - 9, "no", "d-note", "start")
    files(f, xs, y8 - 28, ["roadmap"])
    f.line(f"M{xs},{yp + q} V{y8 - 30}", "violet")
    f.text(xs + 8, y8 - 36, "yes, update", "d-note", "start")
    f.line(f"M{xs},{y8} V{y8 + 14} H6 V{y1 - 8} H{xm - r - 2}")
    f.text(20, y8 + 9, "next task", "d-note", "start")

    for y in (y4, y5, y6):
        f.dot(xm, y, "blue")
        f.dot(rail, y, "blue")
    f.tile(xm, y1, "agent", "blue")
    f.tile(xs, uy, "person", "muted")
    f.text(xs + r + 7, uy + 4, "user", "d-title", "start")
    f.diamond(xm, y3, "blue", "decide")
    f.diamond(xs, yp, "violet", "pass?")
    f.tile(xs, y2, "search", "violet")
    for d in (10, 5):
        f.tile(xs, y4, "", "violet", d, d)
    f.tile(xs, y4, "code", "violet")
    f.tile(xs, y7, "eye", "violet")
    f.text(xs, y7 + r + 16, "reviewer")
    f.tile(xq, y5, "queue", "orange")
    f.tile(xq, y6, "chip", "orange")
    f.text(xs, y2 + r + 16, "checker")
    f.text(xs + 5, y4 + r + 25, "workers")
    f.text(xq, y5 - r - 6, "priority queue")
    f.text(xq, y6 + r + 16, "run")
    return f.svg(NARROW_W, 844, "loops-narrow", -24)


if __name__ == "__main__":
    for name, svg in [("longrun-wide", wide()), ("longrun-narrow", narrow())]:
        open(f"{sys.argv[1]}/{name}.svg", "w").write(svg)
