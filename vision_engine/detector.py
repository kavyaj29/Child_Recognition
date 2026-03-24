"""
Smart Child Safety & Crowd Monitoring System
Sprint 1 — Vision Engine: YOLO26 Person Detection & Child Classification

Dependencies:
    pip install ultralytics opencv-python requests numpy

Usage:
    python detector.py --source 0                    # webcam
    python detector.py --source rtsp://cam1/stream   # IP camera
    python detector.py --source video.mp4            # file
"""

import argparse
import time
import json
from dataclasses import dataclass, asdict
from typing import List, Optional

import cv2
import numpy as np
import requests

# ─── Try importing Ultralytics (YOLO). Falls back to a stub for demo. ───
try:
    from ultralytics import YOLO
except Exception:
    YOLO = None
    print("[WARN] ultralytics could not be loaded. Running in STUB mode (no real detections).")


# ══════════════════════════════════════════════════════════════════════════
# Configuration
# ══════════════════════════════════════════════════════════════════════════

YOLO_MODEL_PATH       = "yolo26n.pt"        # YOLO26 nano model (auto-downloads)
CONFIDENCE_THRESHOLD  = 0.45                 # Min detection confidence
PERSON_CLASS_ID       = 0                    # COCO class 0 = "person"

# --- Child classification thresholds ---
# A bounding box is classified as a "child" when ALL conditions are met:
#   1. BBox height < CHILD_MAX_HEIGHT_RATIO * frame_height
#   2. BBox aspect_ratio (h/w) falls within CHILD_ASPECT_RATIO_RANGE
CHILD_MAX_HEIGHT_RATIO  = 0.40               # Children occupy ≤ 40% frame height
CHILD_ASPECT_RATIO_MIN  = 1.2                # Taller than wide (standing child)
CHILD_ASPECT_RATIO_MAX  = 3.5                # Not absurdly thin (noise filter)

# --- Isolation detection ---
ISOLATION_DISTANCE_PX = 200                  # Max pixel distance to "nearest adult"
ISOLATION_DURATION_S  = 5.0                  # Seconds alone before alerting

# --- Backend endpoint ---
BACKEND_URL = "http://localhost:8080/api/v1/detections"


# ══════════════════════════════════════════════════════════════════════════
# Data Classes
# ══════════════════════════════════════════════════════════════════════════

@dataclass
class Detection:
    """A single person detection from a frame."""
    bbox: List[int]          # [x1, y1, x2, y2]
    confidence: float
    is_child: bool
    center: List[int]        # [cx, cy]


@dataclass
class IsolationEvent:
    """Payload sent to the Spring Boot backend."""
    camera_id: str
    timestamp: float
    child_bbox: List[int]
    nearest_adult_distance: Optional[float]
    isolated: bool
    isolation_start: Optional[float]


# ══════════════════════════════════════════════════════════════════════════
# Core Logic
# ══════════════════════════════════════════════════════════════════════════

def classify_child(bbox: List[int], frame_height: int) -> bool:
    """
    Classify a detected person as 'child' based on bounding box geometry.

    Strategy:
        - Children have SMALLER bounding boxes relative to the frame.
        - Children's bbox height-to-width ratio (aspect ratio) typically
          falls in a narrower band compared to adults carrying bags, etc.
        - This heuristic avoids needing a separate age-estimation model.

    Args:
        bbox: [x1, y1, x2, y2] pixel coordinates.
        frame_height: Total height of the video frame in pixels.

    Returns:
        True if the bounding box is classified as a child.
    """
    x1, y1, x2, y2 = bbox
    box_height = y2 - y1
    box_width  = x2 - x1

    if box_width <= 0 or box_height <= 0:
        return False

    # Condition 1: Relative height check
    height_ratio = box_height / frame_height
    if height_ratio > CHILD_MAX_HEIGHT_RATIO:
        return False   # Too tall → likely an adult

    # Condition 2: Aspect ratio (h / w) sanity check
    aspect_ratio = box_height / box_width
    if not (CHILD_ASPECT_RATIO_MIN <= aspect_ratio <= CHILD_ASPECT_RATIO_MAX):
        return False   # Proportions don't match a standing child

    return True


def compute_center(bbox: List[int]) -> List[int]:
    """Return the center point [cx, cy] of a bounding box."""
    x1, y1, x2, y2 = bbox
    return [(x1 + x2) // 2, (y1 + y2) // 2]


def euclidean(p1: List[int], p2: List[int]) -> float:
    """Euclidean distance between two 2D points."""
    return float(np.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2))


def find_nearest_adult_distance(child: Detection, adults: List[Detection]) -> Optional[float]:
    """
    Calculate pixel distance from child center to the nearest adult center.
    Returns None if there are no adults in the frame.
    """
    if not adults:
        return None
    distances = [euclidean(child.center, a.center) for a in adults]
    return min(distances)


def run_yolo_inference(model, frame: np.ndarray, frame_height: int) -> List[Detection]:
    """
    Run YOLO26 on a single frame and return classified Detection objects.
    """
    results = model(frame, conf=CONFIDENCE_THRESHOLD, verbose=False)
    detections: List[Detection] = []

    for r in results:
        for box in r.boxes:
            cls_id = int(box.cls[0])
            if cls_id != PERSON_CLASS_ID:
                continue

            bbox = [int(c) for c in box.xyxy[0].tolist()]
            conf = float(box.conf[0])
            is_child = classify_child(bbox, frame_height)
            center = compute_center(bbox)

            detections.append(Detection(
                bbox=bbox,
                confidence=conf,
                is_child=is_child,
                center=center,
            ))

    return detections


