"""Small, explainable crowd indicators. No cloud service or model download required."""
from __future__ import annotations

import math


def risk_for(count: int, area: float = 900.0, motion: float = 0.0) -> tuple[int, str]:
    density = count / max(area, 1) * 100
    score = min(100, round(density * 1.15 + min(motion, 30) * 1.1))
    level = "HIGH" if score >= 65 else "ELEVATED" if score >= 38 else "NORMAL"
    return score, level


def analyze_video(path: str, max_frames: int = 90) -> dict:
    """Run OpenCV's built-in HOG person detector on sampled frames (CPU-friendly baseline)."""
    if max_frames < 1:
        raise ValueError("max_frames must be positive")
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError("Video analysis needs the optional package: python -m pip install -r requirements-video.txt") from exc
    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError("The uploaded file could not be opened as a video.")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    stride = max(1, math.ceil(total / max_frames))
    counts, idx, frame_no = [], 0, 0
    try:
        while idx < max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_no % stride == 0:
                h, w = frame.shape[:2]
                scale = min(1.0, 640 / max(w, h))
                small = cv2.resize(frame, (int(w * scale), int(h * scale)))
                boxes, _ = hog.detectMultiScale(small, winStride=(8, 8), padding=(8, 8), scale=1.05)
                counts.append(len(boxes))
                idx += 1
            frame_no += 1
    finally:
        cap.release()
    if not counts:
        raise ValueError("No readable frames were found in this video.")
    peak = max(counts)
    score, level = risk_for(peak, area=16, motion=0)
    return {"frames": len(counts), "duration": round(total / fps, 1) if total else 0,
            "average": round(sum(counts) / len(counts), 1), "peak": peak,
            "series": counts, "score": score, "level": level,
            "note": "HOG is a classical baseline; results depend on camera angle, lighting, and occlusion."}
