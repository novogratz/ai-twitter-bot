#!/usr/bin/env python3
"""How much of a face-swap remake still shows its source clip, for the remake review (2026-12-11).

Run with the video repo's face-swap environment (OpenCV):

    ~/ai-twitter-videos/.runtime/face-swap/venv/bin/python -I bin/faceswap_follow.py REMAKE SOURCE

Four samples a second of each video. For every remake sample, its closest colour histogram (hue and saturation) among
the source's samples, at any time: a "#t=" start or a slower render still matches. A remake that keeps the source's
scene matches at 0.5 or more; a remake that leaves it (2026-12-11, c31f1f88: from 5 s, the profile's portrait as a
talking head on a grey studio background, no arena, no ball) falls under 0.2. Prints one JSON line: samples, samples
that follow the source, their share, and the per-sample values.
"""
import json
import sys

FOLLOWS = 0.5


def samples(path: str, per_second: int = 4) -> list:
    import cv2
    capture = cv2.VideoCapture(path)
    every = max(1, round((capture.get(cv2.CAP_PROP_FPS) or 24) / per_second))
    found, index = [], 0
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        if index % every == 0:
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            histogram = cv2.calcHist([hsv], [0, 1], None, [30, 16], [0, 180, 0, 256])
            cv2.normalize(histogram, histogram)
            found.append(histogram)
        index += 1
    capture.release()
    return found


def main(remake: str, source: str) -> dict:
    import cv2
    made, original = samples(remake), samples(source)
    if not made or not original:
        return {"error": "a video could not be read"}
    values = [round(max(float(cv2.compareHist(one, other, cv2.HISTCMP_CORREL)) for other in original), 2) for one in made]
    followed = sum(value >= FOLLOWS for value in values)
    return {"sampled": len(values), "followed": followed, "share": round(followed / len(values), 2), "values": values}


if __name__ == "__main__":
    try:
        print(json.dumps(main(sys.argv[1], sys.argv[2])))
    except Exception as exc:  # the review must never die on the measure
        print(json.dumps({"error": f"{type(exc).__name__}: {exc}"}))