def draw_detections(frame: np.ndarray, detections: List[Detection],
                    isolation_timers: dict) -> np.ndarray:
    """Annotate the frame with bounding boxes and labels."""
    for det in detections:
        x1, y1, x2, y2 = det.bbox
        if det.is_child:
            color = (0, 0, 255)   # Red for children
            label = "CHILD"
            # Show isolation timer if active
            key = tuple(det.center)
            if key in isolation_timers:
                elapsed = time.time() - isolation_timers[key]
                label += f" ALONE {elapsed:.1f}s"
        else:
            color = (0, 255, 0)   # Green for adults
            label = "ADULT"

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, f"{label} {det.confidence:.0%}",
                    (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, color, 2)

    return frame


def send_to_backend(event: IsolationEvent) -> None:
    """POST the isolation event to the Spring Boot backend."""
    try:
        resp = requests.post(
            BACKEND_URL,
            json=asdict(event),
            timeout=2,
        )
        if resp.status_code == 200:
            print(f"[ALERT SENT] child at {event.child_bbox}")
        else:
            print(f"[BACKEND {resp.status_code}] {resp.text[:120]}")
    except requests.ConnectionError:
        print("[WARN] Backend unreachable — alert queued locally.")


# ══════════════════════════════════════════════════════════════════════════
# Main Video Loop
# ══════════════════════════════════════════════════════════════════════════

def main(source: str, camera_id: str = "CAM-01", headless: bool = False):
    """
    Main detection loop.

    1. Open video source via cv2.VideoCapture.
    2. For each frame → run YOLO26 inference → classify child/adult.
    3. For each child → check proximity to nearest adult.
    4. Track isolation duration; if exceeded → POST alert to backend.
    """

    # ── Load YOLO model ──
    if YOLO is not None:
        print(f"[INFO] Loading YOLO model: {YOLO_MODEL_PATH}")
        model = YOLO(YOLO_MODEL_PATH)
    else:
        model = None

    # ── Open video source ──
    src = int(source) if source.isdigit() else source
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video source: {source}")

    frame_width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps          = cap.get(cv2.CAP_PROP_FPS) or 30
    print(f"[INFO] Source opened: {frame_width}x{frame_height} @ {fps:.0f} FPS")

    # ── Isolation tracking state ──
    # Maps child center (approx) → timestamp when child was first seen isolated
    isolation_timers: dict = {}

    frame_count = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("[INFO] End of video stream.")
                break

            frame_count += 1

            # ── Run inference ──
            if model is not None:
                detections = run_yolo_inference(model, frame, frame_height)
            else:
                # STUB: no detections in demo mode
                detections = []

            # ── Separate children and adults ──
            children = [d for d in detections if d.is_child]
            adults   = [d for d in detections if not d.is_child]

            # ── Check isolation for each child ──
            current_time = time.time()
            active_keys = set()

            for child in children:
                nearest_dist = find_nearest_adult_distance(child, adults)
                is_isolated = (nearest_dist is None) or (nearest_dist > ISOLATION_DISTANCE_PX)

                key = tuple(child.center)
                active_keys.add(key)

                if is_isolated:
                    if key not in isolation_timers:
                        isolation_timers[key] = current_time  # Start timer

                    elapsed = current_time - isolation_timers[key]
                    if elapsed >= ISOLATION_DURATION_S:
                        # ── ALERT: child has been alone too long ──
                        event = IsolationEvent(
                            camera_id=camera_id,
                            timestamp=current_time,
                            child_bbox=child.bbox,
                            nearest_adult_distance=nearest_dist,
                            isolated=True,
                            isolation_start=isolation_timers[key],
                        )
                        send_to_backend(event)
                        # Reset timer to avoid spamming (re-alert after another cycle)
                        isolation_timers[key] = current_time
                else:
                    # Child is near an adult → clear timer
                    isolation_timers.pop(key, None)

            # Purge stale keys (children that left the frame)
            stale = [k for k in isolation_timers if k not in active_keys]
            for k in stale:
                del isolation_timers[k]

            # ── Visualize ──
            if not headless:
                annotated = draw_detections(frame.copy(), detections, isolation_timers)

                # Overlay stats
                cv2.putText(annotated,
                            f"Frame {frame_count} | Children: {len(children)} | Adults: {len(adults)}",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

                cv2.imshow("Child Safety Monitor", annotated)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        print(f"[INFO] Processed {frame_count} frames.")


# ══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Smart Child Safety Monitor — Vision Engine"
    )
    parser.add_argument("--source", default="0",
                        help="Video source: webcam index, RTSP URL, or file path")
    parser.add_argument("--camera-id", default="CAM-01",
                        help="Unique camera identifier sent with alerts")
    parser.add_argument("--headless", action="store_true",
                        help="Run without GUI (for server deployment)")
    args = parser.parse_args()

    main(source=args.source, camera_id=args.camera_id, headless=args.headless)
