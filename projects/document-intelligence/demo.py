"""Extract a reviewable span from a synthetic transcript and fixture labels."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def extract(case):
    chunks = case["chunks"]
    if any(chunk["start"] >= chunk["end"] for chunk in chunks):
        raise ValueError("Chunk start must precede its end")
    ordered = sorted(chunks, key=lambda chunk: (chunk["start"], chunk["end"]))
    confident = {
        index for index, chunk in enumerate(ordered)
        if chunk["label"] == "presentation" and chunk["confidence"] >= case["threshold"]
    }
    spans = []
    for index, chunk in enumerate(ordered):
        adjacent = index - 1 in confident or index + 1 in confident
        if index not in confident and not (chunk["label"] == "uncertain" and adjacent):
            continue
        start, end = chunk["start"], chunk["end"]
        if spans and start <= spans[-1][1]:
            spans[-1] = (spans[-1][0], max(end, spans[-1][1]))
        else:
            spans.append((start, end))

    passages = []
    for start, end in spans:
        segment_ids = set()
        text = []
        for segment in case["segments"]:
            if start <= segment["start"] < end and segment["id"] not in segment_ids:
                text.append(segment["text"])
                segment_ids.add(segment["id"])
        passages.append((start, end, text))
    return passages


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    case = json.loads((HERE / "transcript.json").read_text(encoding="utf-8"))
    print("SYNTHETIC TRANSCRIPT | Fixture labels | Human review required")
    for start, end, lines in extract(case):
        print(f"Selected span: {start}s to {end}s")
        for line in lines:
            print(f"- {line}")


if __name__ == "__main__":
    main()
