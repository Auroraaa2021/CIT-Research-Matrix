import json
from pathlib import Path

print(
    f"{'Threshold':<12}"
    f"{'Clusters':<12}"
    f"{'Singletons':<12}"
    f"{'Singleton %':<15}"
)

for path in sorted(
    Path("semantic_output").rglob("analysis_metadata.json")
):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    threshold = data["distance_threshold"]
    clusters = data["cluster_count"]
    singletons = data["singleton_clusters"]

    ratio = singletons / clusters * 100

    print(
        f"{threshold:<12.2f}"
        f"{clusters:<12}"
        f"{singletons:<12}"
        f"{ratio:<15.1f}"
    )