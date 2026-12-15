# Extracted from KoboldCpp v1.126.2 / byte-identical MIT llama.cpp SPEED-Bench.
# Only these two pure formatting functions are retained; no network or datasets.
from typing import Any

def fmt_value(value: Any, kind: str = "") -> str:
    if value is None:
        return "n/a"
    if kind == "int":
        return str(int(value))
    if kind == "rate":
        return f"{float(value):.4f}"
    if kind == "seconds":
        return f"{float(value):.3f}s"
    if kind == "speed":
        return f"{float(value):.2f}"
    if kind == "speedup":
        return f"{float(value):.2f}x"
    return str(value)


def print_rows(rows: list[dict[str, Any]], columns: list[tuple[str, str, str]]) -> None:
    rendered_rows = []
    for row in rows:
        rendered_rows.append([fmt_value(row.get(key), kind) for _, key, kind in columns])

    widths = [len(header) for header, _, _ in columns]
    for rendered in rendered_rows:
        for i, cell in enumerate(rendered):
            widths[i] = max(widths[i], len(cell))

    header = "  ".join(header.ljust(widths[i]) for i, (header, _, _) in enumerate(columns))
    print(header)
    print("  ".join("-" * width for width in widths))
    for rendered in rendered_rows:
        print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(rendered)))
