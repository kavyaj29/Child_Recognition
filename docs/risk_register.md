# Technical Risk Register
## Smart Child Safety & Crowd Monitoring System

---

## Risk 1 — Inference Latency & Frame Drop

| Attribute          | Detail                                                                                               |
|--------------------|------------------------------------------------------------------------------------------------------|
| **Risk ID**        | R-001                                                                                                |
| **Category**       | Performance                                                                                          |
| **Probability**    | High                                                                                                 |
| **Impact**         | Critical                                                                                             |
| **Description**    | YOLO26 inference on CPU may take 80–200 ms per frame, causing the pipeline to drop below the 30 FPS real-time target. High-resolution streams (1080p+) exacerbate this, leading to missed detections and delayed alerts. |
| **Trigger**        | Processing time per frame > 33 ms (30 FPS budget)                                                    |

### Mitigation Strategies

| # | Strategy                              | Detail                                                                                  |
|---|---------------------------------------|-----------------------------------------------------------------------------------------|
| 1 | **GPU Acceleration**                  | Deploy on NVIDIA GPU nodes; use YOLO26 TensorRT-exported models for ≤10 ms inference.   |
| 2 | **Model Size Selection**              | Use `yolo26n` (nano) for edge/CPU; scale to `yolo26m` only on GPU-equipped servers.      |
| 3 | **Frame Skipping**                    | Process every 3rd frame (10 FPS effective); interpolate detections for skipped frames.   |
| 4 | **Resolution Downscaling**            | Resize input to 640×480 before inference; sufficient for person detection at medium range.|
| 5 | **Asynchronous Pipeline**             | Decouple frame reading and inference into separate threads with a bounded queue.          |

### Contingency Plan
If latency remains unacceptable after all mitigations, switch to a lighter model (e.g., MobileNet-SSD) with reduced accuracy but guaranteed real-time throughput.

---

## Risk 2 — Camera Occlusion & Environmental Interference

| Attribute          | Detail                                                                                               |
|--------------------|------------------------------------------------------------------------------------------------------|
| **Risk ID**        | R-002                                                                                                |
| **Category**       | Accuracy / Reliability                                                                               |
| **Probability**    | Medium                                                                                               |
| **Impact**         | High                                                                                                 |
| **Description**    | Crowded scenes cause frequent occlusion where children are partially or fully hidden behind adults, strollers, or physical structures. This leads to: (a) missed child detections (false negatives), (b) fragmented bounding boxes misclassified as adults, (c) false isolation alerts when an accompanying adult is occluded. |
| **Trigger**        | Dense crowd scenes (>50 people in frame), narrow corridors, pillar-heavy venues                      |

### Mitigation Strategies

| # | Strategy                              | Detail                                                                                  |
|---|---------------------------------------|-----------------------------------------------------------------------------------------|
| 1 | **Multi-Camera Fusion**               | Deploy overlapping camera angles; correlate detections across views to fill occlusion gaps.|
| 2 | **Tracking Algorithm (DeepSORT)**     | Assign persistent IDs to people; maintain tracks through brief occlusions using Kalman prediction. |
| 3 | **Elevated Camera Placement**         | Mount cameras at 3–4 m height with 30° downward tilt to minimize person-to-person occlusion.|
| 4 | **Temporal Smoothing**                | Require isolation to persist across N consecutive frames (not just one snapshot) before alerting. |
| 5 | **Confidence Threshold Tuning**       | Lower detection confidence to 0.3 in dense scenes; accept more false positives over missed children. |

### Contingency Plan
Deploy supplementary depth sensors (LiDAR / stereo cameras) in high-occlusion zones to provide detection even when RGB-based models fail.

---

## Risk 3 — Network Failure Between Vision Engine & Backend

| Attribute          | Detail                                                                                               |
|--------------------|------------------------------------------------------------------------------------------------------|
| **Risk ID**        | R-003                                                                                                |
| **Category**       | Infrastructure / Availability                                                                        |
| **Probability**    | Medium                                                                                               |
| **Impact**         | Critical                                                                                             |
| **Description**    | The Python vision engine communicates with the Spring Boot backend via HTTP/Kafka over the network. Network partitions, high latency, or backend downtime could cause alerts to be lost entirely, creating a silent failure mode in a safety-critical system. |
| **Trigger**        | Network outage > 5 seconds, backend pod crash, Kafka broker unavailability                           |

### Mitigation Strategies

| # | Strategy                              | Detail                                                                                  |
|---|---------------------------------------|-----------------------------------------------------------------------------------------|
| 1 | **Local Alert Queue**                 | Vision engine queues unsent alerts to a local SQLite DB; retries on reconnection.        |
| 2 | **Circuit Breaker (Resilience4j)**    | Spring Boot uses circuit breaker on downstream calls; fails fast and recovers gracefully.|
| 3 | **Health Checks & Auto-Restart**      | Kubernetes liveness/readiness probes restart crashed pods within 30 seconds.             |
| 4 | **Dual-Path Alerting**                | Vision engine can trigger a local audible alarm (buzzer/siren) independently of the backend.|
| 5 | **Message Broker Persistence**        | Kafka topics configured with replication factor ≥ 2 and `acks=all` for durability.       |

### Contingency Plan
If network infrastructure is fundamentally unreliable (e.g., outdoor venue with poor Wi-Fi), deploy the alerting logic directly on the edge device (Python-side) as a fallback, with batch sync to the backend when connectivity is restored.

---

## Risk Summary Matrix

| Risk ID | Risk Name                      | Probability | Impact   | Risk Score | Priority |
|---------|--------------------------------|-------------|----------|------------|----------|
| R-001   | Inference Latency              | High        | Critical | 🔴 9/10   | P0       |
| R-002   | Camera Occlusion               | Medium      | High     | 🟠 7/10   | P1       |
| R-003   | Network Failure                | Medium      | Critical | 🟠 8/10   | P0       |
