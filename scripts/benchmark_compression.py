"""Measure dashboard asset compression."""

import gzip
import json
from pathlib import Path
from fastapi.testclient import TestClient
from dashboard.run import app


def run():
    results = []

    with TestClient(app) as client:
        for asset in ("style.css", "live.js"):
            path = f"/dashboard/assets/{asset}"

            with client.stream(
                "GET", path,
                headers={"Accept-Encoding": "identity"}
            ) as response:
                response.raise_for_status()
                original = b"".join(response.iter_raw())

            with client.stream(
                "GET", path,
                headers={"Accept-Encoding": "gzip"}
            ) as response:
                response.raise_for_status()
                compressed = b"".join(response.iter_raw())
                headers = dict(response.headers)

            assert headers["content-encoding"] == "gzip"
            assert gzip.decompress(compressed) == original

            results.append({
                "asset": asset,
                "original_bytes": len(original),
                "compressed_bytes": len(compressed),
                "bytes_saved": len(original) - len(compressed),
                "reduction_percent": round(
                    (1 - len(compressed) / len(original)) * 100, 2
                ),
                "cache_control": headers["cache-control"],
                "content_equivalence": True
            })

    output = {
        "assets": results,
        "total_original_bytes": sum(
            r["original_bytes"] for r in results
        ),
        "total_compressed_bytes": sum(
            r["compressed_bytes"] for r in results
        )
    }

    output["total_reduction_percent"] = round(
        (1 - output["total_compressed_bytes"]
         / output["total_original_bytes"]) * 100, 2
    )

    print(json.dumps(output, indent=4))

    Path("docs/performance_compression_results.json").write_text(
        json.dumps(output, indent=4),
        encoding="utf-8"
    )


if __name__ == "__main__":
    run()
