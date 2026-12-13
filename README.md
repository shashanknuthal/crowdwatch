# CrowdWatch

**A local-first crowd safety monitoring demo.** CrowdWatch turns a video into an interpretable people-count trend and a simple crowd pressure indicator, then presents the result in a clean monitoring dashboard. It runs on your machine; no API keys, cloud accounts, or camera hardware are needed.

> **Operational limitations:** CrowdWatch is not a certified safety system. The included OpenCV HOG detector is a classical baseline and can miss people or produce false detections. Never use its output as the sole basis for real-world safety decisions.

## Interface previews

Source-based illustrations, not captured screenshots or measured outputs.

![Video analysis setup](docs/interface-preview-1.svg)


## Dashboard preview

[![CrowdWatch dashboard interface reconstruction](docs/dashboard-preview.svg)](https://shashanknuthal.github.io/Shashanknuthal/crowdwatch/)

*Source-based interface reconstruction with simulated values, not a captured screenshot. Click to open the interactive simulation.*

## What’s included

- Interactive live-style demo dashboard with changing site conditions, risk status, incident feed, and density zones.
- Upload analysis for MP4, MOV, AVI, MKV, or WebM using OpenCV’s built-in HOG person detector.
- Explainable risk score and sampled-frame count trend; CPU-only and no model download.
- Standard-library JSON endpoint for integrating a future camera or detection pipeline.
- Clear separation between the web UI, analysis logic, and HTTP routes.

## Quick start

Python 3.10 or newer is recommended. The live demo dashboard uses only Python’s standard library.

```bash
git clone https://github.com/shashanknuthal/crowdwatch.git
cd crowdwatch
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The sample dashboard works immediately. To enable local video analysis, install its optional OpenCV dependency with `python -m pip install -r requirements-video.txt`, then select **Analyze a video**. Video processing is local, and the uploaded temporary file is removed when processing finishes.

## How the demo works

The home screen uses a deterministic, browser-side scenario stream so the dashboard is useful without a camera or sample footage. It is explicitly labeled as a simulation. Video analysis samples up to 90 frames and runs OpenCV’s built-in HOG people detector. The displayed score combines peak detections per frame with a simple density scale. This is an illustrative heuristic, not a calibrated probability or validated emergency threshold.

| Indicator | Meaning |
|---|---|
| People | Estimated detections in the current demo interval / peak sampled video frame |
| Density | Relative occupancy signal shown by the demo zones |
| Risk score | Heuristic 0–100 indicator derived from count and motion inputs |
| Trend | Sampled detections across the uploaded clip |

## API

- `GET /api/health` — local service status.
- `POST /api/analyze` — multipart form upload with field name `video`; returns sampled counts, peak, average, score, level, and a model limitation note.

## Project layout

```text
crowdwatch/
├── app.py
├── crowdwatch/
│   └── analysis.py
├── static/
│   ├── app.js
│   └── styles.css
├── templates/
│   └── index.html
├── requirements.txt
└── README.md
```

## Development roadmap

The `analyze_video` function is the replaceable detector boundary. A next iteration could add a licensed, locally installed modern detector, object tracking, calibrated camera-zone geometry, optical-flow anomaly features, and a persistent incident store. A real deployment would also need site-specific validation, privacy controls, access management, audit trails, and human-reviewed alert thresholds.

## Repository

Source code and setup instructions are published at [github.com/shashanknuthal/crowdwatch](https://github.com/shashanknuthal/crowdwatch). Add a dashboard screenshot to `docs/` after launching the app if you want a visual preview at the top of this README.
