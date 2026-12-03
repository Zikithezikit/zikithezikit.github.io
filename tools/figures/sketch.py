"""Hand-drawn diagrams, as draw.io files exported to PNG.

    from sketch import Sketch
    s = Sketch()
    a = s.box(40, 80, 200, 60, "<b>Prover</b><br><small>knows x = 7</small>", "main")
    b = s.box(600, 80, 200, 60, "<b>Verifier</b>")
    s.arrow(a, b)                                  # straight, so a and b must be in one row
    s.save(HERE / "moves.drawio", OUT / "moves.png", alt="...", caption="...")

The .drawio file is the source. Open it in draw.io to change a drawing by hand, then run
    python3 tools/figures/sketch.py <file.drawio> <out.png>
to export it again. Running the post's make_figures.py rewrites the .drawio from the script.

Style: flat fills, 2px outlines, sketch strokes, the Architects Daughter font, one colour per role.
Arrows are horizontal or vertical only. Line up the two boxes, or use elbow().
"""
import os
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

FONT = "Architects Daughter"
FONT_HE = "Playpen Sans Hebrew"
SK = "sketch=1;curveFitting=1;jiggle=2;"
INK = "#2B2B2B"
ARROW = "#4D4D4D"
ROLES = {  # fill, stroke, font
    "neutral": ("#F2F2F2", "#6B6B6B", "#2B2B2B"),
    "main": ("#E6F2FC", "#3A78AC", "#17324A"),
    "data": ("#EEF8EA", "#5A9B4A", "#1F3F17"),
    "fail": ("#FDEAE8", "#B8473D", "#5A1A14"),
    "amber": ("#FFF7DC", "#C4972F", "#4A3606"),
    "note": ("#FFF2A8", "#B5A33A", "#4A4210"),
}
COLORS = {"ink": INK, "arrow": ARROW, "blue": "#3A78AC", "green": "#3F7A30", "red": "#B8473D",
          "amber": "#8A6A14", "muted": "#6B6B6B"}
SIDES = {"right": (1, None, 0, None), "left": (0, None, 1, None), "down": (None, 1, None, 0), "up": (None, 0, None, 1)}


def _font(name):
    return f"fontFamily={name};fontSource=https%3A%2F%2Ffonts.googleapis.com%2Fcss%3Ffamily%3D{name.replace(' ', '%2B')};"


