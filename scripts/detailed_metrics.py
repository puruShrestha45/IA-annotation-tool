import json
import os
from collections import defaultdict

DATA_FILE = "data/processed_valid_interviews.json"


def calculate_detailed_metrics(data_path):
    if not os.path.exists(data_path):
        print(f"Error: {data_path} not found.")
        return

    with open(data_path, "r") as f:
        interviews = json.load(f)

    metrics = {
        "overall": {"correct": 0, "total": 0},
        "by_class": defaultdict(lambda: {"correct": 0, "total": 0}),
        "by_class_location": defaultdict(
            lambda: defaultdict(lambda: {"correct": 0, "total": 0})
        ),
    }

    verified_count = 0
    skipped_count = 0

    for interview in interviews:
        meta = interview.get("metadata", {})
        if meta.get("skipped", False):
            skipped_count += 1
            continue
        if not meta.get("verified", False):
            continue

        verified_count += 1
        location = meta.get("candidate_location", "Unknown")
        conversation = interview.get("conversation", [])

        interview_ended = False

        for msg in conversation:
            if msg.get("role") == "system":
                if interview_ended:
                    continue

                # Extract ground truth and prediction
                p = msg.get("output", ["N/A", -1, False])
                g = msg.get("ground_truth", p)

                label = str(g[0])

                # Accuracy calculation
                is_correct = (
                    (p[0] == g[0])
                    and (int(p[1]) == int(g[1]))
                    and (bool(p[2]) == bool(g[2]))
                )

                if (
                    p[0] != "Interview End"
                    and g[0] == "Interview End"
                    and not is_correct
                ):
                    print(meta["interviewee_name"], p[0])

                # Update metrics
                metrics["overall"]["total"] += 1
                metrics["by_class"][label]["total"] += 1
                metrics["by_class_location"][label][location]["total"] += 1

                if is_correct:
                    metrics["overall"]["correct"] += 1
                    metrics["by_class"][label]["correct"] += 1
                    metrics["by_class_location"][label][location]["correct"] += 1

                # Check for Interview End signal in ground truth
                if label == "Interview End":
                    interview_ended = True

    # Output Results
    print("=" * 60)
    print(f"DETAILED ACCURACY METRICS")
    print("=" * 60)
    # print(f"Total Interviews:  {len(interviews)}")
    print(f"Total Interviews:  {verified_count}")
    # print(f"Verified & Not Skipped: {verified_count}")
    # print(f"Skipped (Excluded):     {skipped_count}")
    print("-" * 60)

    overall_acc = (
        (metrics["overall"]["correct"] / metrics["overall"]["total"] * 100)
        if metrics["overall"]["total"] > 0
        else 0
    )
    print(
        f"OVERALL ACCURACY: {overall_acc:.2f}% ({metrics['overall']['correct']}/{metrics['overall']['total']})"
    )
    print("-" * 60)

    print("\nCLASS-WISE ACCURACY:")
    for label, stats in sorted(metrics["by_class"].items()):
        acc = (stats["correct"] / stats["total"] * 100) if stats["total"] > 0 else 0
        print(
            f"  {label:<15}: {acc:>6.2f}% ({stats['correct']:>4}/{stats['total']:>4})"
        )

        # Location breakdown for this class
        locations = metrics["by_class_location"][label]
        for loc, l_stats in sorted(locations.items()):
            l_acc = (
                (l_stats["correct"] / l_stats["total"] * 100)
                if l_stats["total"] > 0
                else 0
            )
            print(
                f"    - {loc:<10}: {l_acc:>6.2f}% ({l_stats['correct']:>4}/{l_stats['total']:>4})"
            )

    print("=" * 60)


if __name__ == "__main__":
    calculate_detailed_metrics(DATA_FILE)
