"""The charts of the write-up, in HTML and CSS like the charts of the browser report.

Every chart is a list of rows: a label, the marks on a scale from 0 to 100%, and the value as text, so a screen reader
reads each row and the chart prints sharp. The table below a chart is made from the same rows, and every mark and cell
carries its value in data-value, so a test can check that the chart and the table show the same numbers.
"""

from html import escape
from html.parser import HTMLParser

from markupsafe import Markup


def _position(value, top):
    return f"{max(0.0, min(1.0, value / top)) * 100:.2f}%"


def _value(value):
    return f"{value:.6f}" if isinstance(value, float) else str(value)


def _grid(ticks):
    """The distance between the vertical lines of the grid, which fall on the ticks."""
    return f' style="--step:{100 / (len(ticks) - 1):.4f}%"'


def axis(ticks, top, label):
    """The scale above the rows, such as 0%, 25%, 50%, 75%, and 100%."""
    marks = "".join(f'<span style="left:{_position(value, top)}">{escape(text)}</span>' for value, text in ticks)
    return (f'<li class="axis" aria-hidden="true"><span class="label">{escape(label)}</span>'
            f'<span class="ticks">{marks}</span><span class="value"></span></li>')


def dots(rows, top, ticks, axis_label):
    """A point for each row with its 95% interval. Each row is (label, value, low, high, text)."""
    lines = []
    for label, value, low, high, text in rows:
        interval = ""
        if low is not None:
            interval = (f'<span class="range" style="left:{_position(low, top)};'
                        f'width:calc({_position(high, top)} - {_position(low, top)})" '
                        f'data-value="{_value(low)}|{_value(high)}"></span>')
        lines.append(f'<li><span class="label">{escape(label)}</span><span class="track">{interval}'
                     f'<span class="point" style="left:{_position(value, top)}" data-value="{_value(value)}"></span>'
                     f'</span><span class="value">{text}</span></li>')
    return Markup(f'<ul class="hchart"{_grid(ticks)}>{axis(ticks, top, axis_label)}{"".join(lines)}</ul>')


def dumbbells(rows, top, ticks, axis_label):
    """Two points for each row, before and after, joined by a line. Each row is (label, before, after, text)."""
    lines = []
    for label, before, after, text in rows:
        low, high = sorted((before, after))
        lines.append(f'<li><span class="label">{escape(label)}</span><span class="track">'
                     f'<span class="link" style="left:{_position(low, top)};'
                     f'width:calc({_position(high, top)} - {_position(low, top)})"></span>'
                     f'<span class="point before" style="left:{_position(before, top)}" data-value="{_value(before)}"></span>'
                     f'<span class="point" style="left:{_position(after, top)}" data-value="{_value(after)}"></span>'
                     f'</span><span class="value">{text}</span></li>')
    return Markup(f'<ul class="hchart"{_grid(ticks)}>{axis(ticks, top, axis_label)}{"".join(lines)}</ul>')


def bars(rows, top, ticks, axis_label):
    """A bar for each row. Each row is (label, value, text), and a value of None draws no bar."""
    lines = []
    for label, value, text in rows:
        bar = "" if value is None else (f'<span class="fill" style="width:{_position(value, top)}" '
                                        f'data-value="{_value(value)}"></span>')
        lines.append(f'<li><span class="label">{escape(label)}</span><span class="track">{bar}</span>'
                     f'<span class="value">{text}</span></li>')
    return Markup(f'<ul class="hchart bars"{_grid(ticks)}>{axis(ticks, top, axis_label)}{"".join(lines)}</ul>')


def legend(items):
    """Keys for the marks, each (class, text)."""
    keys = "".join(f'<li><span class="key {css}" aria-hidden="true"></span>{escape(text)}</li>' for css, text in items)
    return Markup(f'<ul class="legend">{keys}</ul>')


def data_table(head, rows, summary):
    """The numbers behind a chart. Each row is a list of (text, value) cells, and value goes into data-value."""
    numeric = ' class="num"'
    cells = "".join(f'<th scope="col"{numeric if i else ""}>{escape(h)}</th>' for i, h in enumerate(head))
    body = []
    for first, *rest in rows:
        line = f'<tr><th scope="row">{escape(first)}</th>'
        for text, value in rest:
            data = "" if value is None else f' data-value="{_value(value)}"'
            line += f'<td class="num"{data}>{text}</td>'
        body.append(line + "</tr>")
    return Markup(f'<details class="figure-data"><summary>{escape(summary)}</summary>'
                  f'<div class="scroll" tabindex="0" role="region" aria-label="{escape(summary)}">'
                  f'<table><thead><tr>{cells}</tr></thead><tbody>{"".join(body)}</tbody></table></div></details>')


class _Figures(HTMLParser):
    """Reads the rows of every chart and of the table below it, with the values in data-value."""

    def __init__(self):
        super().__init__()
        self.figures, self.figure, self.part, self.row, self.label, self.name = {}, None, None, None, None, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if tag == "figure" and "data-figure" in attrs:
            self.figure = self.figures.setdefault(attrs["data-figure"], {"chart": {}, "table": {}})
        elif self.figure is None:
            return
        elif tag == "ul" and "hchart" in classes:
            self.part = "chart"
        elif tag == "table":
            self.part = "table"
        elif self.part == "chart" and tag == "li" and "axis" not in classes:
            self.row = []
        elif self.part == "table" and tag == "tr":
            self.row = []
        elif self.row is not None and ((self.part == "chart" and "label" in classes)
                                       or (self.part == "table" and tag == "th")):
            self.label = ""
        if self.row is not None and "data-value" in attrs:
            self.row.extend(attrs["data-value"].split("|"))

    def handle_data(self, data):
        if self.label is not None:
            self.label += data

    def handle_endtag(self, tag):
        if self.label is not None and tag in ("span", "th"):
            self.name, self.label = self.label.strip(), None
        elif self.row is not None and tag in ("li", "tr"):
            if self.row or self.part == "chart":
                self.figure[self.part][self.name] = self.row
            self.row = None
        elif tag in ("ul", "table"):
            self.part = None
        elif tag == "figure":
            self.figure = None


def check_figures(html):
    """Every value that a chart draws is in the same row of the table below it."""
    reader = _Figures()
    reader.feed(html)
    for name, figure in reader.figures.items():
        if not figure["chart"]:
            raise ValueError(f"Figure {name} draws no rows")
        for label, values in figure["chart"].items():
            table = figure["table"].get(label)
            if table is None:
                raise ValueError(f"Figure {name} draws {label}, but its table has no such row")
            missing = [value for value in values if value not in table]
            if missing:
                raise ValueError(f"Figure {name} draws {missing} for {label}, but its table shows {table}")
    return sorted(reader.figures)
