"""Generate the architecture SVGs in docs/diagrams/. Re-run after edits:
    python3 docs/diagrams/build_architecture_diagram.py
then render PNGs at 2x (see docs/diagrams/README.md).
"""

from pathlib import Path
from xml.sax.saxutils import escape as esc

HERE = Path(__file__).resolve().parent
INK, NAVY, PAPER, SILVER, SLATE = "#0D1224", "#1E2941", "#F7F7FB", "#CCD1DC", "#6B7A99"
LAVENDER, CYAN, MINT = "#BAAEFF", "#8BE0F7", "#60D3B3"
FONT = "-apple-system, BlinkMacSystemFont, Arial, sans-serif"
ROLE_ACCENTS = {
    "orkes": MINT,
    "worker": CYAN,
    "ai": LAVENDER,
    "policy": MINT,
    "money": MINT,
    "ext": SLATE,
}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []

    def box(self, x, y, w, h, role, title, lines=(), dashed=False, ts=14, ls=12, align="middle", line_gap=17):
        stroke = ROLE_ACCENTS[role]
        fill = stroke if role in {"ai", "worker", "policy"} else NAVY
        title_color, detail_color = (PAPER, SILVER) if fill == NAVY else (INK, INK)
        dash = ' stroke-dasharray="6,4"' if dashed else ""
        tx = x + w / 2 if align == "middle" else x + 14
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dash}/>')
        self.parts.append(f'<text x="{tx}" y="{y + ts + 10}" text-anchor="{align}" fill="{title_color}" font-size="{ts}" font-weight="700">{esc(title)}</text>')
        for i, ln in enumerate(lines):
            self.parts.append(f'<text x="{tx}" y="{y + ts + 12 + (i + 1) * line_gap}" text-anchor="{align}" fill="{detail_color}" font-size="{ls}">{esc(ln)}</text>')

    def path(self, d, color=SILVER, dashed=False, width=1.8):
        dash = ' stroke-dasharray="5,4"' if dashed else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" marker-end="url(#arrow)"{dash}/>')

    def text(self, x, y, s, size=12, color=SILVER, weight="400", anchor="start"):
        self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-size="{size}" font-weight="{weight}">{esc(s)}</text>')

    def svg(self):
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">
<defs>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M 40 0 L 0 0 L 0 40" fill="none" stroke="{NAVY}" stroke-width="0.5"/></pattern>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="context-stroke"/></marker>
</defs>
<rect width="{self.w}" height="{self.h}" fill="{INK}"/>
<rect width="{self.w}" height="{self.h}" fill="url(#grid)"/>
{chr(10).join(self.parts)}
</svg>
"""


def body() -> str:
    """Top-to-bottom architecture for the 892 px article column."""
    c = Canvas(892, 760)
    left, width, height = 58, 474, 68
    center = left + width / 2
    right, stripe_width = 634, 202
    first_row, step = 91, 103
    case, classify, facts, policy, switch = rows = [first_row + i * step for i in range(5)]
    outcome = 654
    review_x, refund_x, outcome_width = left, 308, 224

    c.text(left, 54, "Orkes Conductor workflow", 30, PAPER, "700")
    for prev, following in zip(rows, rows[1:]):
        c.path(f"M {center} {prev + height} V {following}", width=2)
    c.path(f"M {right} {facts + height / 2} H {left + width}", CYAN, width=2)
    c.path(f"M {center - 24} {switch + height} Q {center - 24} 614 {review_x + outcome_width / 2} 635 V {outcome}", width=2)
    c.path(f"M {center + 24} {switch + height} Q {center + 24} 614 {refund_x + outcome_width / 2} 635 V {outcome}", MINT, width=2)

    c.box(left, case, width, height, "ext", "Customer case", ts=26)
    c.box(left, classify, width, height, "ai", "Classify intent (AI only)", ts=26)
    c.box(left, facts, width, height, "worker", "Check billing records", ts=26)
    c.box(left, policy, width, height, "policy", "Decide with Business Rule", ts=26)
    c.box(left, switch, width, height, "orkes", "Switch on decision", ts=26)
    c.box(right, facts, stripe_width, height, "ext", "Stripe sandbox", ts=20)
    c.box(review_x, outcome, outcome_width, height, "ext", "Return decision", ts=21)
    c.box(refund_x, outcome, outcome_width, height, "money", "Refund step", ts=21)
    c.text(438, 634, "APPROVE_REFUND", 16, MINT, "700")
    return c.svg()


def hero() -> str:
    """Wide workflow overview."""
    steps = [
        ("Read ticket", LAVENDER, INK, ""),
        ("Check Stripe", CYAN, INK, ""),
        ("Decision", MINT, INK, ""),
        ("Action", NAVY, PAPER, f' stroke="{MINT}" stroke-width="2"'),
    ]
    arrows = "".join(f'<path d="M{x} 307h30"/>' for x in (228, 436, 644))
    boxes = []
    for i, (label, fill, text_fill, stroke) in enumerate(steps):
        x = 56 + i * 208
        boxes.append(
            f'      <rect x="{x}" y="260" width="164" height="94" rx="13" fill="{fill}"{stroke}/>'
            f'<text x="{x + 82}" y="307" fill="{text_fill}">{esc(label)}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="471" viewBox="0 0 900 471" role="img" aria-labelledby="title description">
  <title id="title">From ticket to decision</title>
  <desc id="description">An Orkes Conductor billing workflow: read the ticket, check Stripe, decide, then act.</desc>
  <defs>
    <linearGradient id="background" x2="1" y2="1"><stop stop-color="{INK}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M1 1l7 4-7 4" fill="none" stroke="{SLATE}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker>
  </defs>
  <rect width="900" height="471" fill="url(#background)"/>
  <g font-family="{FONT}">
    <text x="450" y="143" fill="{PAPER}" font-size="51" font-weight="750" text-anchor="middle">From ticket to decision</text>
    <text x="450" y="191" fill="{SILVER}" font-size="24" text-anchor="middle">Billing support in Orkes Conductor</text>
    <g stroke="{SLATE}" stroke-width="2" marker-end="url(#arrow)">{arrows}</g>
    <g font-size="24" font-weight="650" text-anchor="middle" dominant-baseline="central">
{chr(10).join(boxes)}
    </g>
  </g>
</svg>
'''


def upgrade_decision() -> str:
    c = Canvas(892, 176)
    c.path("M 236 88 H 277", width=2)
    c.path("M 603 88 H 644", width=2)
    c.box(24, 33, 212, 110, "ext", "“Charged twice”", ts=23)
    c.box(277, 33, 326, 110, "worker", "Stripe: prorated upgrade", ["No duplicate payment"], ts=22, ls=18, line_gap=27)
    c.box(644, 33, 224, 110, "policy", "R09", ["Explain charge"], ts=24, ls=19, line_gap=25)
    return c.svg()


if __name__ == "__main__":
    for name, fn in [("architecture.svg", body), ("architecture-hero.svg", hero),
                     ("upgrade-proration-decision.svg", upgrade_decision)]:
        (HERE / name).write_text(fn())
        print(f"wrote {HERE / name}")