class Sketch:
    def __init__(self, font=FONT):
        self.cells, self.n, self.f = [], 0, _font(font)

    def _cell(self, value, style, x, y, w, h):
        self.n += 1
        cid = f"c{self.n}"
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(value)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" as="geometry"/></mxCell>')
        return cid

    def box(self, x, y, w, h, label, role="neutral", size=16, dashed=False):
        fill, stroke, font = ROLES[role]
        return self._cell(label, f"rounded=1;arcSize=12;whiteSpace=wrap;html=1;{self.f}{SK}fillStyle=solid;"
                          f"fontSize={size};fontColor={font};fillColor={fill};strokeColor={stroke};strokeWidth=2;"
                          f"{'dashed=1;' if dashed else ''}", x, y, w, h)

    def note(self, x, y, w, h, label, size=14):
        fill, stroke, font = ROLES["note"]
        return self._cell(label, f"shape=note;size=14;whiteSpace=wrap;html=1;backgroundOutline=1;darkOpacity=0;{self.f}{SK}"
                          f"fillStyle=solid;fontSize={size};fontColor={font};fillColor={fill};strokeColor={stroke};"
                          f"strokeWidth=2;align=left;spacingLeft=8;spacingRight=8;", x, y, w, h)

    def text(self, x, y, w, h, label, size=14, color="ink", bold=False, align="center"):
        return self._cell(label, f"text;html=1;whiteSpace=wrap;{self.f}fontSize={size};fontColor={COLORS.get(color, color)};"
                          f"fontStyle={1 if bold else 0};align={align};verticalAlign=middle;strokeColor=none;fillColor=none;",
                          x, y, w, h)

    def _edge(self, a, b, style, ex, ey, nx, ny):
        self.n += 1
        self.cells.append(
            f'<mxCell id="c{self.n}" value="" style="{style}exitX={ex:g};exitY={ey:g};exitDx=0;exitDy=0;'
            f'entryX={nx:g};entryY={ny:g};entryDx=0;entryDy=0;" edge="1" source="{a}" target="{b}" parent="1">'
            f'<mxGeometry relative="1" as="geometry"/></mxCell>')

    def arrow(self, a, b, side="right", at=0.5, color="arrow", dashed=False, width=2, head="block"):
        """Straight arrow from a to b. side is where b lies; at is the position along that side (0..1)."""
        ex, ey, nx, ny = (at if v is None else v for v in SIDES[side])
        fill = "endFill=1;" if head == "block" else "endSize=8;"
        self._edge(a, b, f"edgeStyle=none;shape=connector;rounded=1;{SK}orthogonalLoop=1;jettySize=auto;html=1;"
                         f"endArrow={head};{fill}strokeWidth={width};strokeColor={COLORS.get(color, color)};"
                         f"{'dashed=1;' if dashed else ''}", ex, ey, nx, ny)

    def elbow(self, a, b, exit=(0.5, 1), entry=(0.5, 0), color="arrow", dashed=False, width=2):
        """Right-angle arrow for boxes that are not lined up."""
        self._edge(a, b, f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;{SK}strokeColor={COLORS.get(color, color)};"
                         f"strokeWidth={width};endArrow=block;endFill=1;orthogonalLoop=1;jettySize=auto;"
                         f"{'dashed=1;' if dashed else ''}", exit[0], exit[1], entry[0], entry[1])

    def line(self, x1, y1, x2, y2, color="arrow", width=2, head="none", dashed=False):
        """Free line between two points (an arrow with head="block"). Keep it horizontal or vertical."""
        self.n += 1
        self.cells.append(
            f'<mxCell id="c{self.n}" value="" style="edgeStyle=none;html=1;{SK}endArrow={head};endFill=1;'
            f'strokeWidth={width};strokeColor={COLORS.get(color, color)};{"dashed=1;" if dashed else ""}" '
            f'edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{x1:g}" y="{y1:g}" as="sourcePoint"/>'
            f'<mxPoint x="{x2:g}" y="{y2:g}" as="targetPoint"/></mxGeometry></mxCell>')

    def xml(self):
        return ('<mxfile><diagram name="Page-1"><mxGraphModel adaptiveColors="none" background="#FFFFFF" grid="0" '
                'page="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                + "".join(self.cells) + "</root></mxGraphModel></diagram></mxfile>")

    def save(self, drawio_path, png_path, alt=None, caption=None):
        drawio_path = Path(drawio_path)
        drawio_path.write_text(self.xml(), encoding="utf-8")
        return export(drawio_path, png_path, alt=alt, caption=caption)


def export(drawio_path, png_path, alt=None, caption=None):
    """Export a .drawio file to PNG at 2x with the draw.io desktop app, and print the markdown line for the post."""
    from PIL import Image

    exe = shutil.which("drawio") or shutil.which("draw.io")
    if not exe:
        sys.exit("draw.io is not installed. Open the .drawio file in draw.io and export a PNG by hand.")
    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("DISPLAY", ":0")  # the export needs a display, even though it opens no window
    env.setdefault("XAUTHORITY", str(Path.home() / ".Xauthority"))
    run = subprocess.run([exe, "-x", "-f", "png", "-b", "16", "-s", "2", "-o", str(png_path), str(drawio_path)],
                         env=env, capture_output=True, text=True, timeout=180)
    if run.returncode or not png_path.exists():
        sys.exit(f"draw.io export failed for {drawio_path}:\n{run.stderr[-600:]}")
    im = Image.open(png_path).convert("RGB")
    im.save(png_path, optimize=True)
    w, h = im.size
    print(f'![{alt or "ALT TEXT: say what it shows"}]({png_path.name}){{: w="{w}" h="{h}" .shadow }}')
    print(f"_{caption or 'Caption: what it shows or where it is from.'}_\n")
    return w, h


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    export(args[0], args[1])
