#!/usr/bin/env python3
import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


@dataclass
class ClassRecord:
    class_name: str
    students: int
    total_donation: float


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate class-wise donation SVG chart (no deps)")
    parser.add_argument(
        "--input",
        default=str(Path("/workspace/data/class_donations.csv")),
        help="Path to input CSV with columns: class, students, donation_per_student or total_donation",
    )
    parser.add_argument(
        "--output",
        default=str(Path("/workspace/output/class_donations.svg")),
        help="Path to output SVG file",
    )
    parser.add_argument(
        "--currency",
        default="$",
        help="Currency symbol to display for donations (default: $). Use empty string to omit.",
    )
    return parser.parse_args()


def read_csv_compute_totals(csv_path: Path) -> List[ClassRecord]:
    records: List[ClassRecord] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        # Normalize keys to lowercase once
        field_map: Dict[str, str] = {name: name.lower().strip() for name in reader.fieldnames or []}
        rows: List[Dict[str, str]] = []
        for row in reader:
            normalized = {field_map.get(k, k).lower().strip(): (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
            rows.append(normalized)

    for row in rows:
        if "class" not in row:
            raise ValueError("CSV must contain a 'class' column")
        if "students" not in row:
            raise ValueError("CSV must contain a 'students' column")

        class_name = row["class"]
        try:
            students = int(float(row.get("students", "0") or 0))
        except ValueError:
            students = 0

        # Determine total donation
        total_donation = None
        for key in [
            "total_donation",
            "donation",
            "donations",
            "amount",
            "total",
            "sum_donation",
        ]:
            if key in row and row[key] not in (None, ""):
                try:
                    total_donation = float(row[key])
                except ValueError:
                    total_donation = 0.0
                break

        if total_donation is None:
            dps_str = row.get("donation_per_student")
            if dps_str is not None and dps_str != "":
                try:
                    total_donation = students * float(dps_str)
                except ValueError:
                    total_donation = 0.0
            else:
                total_donation = 0.0

        records.append(ClassRecord(class_name=class_name, students=students, total_donation=total_donation))

    return records


def format_currency(value: float, currency: str) -> str:
    if currency:
        return f"{currency}{value:,.0f}" if value >= 1000 else f"{currency}{value:,.2f}"
    return f"{value:,.0f}" if value >= 1000 else f"{value:,.2f}"


def compute_layout(num_bars: int, width: int, height: int) -> Dict[str, int]:
    margins = {
        "left": 110,
        "right": 30,
        "top": 80,
        "bottom": 120,
    }
    chart_w = width - margins["left"] - margins["right"]
    chart_h = height - margins["top"] - margins["bottom"]

    if num_bars <= 0:
        raise ValueError("No data to render")

    min_bar_w = 22
    gap = max(8, int(chart_w * 0.01))
    bar_w = max(min_bar_w, int((chart_w - gap * (num_bars - 1)) / num_bars))

    # Recompute gaps to center bars nicely
    total_bars_w = num_bars * bar_w
    remaining_w = max(0, chart_w - total_bars_w)
    if num_bars > 1:
        gap = remaining_w // (num_bars - 1)
    else:
        gap = 0

    return {
        **margins,
        "chart_w": chart_w,
        "chart_h": chart_h,
        "bar_w": bar_w,
        "gap": gap,
    }


def build_svg(records: List[ClassRecord], out_path: Path, currency: str) -> None:
    # Sort by total_donation desc
    sorted_records = sorted(records, key=lambda r: r.total_donation, reverse=True)
    max_value = max((r.total_donation for r in sorted_records), default=0.0)

    width, height = 1100, 680
    layout = compute_layout(len(sorted_records), width, height)

    # Y scale
    max_value = max_value if max_value > 0 else 1.0
    def y_scale(v: float) -> float:
        return (v / max_value) * layout["chart_h"]

    # Tick marks (5 steps)
    ticks: List[Tuple[float, str]] = []
    steps = 5
    for i in range(steps + 1):
        val = max_value * i / steps
        ticks.append((val, format_currency(val, currency)))

    base_color = "#4D96FF"
    highlight_color = "#FF6B6B"

    # Start SVG
    parts: List[str] = []
    parts.append(f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}'>")
    parts.append("<defs>\n  <style>\n    .title{font: 700 22px Inter,Arial,sans-serif; fill:#111827;}\n    .subtitle{font: 500 14px Inter,Arial,sans-serif; fill:#374151;}\n    .axis{stroke:#9CA3AF; stroke-width:1;}\n    .grid{stroke:#E5E7EB; stroke-width:1;}\n    .label{font: 600 12px Inter,Arial,sans-serif; fill:#111827;}\n    .tick{font: 12px Inter,Arial,sans-serif; fill:#374151;}\n    .xlabel{font: 600 12px Inter,Arial,sans-serif; fill:#111827;}\n    .ylabel{font: 600 12px Inter,Arial,sans-serif; fill:#111827;}\n  </style>\n</defs>")

    # Title and subtitle
    top_class = sorted_records[0].class_name if sorted_records else "N/A"
    top_value = sorted_records[0].total_donation if sorted_records else 0.0
    parts.append(f"<text x='{layout['left']}' y='34' class='title'>Class-wise Total Donation</text>")
    parts.append(
        f"<text x='{layout['left']}' y='58' class='subtitle'>Top: {top_class} – {format_currency(top_value, currency)}</text>"
    )

    # Axes origin
    origin_x = layout["left"]
    origin_y = layout["top"] + layout["chart_h"]

    # Grid and Y ticks
    for val, label in ticks:
        y = origin_y - y_scale(val)
        parts.append(f"<line x1='{origin_x}' y1='{y:.2f}' x2='{origin_x + layout['chart_w']}' y2='{y:.2f}' class='grid' />")
        parts.append(f"<text x='{origin_x - 10}' y='{y + 4:.2f}' class='tick' text-anchor='end'>{label}</text>")

    # Axes lines
    parts.append(f"<line x1='{origin_x}' y1='{origin_y}' x2='{origin_x + layout['chart_w']}' y2='{origin_y}' class='axis' />")
    parts.append(f"<line x1='{origin_x}' y1='{origin_y}' x2='{origin_x}' y2='{layout['top']}' class='axis' />")

    # Bars
    x = origin_x
    for idx, rec in enumerate(sorted_records):
        bar_h = y_scale(rec.total_donation)
        y = origin_y - bar_h
        color = highlight_color if idx == 0 else base_color
        parts.append(
            f"<rect x='{x:.2f}' y='{y:.2f}' width='{layout['bar_w']}' height='{bar_h:.2f}' fill='{color}' stroke='#1F2937' />"
        )
        # Value label
        value_label = format_currency(rec.total_donation, currency)
        parts.append(
            f"<text x='{x + layout['bar_w']/2:.2f}' y='{y - 6:.2f}' class='label' text-anchor='middle'>{value_label}</text>"
        )
        # X label (rotate if many)
        label_x = x + layout['bar_w'] / 2
        label_y = origin_y + 16
        label_text = rec.class_name
        if len(sorted_records) > 8:
            parts.append(
                f"<g transform='translate({label_x:.2f},{label_y + 60:.2f}) rotate(-30)'>"
                f"<text class='tick' text-anchor='end'>{label_text}</text>"
                f"</g>"
            )
        else:
            parts.append(f"<text x='{label_x:.2f}' y='{label_y + 40:.2f}' class='tick' text-anchor='middle'>{label_text}</text>")

        x += layout["bar_w"] + layout["gap"]

    # Axis labels
    parts.append(f"<text x='{origin_x + layout['chart_w']/2:.2f}' y='{height - 18}' class='xlabel' text-anchor='middle'>Class</text>")
    parts.append(
        f"<g transform='translate({layout['left'] - 70},{layout['top'] + layout['chart_h']/2}) rotate(-90)'>"
        f"<text class='ylabel' text-anchor='middle'>Total Donation{' (' + currency + ')' if currency else ''}</text>"
        f"</g>"
    )

    parts.append("</svg>")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(parts), encoding="utf-8")

    print(f"Saved SVG chart to: {out_path}")
    print(f"Top class: {top_class} -> {format_currency(top_value, currency)}")


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    records = read_csv_compute_totals(input_path)
    build_svg(records, output_path, currency=args.currency)


if __name__ == "__main__":
    main()
