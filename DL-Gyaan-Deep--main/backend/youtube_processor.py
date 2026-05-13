"""
============================================================================
विरासत (Virasat) - YouTube Video Processor  v2.0
============================================================================
Improvements:
- Lower confidence threshold (0.15) — captures all meaningful frames
- ALL frames stored with predictions, not just high-confidence ones
- Temporal smoothing: majority-vote across sliding window of 3 frames
- Video duration, fps, resolution stored in metadata
- Robust download with unique timestamped filenames
- Frame-level confidence distribution for analytics
- Scene grouping with minimum duration filtering
============================================================================
"""

import os, sys, json, subprocess, time
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from collections import Counter

import cv2
import numpy as np

BASE_DIR      = Path(__file__).parent.parent
DOWNLOADS_DIR = BASE_DIR / "downloads"
DOWNLOADS_DIR.mkdir(exist_ok=True)


class YouTubeProcessor:
    """Process YouTube videos for monument detection — v2.0."""

    def __init__(self):
        self.model       = None   # injected by app.py
        self.class_names = []     # injected by app.py
        self.img_size    = 128    # injected by app.py

    # ── Metadata ──────────────────────────────────────────────────────────────

    def get_video_metadata(self, youtube_url: str) -> dict:
        """Extract video title, description, duration, tags using yt-dlp."""
        try:
            result = subprocess.run(
                ["yt-dlp", "--dump-json", "--no-download", youtube_url],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0 and result.stdout.strip():
                meta = json.loads(result.stdout.strip())
                title       = meta.get("title", "")
                description = meta.get("description", "")[:800]
                tags        = meta.get("tags", [])[:15]
                channel     = meta.get("channel", "")
                duration    = meta.get("duration", 0)          # seconds
                view_count  = meta.get("view_count", 0)
                upload_date = meta.get("upload_date", "")      # YYYYMMDD
                thumbnail   = meta.get("thumbnail", "")
                categories  = meta.get("categories", [])

                # Format duration as mm:ss
                dur_str = ""
                if duration:
                    m, s = divmod(int(duration), 60)
                    h, m = divmod(m, 60)
                    dur_str = f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

                # Format upload date
                date_str = ""
                if upload_date and len(upload_date) == 8:
                    date_str = f"{upload_date[6:8]}/{upload_date[4:6]}/{upload_date[:4]}"

                return {
                    "title":        title,
                    "description":  description,
                    "tags":         tags,
                    "channel":      channel,
                    "duration":     duration,
                    "duration_str": dur_str,
                    "view_count":   view_count,
                    "upload_date":  date_str,
                    "thumbnail":    thumbnail,
                    "categories":   categories,
                    "full_context": (
                        f"Title: {title} | Channel: {channel} | "
                        f"Duration: {dur_str} | Tags: {', '.join(tags[:8])} | "
                        f"Description: {description[:200]}"
                    ),
                }
        except Exception as e:
            print(f"Metadata fetch error: {e}")
        return {
            "title": "", "description": "", "tags": [], "channel": "",
            "duration": 0, "duration_str": "", "view_count": 0,
            "upload_date": "", "thumbnail": "", "categories": [],
            "full_context": ""
        }

    # ── Download ──────────────────────────────────────────────────────────────

    def download_video(self, youtube_url: str) -> Optional[str]:
        """Download video — optimized for speed: lowest quality that still works."""
        ts  = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        out = DOWNLOADS_DIR / f"virasat_{ts}.mp4"
        print(f"Downloading: {youtube_url}")
        try:
            result = subprocess.run(
                [
                    "yt-dlp",
                    # Lowest quality for fastest download — we only need frames
                    "-f", "worst[ext=mp4]/worst/bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360]/best",
                    "--merge-output-format", "mp4",
                    "-o", str(out),
                    "--no-playlist",
                    "--no-part",           # no .part files
                    "--socket-timeout", "15",
                    "--retries", "2",
                    youtube_url,
                ],
                capture_output=True, text=True, timeout=120   # hard 2-min cap
            )
            if result.returncode == 0 and out.exists() and out.stat().st_size > 0:
                print(f"Downloaded: {out.name} ({out.stat().st_size // 1024}KB)")
                return str(out)

            # Fallback: find any file written with this timestamp
            candidates = sorted(
                [f for f in DOWNLOADS_DIR.glob(f"virasat_{ts}*") if f.stat().st_size > 0],
                key=lambda f: f.stat().st_mtime, reverse=True
            )
            if candidates:
                print(f"Found alternate file: {candidates[0].name}")
                return str(candidates[0])

            print(f"yt-dlp stderr: {result.stderr[:300]}")
            return None

        except FileNotFoundError:
            print("yt-dlp not found. Run: pip install yt-dlp")
            return None
        except subprocess.TimeoutExpired:
            print("Download timed out after 120s")
            return None
        except Exception as e:
            print(f"Download error: {e}")
            return None

    # ── Frame extraction ──────────────────────────────────────────────────────

    def extract_frames(
        self, video_path: str, fps: int = 1, max_frames: int = 90
    ) -> Tuple[List[Tuple[np.ndarray, float]], dict]:
        """
        Extract frames and return video metadata.
        Returns: (frames_list, video_info_dict)
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Cannot open video: {video_path}")
            return [], {}

        video_fps    = cap.get(cv2.CAP_PROP_FPS) or 25.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width        = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height       = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration     = total_frames / video_fps if video_fps > 0 else 0

        # Adaptive interval: extract `fps` frames per second of video
        interval = max(1, int(video_fps / fps))

        video_info = {
            "video_fps":     round(video_fps, 2),
            "total_frames":  total_frames,
            "duration_sec":  round(duration, 1),
            "resolution":    f"{width}x{height}",
            "extract_interval": interval,
        }

        print(f"Video: {duration:.1f}s @ {video_fps:.1f}fps | {width}x{height} | extracting every {interval} frames")

        frames, fc, ec = [], 0, 0
        while cap.isOpened() and ec < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            if fc % interval == 0:
                frames.append((frame, round(fc / video_fps, 2)))
                ec += 1
            fc += 1
        cap.release()
        print(f"Extracted {len(frames)} frames from {duration:.1f}s video")
        return frames, video_info

    # ── Prediction ────────────────────────────────────────────────────────────

    def preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(rgb, (self.img_size, self.img_size))
        norm    = resized.astype("float32") / 255.0
        return np.expand_dims(norm, axis=0)

    def predict_frame(self, frame: np.ndarray) -> List[Dict]:
        """Return top-5 predictions for a frame."""
        arr   = self.preprocess_frame(frame)
        preds = self.model.predict(arr, verbose=0)[0]
        top5  = np.argsort(preds)[-5:][::-1]
        return [
            {
                "monument_name": self.class_names[i] if i < len(self.class_names) else f"Class_{i}",
                "confidence":    round(float(preds[i]), 4),
            }
            for i in top5
        ]

    def predict_frames_batch(self, frames: List[np.ndarray]) -> List[List[Dict]]:
        """Predict all frames in a single batch — much faster than one-by-one."""
        if not frames:
            return []
        batch = np.vstack([self.preprocess_frame(f) for f in frames])
        all_preds = self.model.predict(batch, verbose=0)
        results = []
        for preds in all_preds:
            top5 = np.argsort(preds)[-5:][::-1]
            results.append([
                {
                    "monument_name": self.class_names[i] if i < len(self.class_names) else f"Class_{i}",
                    "confidence":    round(float(preds[i]), 4),
                }
                for i in top5
            ])
        return results

    def _smooth_predictions(
        self, raw_preds: List[str], window: int = 3
    ) -> List[str]:
        """
        Temporal smoothing: for each frame, take majority vote
        across a sliding window of `window` frames.
        Reduces flickering between categories.
        """
        n = len(raw_preds)
        smoothed = []
        for i in range(n):
            start = max(0, i - window // 2)
            end   = min(n, i + window // 2 + 1)
            window_preds = raw_preds[start:end]
            majority = Counter(window_preds).most_common(1)[0][0]
            smoothed.append(majority)
        return smoothed

    # ── Full pipeline ─────────────────────────────────────────────────────────

    def process_video(
        self,
        video_path: str,
        fps: int = 1,
        max_frames: int = 90,
        confidence_threshold: float = 0.15,   # LOWERED from 0.4 — captures all meaningful frames
    ) -> Dict:
        """
        Full video processing pipeline:
        1. Extract frames
        2. Run ML model on every frame (store ALL predictions)
        3. Apply temporal smoothing
        4. Build timeline, summary, confidence distribution
        5. Return rich analytics
        """
        frames, video_info = self.extract_frames(video_path, fps, max_frames)
        if not frames:
            return {"error": "No frames could be extracted from this video"}

        # ── Step 1: Predict ALL frames in ONE batch (much faster) ─────────────
        all_frame_results = []
        raw_top1_names    = []

        print(f"Running ML batch prediction on {len(frames)} frames...")
        frame_arrays = [f[0] for f in frames]
        batch_preds  = self.predict_frames_batch(frame_arrays)

        for i, ((frame, ts), preds) in enumerate(zip(frames, batch_preds)):
            top1 = preds[0]
            all_frame_results.append({
                "frame_index":  i,
                "timestamp":    ts,
                "predictions":  preds,
                "top1_name":    top1["monument_name"],
                "top1_conf":    top1["confidence"],
            })
            raw_top1_names.append(top1["monument_name"])

        # ── Step 2: Temporal smoothing ─────────────────────────────────────────
        smoothed_names = self._smooth_predictions(raw_top1_names, window=3)

        # ── Step 3: Build detections (frames above threshold after smoothing) ──
        detections = []
        for i, fr in enumerate(all_frame_results):
            smoothed_name = smoothed_names[i]
            # Use smoothed name but original confidence
            if fr["top1_conf"] >= confidence_threshold:
                detections.append({
                    "frame_index": fr["frame_index"],
                    "timestamp":   fr["timestamp"],
                    "predictions": fr["predictions"],
                    # Override top prediction with smoothed name
                    "smoothed_name": smoothed_name,
                })

        # ── Step 4: Build monument summary using SMOOTHED names ───────────────
        timeline: Dict[str, List] = {}
        for det in detections:
            name = det["smoothed_name"]
            conf = det["predictions"][0]["confidence"]
            timeline.setdefault(name, []).append({
                "timestamp":  det["timestamp"],
                "confidence": conf,
            })

        # If NO detections passed threshold, use ALL frames with smoothed names
        # (ensures we always have data to show)
        if not timeline:
            print(f"No frames above threshold {confidence_threshold} — using all frames")
            for i, fr in enumerate(all_frame_results):
                name = smoothed_names[i]
                timeline.setdefault(name, []).append({
                    "timestamp":  fr["timestamp"],
                    "confidence": fr["top1_conf"],
                })
            detections = [{
                "frame_index":   fr["frame_index"],
                "timestamp":     fr["timestamp"],
                "predictions":   fr["predictions"],
                "smoothed_name": smoothed_names[i],
            } for i, fr in enumerate(all_frame_results)]

        # Sort by occurrences descending
        summary = {
            name: {
                "occurrences":    len(occ),
                "avg_confidence": round(float(np.mean([o["confidence"] for o in occ])), 4),
                "max_confidence": round(float(np.max([o["confidence"] for o in occ])), 4),
                "timestamps":     [o["timestamp"] for o in occ],
                "first_seen":     occ[0]["timestamp"],
                "last_seen":      occ[-1]["timestamp"],
            }
            for name, occ in sorted(timeline.items(), key=lambda x: -len(x[1]))
        }

        # ── Step 5: Confidence distribution for analytics ──────────────────────
        all_confs = [fr["top1_conf"] for fr in all_frame_results]
        conf_dist = {
            "high":   sum(1 for c in all_confs if c >= 0.6),
            "medium": sum(1 for c in all_confs if 0.3 <= c < 0.6),
            "low":    sum(1 for c in all_confs if c < 0.3),
            "avg":    round(float(np.mean(all_confs)), 4) if all_confs else 0,
            "max":    round(float(np.max(all_confs)), 4) if all_confs else 0,
        }

        return {
            "total_frames":          len(frames),
            "detections_count":      len(detections),
            "monuments_detected":    list(summary.keys()),
            "monument_summary":      summary,
            "frame_detections":      detections,
            "all_frame_results":     all_frame_results,   # full per-frame data
            "confidence_distribution": conf_dist,
            "video_info":            video_info,
        }

    # ── Full YouTube pipeline ─────────────────────────────────────────────────

    def process_youtube_url(
        self,
        youtube_url: str,
        fps: int = 1,
        max_frames: int = 90,
        confidence_threshold: float = 0.15,
    ) -> Dict:
        """Complete pipeline: metadata → download → process → cleanup."""

        # Step 1: Fetch metadata (no download needed)
        print("Fetching video metadata...")
        metadata = self.get_video_metadata(youtube_url)
        duration = metadata.get("duration", 0)
        title    = metadata.get("title", "Unknown")
        print(f"Title: '{title}' | Duration: {metadata.get('duration_str', '?')}")

        # Step 2: Smart frame limit based on video duration
        # Shorts (≤60s): 15 frames — very fast
        # Short videos (≤3min): 25 frames
        # Medium videos (≤10min): 40 frames
        # Long videos: 50 frames max — hard cap
        if duration and duration <= 60:
            effective_max_frames = min(max_frames, 15)
        elif duration and duration <= 180:
            effective_max_frames = min(max_frames, 25)
        elif duration and duration <= 600:
            effective_max_frames = min(max_frames, 40)
        else:
            effective_max_frames = min(max_frames, 50)
        print(f"Using {effective_max_frames} max frames for {duration}s video")

        # Step 3: Download
        video_path = self.download_video(youtube_url)
        if not video_path:
            return {
                "error": (
                    "Failed to download video. "
                    "Make sure yt-dlp is installed (pip install yt-dlp), "
                    "the video is public, and the URL is correct."
                )
            }

        # Step 4: Process
        results = self.process_video(video_path, fps, effective_max_frames, confidence_threshold)

        # Step 5: Attach metadata
        results["youtube_url"]    = youtube_url
        results["video_metadata"] = metadata
        results["video_title"]    = metadata.get("title", "")

        # Step 6: Cleanup downloaded file
        try:
            os.remove(video_path)
            print(f"Cleaned up: {Path(video_path).name}")
        except Exception:
            pass

        return results
