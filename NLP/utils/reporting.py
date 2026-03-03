import csv
import io
from typing import Sequence


def build_csv_report(rows: Sequence[dict]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Rank",
            "Resume ID",
            "Filename",
            "Match Percentage",
            "Fit Probability",
            "Extracted Skills",
            "Matched Keywords",
        ]
    )
    for row in rows:
        writer.writerow(
            [
                row["rank"],
                row["resume_id"],
                row["filename"],
                row["match_percentage"],
                row["fit_probability"],
                ", ".join(row["skills"]),
                ", ".join(row["matched_keywords"]),
            ]
        )
    return output.getvalue()
