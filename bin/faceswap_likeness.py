#!/usr/bin/env python3
"""Likeness of a face-swap remake to its person's portrait, for the remake review (2026-12-10).

Run with the video repo's face-swap environment (OpenCV, MediaPipe, ONNX Runtime and the ArcFace weights of Kaia's
Tres Poli tools, ~/ai-twitter-videos/projects/face-swaps/methode-tres-poli/mac/likeness.py):

    ~/ai-twitter-videos/.runtime/face-swap/venv/bin/python bin/faceswap_likeness.py PORTRAIT VIDEO

Four samples a second; in each, the face closest to the portrait among the faces at least 60 px tall (on a crowd clip
the swapped person is one face among several). Prints one JSON line: samples, faced samples, the median and the
per-sample values (ArcFace cosine: the same person is around 0.5 to 0.8, another person under 0.2).
"""
import json
import statistics
import sys
from pathlib import Path

TOOLS = Path.home() / "ai-twitter-videos/projects/face-swaps/methode-tres-poli/mac"
MIN_HEIGHT = 60


def main(portrait: str, video: str) -> dict:
    sys.path.insert(0, str(TOOLS))
    import cv2
    import likeness

    scorer = likeness.Scorer()
    known = max(scorer.faces(cv2.imread(portrait)), key=lambda face: face["height"], default=None)
    if known is None:
        return {"error": "no face in the portrait"}
    capture = cv2.VideoCapture(video)
    fps = capture.get(cv2.CAP_PROP_FPS) or 24
    capture.release()
    values, sampled = [], 0
    for _, frame in likeness.frames(video, max(1, round(fps / 4))):
        sampled += 1
        faces = [face for face in scorer.faces(frame) if face["height"] >= MIN_HEIGHT]
        values.append(round(max(float(known["vector"] @ face["vector"]) for face in faces), 3) if faces else None)
    seen = [value for value in values if value is not None]
    return {"sampled": sampled, "faced": len(seen), "median": round(statistics.median(seen), 3) if seen else None,
            "values": values}


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1], sys.argv[2])))
