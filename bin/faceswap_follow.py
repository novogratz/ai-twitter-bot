#!/usr/bin/env python3
"""How much of a face-swap remake still shows its source clip, for the remake review (2026-12-11).

Run with the video repo's face-swap environment (OpenCV):

    ~/ai-twitter-videos/.runtime/face-swap/venv/bin/python -I bin/faceswap_follow.py REMAKE SOURCE

Four samples a second of each video. For every remake sample, its best match among the source's samples, at any time
(a "#t=" start or a slower render still matches), by colour (hue and saturation histogram correlation) and by shape
(a 32x32 grey thumbnail's normalized correlation). A sample follows the source when either reaches 0.5: a Viggle
render can shift the colours of a scene it keeps (05:19 that day, an 8/10 Trump remake of a Leverkusen celebration:
colour 0.40 to 0.60, shape 0.5 or more throughout), and Ref2VA can keep the colours of a scene it left. A remake that
left its source for the profile's portrait as a talking head on a grey background (c31f1f88, ef2a8f9f) falls under
0.2 on both. Prints one JSON line: samples, samples that follow the source, their share, and the per-sample values
(the better of the two).
"""
import json
import sys

FOLLOWS = 0.5


def samples(path: str, per_second: int = 4) -> list:
    import cv2
    import numpy as np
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
            grey = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (32, 32), interpolation=cv2.INTER_AREA)
            grey = grey.astype(np.float32).ravel()
            found.append((histogram, (grey - grey.mean()) / (grey.std() + 1e-6)))
        index += 1
    capture.release()
    return found


def decide(colour: list, shape: list) -> dict:
    """Per remake sample, the better of its best colour and best shape match; the share at FOLLOWS or more."""
    values = [round(max(a, b), 2) for a, b in zip(colour, shape)]
    followed = sum(value >= FOLLOWS for value in values)
    return {"sampled": len(values), "followed": followed, "share": round(followed / len(values), 2) if values else 0.0,
            "values": values}


def main(remake: str, source: str) -> dict:
    import cv2
    made, original = samples(remake), samples(source)
    if not made or not original:
        return {"error": "a video could not be read"}
    colour = [max(float(cv2.compareHist(one[0], other[0], cv2.HISTCMP_CORREL)) for other in original) for one in made]
    shape = [max(float(one[1] @ other[1]) / len(one[1]) for other in original) for one in made]
    return decide(colour, shape)


if __name__ == "__main__":
    try:
        print(json.dumps(main(sys.argv[1], sys.argv[2])))
    except Exception as exc:  # the review must never die on the measure
        print(json.dumps({"error": f"{type(exc).__name__}: {exc}"}))
