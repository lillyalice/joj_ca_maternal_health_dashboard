
"""Build Community Insights aggregate statistics for review.

Raw survey records remain local.
Only approved aggregate statistics should be published.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from community_insights.data import (
    load_surveys,
    count_by_year,
    feedback_completion,
)

CHARACTERISTICS = {
    "Gender": "Gender",
    "Age": "Age",
    "Maternal stage or support role":
        "Please indicate your current maternal stage or support role.",
    "Workshop session topic": "Session Topic",
}


def build_aggregates():

    df = load_surveys(ROOT / "private_data")

    periods = {
        "Both years": df,
        "Year 1": df[df["Year"] == "Year 1"],
        "Year 2": df[df["Year"] == "Year 2"],
    }

    result = {
        "schema_version": 2,
        "release_status": "pending_review",
        "survey_counts": count_by_year(df).to_dict(
            orient="records"
        ),
        "periods": {},
    }

    for period, subset in periods.items():

        period_data = {
            "survey_records": len(subset),
            "feedback_completion": feedback_completion(
                subset
            ).to_dict(orient="records"),
            "characteristics": {},
        }

        for label, column in CHARACTERISTICS.items():

            values = (
                subset[column]
                .fillna("Not provided")
                .astype(str)
                .str.strip()
                .replace("", "Not provided")
            )

            counts = values.value_counts()

            records = [
                {
                    "Category": str(category),
                    "Survey records": int(count),
                }
                for category, count in counts.items()
            ]

            period_data["characteristics"][label] = {
                "status": "pending_review",
                "records": records,
            }

        result["periods"][period] = period_data

    output = ROOT / "private_data" / "aggregates_review.json"

    output.write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("Aggregate generation successful.")
    print(f"Total survey records: {len(df)}")
    print(f"Review file: {output.relative_to(ROOT)}")

    for period, info in result["periods"].items():

        print(f"\n--- {period} ---")
        print("Survey records:", info["survey_records"])
        print(
            "Feedback summary rows:",
            len(info["feedback_completion"])
        )

        for name, details in info["characteristics"].items():

            print(
                f"{name}: "
                f"{len(details['records'])} categories"
            )

    print("\nNo individual survey rows exported.")
    print("Category labels and small counts require review.")
    print("Review file remains private.")


if __name__ == "__main__":
    build_aggregates()
