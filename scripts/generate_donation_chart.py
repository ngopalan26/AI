#!/usr/bin/env python3
import argparse
from pathlib import Path
from typing import List

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a class-wise donation bar chart from CSV"
    )
    parser.add_argument(
        "--input",
        default=str(Path("/workspace/data/class_donations.csv")),
        help="Path to input CSV with columns: class, students, donation_per_student or total_donation",
    )
    parser.add_argument(
        "--output",
        default=str(Path("/workspace/output/class_donations.png")),
        help="Path to output PNG image",
    )
    parser.add_argument(
        "--metric",
        choices=["total_donation", "students"],
        default="total_donation",
        help="Which metric to chart (defaults to total_donation if available)",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="Custom chart title (optional)",
    )
    parser.add_argument(
        "--currency",
        default="$",
        help="Currency symbol to display for donations (default: $). Use empty string to omit.",
    )
    return parser.parse_args()


def load_and_prepare(input_path: Path) -> pd.DataFrame:
    df = pd.read_csv(input_path)

    # Normalize column names
    df.columns = [c.strip().lower() for c in df.columns]

    # Validate required columns
    if "class" not in df.columns:
        raise ValueError("CSV must contain a 'class' column")
    if "students" not in df.columns:
        raise ValueError("CSV must contain a 'students' column")

    # Try to establish total_donation
    if "total_donation" not in df.columns:
        # Common synonyms
        for alt in ["donation", "donations", "amount", "total", "sum_donation"]:
            if alt in df.columns:
                df.rename(columns={alt: "total_donation"}, inplace=True)
                break

    # If we have donation_per_student, compute total
    if "total_donation" not in df.columns and "donation_per_student" in df.columns:
        df["total_donation"] = df["students"].astype(float) * df["donation_per_student"].astype(float)

    # Coerce types
    df["students"] = pd.to_numeric(df["students"], errors="coerce").fillna(0).astype(int)
    if "total_donation" in df.columns:
        df["total_donation"] = pd.to_numeric(df["total_donation"], errors="coerce").fillna(0.0)

    return df


def pick_metric(df: pd.DataFrame, preferred_metric: str) -> str:
    if preferred_metric == "total_donation" and "total_donation" in df.columns:
        return "total_donation"
    if preferred_metric == "students":
        return "students"
    # Fallback: if total_donation exists, use it; else students
    return "total_donation" if "total_donation" in df.columns else "students"


def format_value(v: float, metric: str, currency: str) -> str:
    if metric == "students":
        return f"{int(round(v))}"
    # total_donation
    if currency:
        return f"{currency}{v:,.0f}" if v >= 1000 else f"{currency}{v:,.2f}"
    return f"{v:,.0f}" if v >= 1000 else f"{v:,.2f}"


def generate_chart(df: pd.DataFrame, output_path: Path, metric: str, title: str | None, currency: str) -> None:
    selected_metric = pick_metric(df, metric)

    # Sort descending for clearer ranking view
    df_sorted = df.sort_values(selected_metric, ascending=False).reset_index(drop=True)

    # Highlight the maximum bar
    max_value = df_sorted[selected_metric].max()
    max_idx = int(df_sorted[selected_metric].idxmax())

    base_color = "#4D96FF"
    highlight_color = "#FF6B6B"
    colors: List[str] = [highlight_color if i == max_idx else base_color for i in range(len(df_sorted))]

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(12, 7), dpi=150)

    bars = ax.bar(df_sorted["class"], df_sorted[selected_metric], color=colors, edgecolor="#1F2937")

    # Labels and title
    y_label = "Students" if selected_metric == "students" else ("Total Donation" if not currency else f"Total Donation ({currency})")
    ax.set_ylabel(y_label)
    ax.set_xlabel("Class")

    final_title = title or ("Class-wise Total Donation" if selected_metric != "students" else "Class-wise Students Count")
    top_class = str(df_sorted.loc[max_idx, "class"])
    top_val = df_sorted.loc[max_idx, selected_metric]
    subtitle = f"Top: {top_class} – {format_value(top_val, selected_metric, currency)}"
    ax.set_title(f"{final_title}\n{subtitle}")

    # Rotate x labels if many classes
    if len(df_sorted) > 8:
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")

    # Add value labels above bars
    for rect, v in zip(bars, df_sorted[selected_metric].tolist()):
        height = rect.get_height()
        ax.annotate(
            format_value(v, selected_metric, currency),
            xy=(rect.get_x() + rect.get_width() / 2, height),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
            color="#111827",
        )

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)

    # Print a brief summary to stdout
    print(f"Saved chart to: {output_path}")
    print(f"Metric: {selected_metric}")
    print(f"Top class: {top_class} -> {format_value(top_val, selected_metric, currency)}")


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    df = load_and_prepare(input_path)
    generate_chart(df, output_path, metric=args.metric, title=args.title, currency=args.currency)


if __name__ == "__main__":
    main()
