# Expected Performance Metrics
## Smart Child Safety & Crowd Monitoring System

This document details the target performance metrics, expected resource consumption, and scalability benchmarks for the system.

---

## 1. Vision Engine (Python/YOLO26)

### 1.1 Inference Latency & FPS
The system's real-time capability relies heavily on the YOLO26 model chosen and the hardware it runs on.

| Hardware | Model | Input Resolution | Avg Inference Time | Achievable FPS |
|----------|-------|------------------|--------------------|----------------|
| **CPU (Intel i7 / Ryzen 7)** | `yolo26n` (Nano) | 640×480 | ~40-60 ms | 15 - 25 FPS |
| **GPU (NVIDIA RTX 3060)** | `yolo26n` (Nano) | 1280×720 | ~8-12 ms | 30+ FPS (capped) |
| **GPU (NVIDIA RTX 3060)** | `yolo26s` (Small) | 1280×720 | ~15-20 ms | 30+ FPS (capped) |

*Note: For the prototype, `yolo26n` on an average CPU will comfortably run at 15-25 FPS, which is more than sufficient for isolation tracking (since the target isolation threshold is 5 seconds).*

### 1.2 Resource Utilization (Per Camera Stream)
- **RAM**: ~300 MB (Python process & OpenCV buffers)
- **VRAM (If using GPU)**: ~800 MB for `yolo26n`
- **CPU Usage**: ~40-60% of a single core for preprocessing, bounding box geometry heuristics, and isolation distance calculations.

### 1.3 Detection Accuracy (Theoretical Targets)
- **Adult Detection (mAP50)**: 85%+ in medium-density crowds
- **Child Classification Precision**: 75-80% (Using bbox height/aspect-ratio heuristics. May drop if a child is being carried or sitting.)
- **False Alert Rate**: <5% (Target rate of false isolation alerts, mitigated by the 5-second persistence threshold).

---

## 2. Alerting Backend (Java/Spring Boot 3.2)

### 2.1 API Throughput
The Spring Boot microservice is entirely stateless (except for the `ConcurrentHashMap` isolation timers), making it highly performant.

| Metric | Target |
|--------|--------|
| **REST API Latency** (`POST /api/v1/detections`) | < 15 ms (Local H2) / < 30 ms (PostgreSQL) |
| **Peak Throughput** (Single Pod, 2 CPU Cores) | ~2,500 requests / second |
| **Concurrent Cameras Supported (Single Pod)** | Up to 100 cameras (assuming 1 isolation event per camera every 5 seconds) |

### 2.2 Resource Utilization
- **Heap Memory (JVM)**: Minimum 256 MB, recommended 512 MB.
- **CPU**: Negligible under normal load. Spikes only during concurrent DB writes and alert dispatching.

---

## 3. Network Bandwidth Requirements

The system uses Edge AI (processing frames locally near the camera). **Raw video is NOT sent over the network.**

- **Data Transmitted**: Only JSON lightweight payloads (approx. 300 bytes per event).
- **Bandwidth Usage per Camera**: < 1 Kbps (compared to 2-4 Mbps if streaming 1080p raw video to the cloud).
- **Conclusion**: Highly scalable over low-bandwidth networks (e.g., 4G/LTE mobile deployments for temporary events).

---

## 4. End-to-End Latency Target

| Step | Time Allocation |
|------|-----------------|
| Camera Frame Capture | ~33 ms |
| YOLO26 Inference | ~20 ms |
| Child Classification & Isolation | ~2 ms |
| Network POST to Spring Boot | ~15 ms |
| DB Persistence & Alert Trigger | ~20 ms |
| **Total System Reaction Time** | **< 100 ms** (from moment isolation threshold is met to alert generation) |

*(Note: The actual isolation condition mandates the child to be isolated for 5 seconds before the event is considered valid.)*
