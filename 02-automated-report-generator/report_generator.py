import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages


def load_data(path):
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".xlsx", ".xlsm"}:
        return pd.read_excel(path)
    raise ValueError("Input must be a CSV or XLSX file.")


def main():
    parser = argparse.ArgumentParser(description="Generate a PDF data report")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    data = load_data(args.input)
    if data.empty:
        parser.error("Input has no data rows.")

    numeric = data.select_dtypes(include="number")
    lines = [
        f"Source: {args.input.name}",
        f"Rows: {len(data)}",
        f"Columns: {len(data.columns)}",
        "",
        "Columns:",
        *[f"  {column}: {data[column].dtype}" for column in data.columns],
    ]

    if not numeric.empty:
        lines.extend(["", "Numeric summary:"])
        for column in numeric.columns:
            values = numeric[column].dropna()
            if not values.empty:
                lines.append(
                    f"  {column}: min={values.min():.2f}, "
                    f"mean={values.mean():.2f}, max={values.max():.2f}"
                )

    args.output.parent.mkdir(parents=True, exist_ok=True)

    with PdfPages(args.output) as pdf:
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        ax.axis("off")
        ax.text(
            0.05, 0.95, "\n".join(lines),
            transform=ax.transAxes, va="top", fontsize=10,
            family="monospace",
        )
        pdf.savefig(fig)
        plt.close(fig)

        if not numeric.empty:
            for column in numeric.columns[:10]:
                values = numeric[column].dropna()
                if values.empty:
                    continue
                fig, ax = plt.subplots(figsize=(8, 5))
                ax.hist(values, bins=min(20, max(1, len(values))))
                ax.set_title(f"Distribution: {column}")
                ax.set_xlabel(column)
                ax.set_ylabel("Frequency")
                pdf.savefig(fig)
                plt.close(fig)

    print(f"Report saved to {args.output}")


if __name__ == "__main__":
    main()
