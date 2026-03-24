# Smart Child Safety & Crowd Monitoring System — Architecture

## System Overview

Real-time video analytics pipeline that detects unaccompanied children in crowded
areas and raises security alerts via a microservice backend.

## High-Level Data Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        CAMERA / VIDEO SOURCES                         │
│   (RTSP Streams, IP Cameras, Pre-recorded Video Files)                │
└────────────────────────────┬────────────────────────────────────────────┘
                             │  Raw Frames (BGR, 30 fps)
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                 SPRINT 1 — PYTHON VISION ENGINE                       │
│                                                                       │
│  ┌───────────────┐    ┌──────────────────────┐   ┌─────────────────┐  │
│  │ cv2.VideoCapt. │───▶│  YOLO26 Inference    │──▶│ Classification  │  │
│  │ Frame Reader   │    │  (Person Detection)  │   │  Child vs Adult │  │
│  └───────────────┘    └──────────────────────┘   │  (BBox Height & │  │
│                                                   │   Proportions)  │  │
│                                                   └────────┬────────┘  │
│                                                            │           │
│                                ┌───────────────────────────┘           │
│                                ▼                                       │
│                   ┌──────────────────────┐                             │
│                   │  Isolation Tracker   │                             │
│                   │  (Proximity Check    │                             │
│                   │   BBox Distances)    │                             │
│                   └──────────┬───────────┘                             │
│                              │ JSON Payload: {child_bbox, nearby_     │
│                              │  adults[], isolated: bool, timestamp}  │
└──────────────────────────────┼──────────────────────────────────────────┘
                               │  HTTP POST / Kafka Message
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│              SPRINT 2 — JAVA SPRING BOOT BACKEND                      │
│                                                                       │
│  ┌───────────────────┐   ┌───────────────────┐   ┌─────────────────┐  │
│  │ /api/v1/detection │──▶│ Isolation Timer    │──▶│ Alert Service   │  │
│  │ REST Endpoint     │   │ Service            │   │ (Email / SMS /  │  │
│  │ (receives JSON)   │   │ (tracks duration)  │   │  Push / Siren)  │  │
│  └───────────────────┘   └───────────────────┘   └────────┬────────┘  │
│                                                            │           │
│           ┌────────────────────────────────────────────────┘           │
│           ▼                                                            │
│  ┌──────────────────┐   ┌──────────────────────┐                      │
│  │ PostgreSQL / H2  │   │ Incident Dashboard   │                      │
│  │ Incident Logs    │   │ (REST + WebSocket)   │                      │
│  └──────────────────┘   └──────────────────────┘                      │
└─────────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                 SPRINT 3 — CLOUD & LOGGING                            │
│                                                                       │
│  ┌────────────┐  ┌──────────────┐  ┌────────────────┐                 │
│  │ Docker /   │  │ Kafka /      │  │ ELK Stack      │                 │
│  │ Kubernetes │  │ RabbitMQ     │  │ (Logging &     │                 │
│  │ Cluster    │  │ (Message Bus)│  │  Monitoring)   │                 │
│  └────────────┘  └──────────────┘  └────────────────┘                 │
│                                                                       │
│  ┌─────────────────────────────────────────────────┐                  │
│  │ Horizontal Scaling: 1 Vision Pod per Camera     │                  │
│  │ Spring Boot Pods behind API Gateway / Nginx     │                  │
│  └─────────────────────────────────────────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
```

## Component Interaction Table

| Source              | Destination           | Protocol       | Payload                             |
|---------------------|-----------------------|----------------|-------------------------------------|
| Camera              | Vision Engine         | RTSP / File    | Raw video frames                    |
| Vision Engine       | Spring Boot API       | HTTP POST      | JSON detection event                |
| Vision Engine       | Kafka (optional)      | Kafka Producer | Detection event (high-throughput)   |
| Spring Boot API     | Isolation Timer Svc   | Internal call  | Detection record                    |
| Isolation Timer Svc | Alert Service         | Internal call  | Isolation duration exceeded alert   |
| Alert Service       | PostgreSQL            | JDBC           | Incident log insert                 |
| Alert Service       | Notification Gateway  | HTTP / SMTP    | Email / SMS / Push notification     |
| Dashboard           | Spring Boot API       | WebSocket      | Real-time incident stream           |

## Key Design Decisions

1. **Loose Coupling**: Python vision engine and Java backend communicate via REST/Kafka,
   enabling independent scaling and technology evolution.
2. **Stateless Vision Pods**: Each camera feed gets its own vision container; state
   (isolation timers) lives in the Spring Boot backend to avoid GPU-pod memory bloat.
3. **Threshold-based Classification**: Child vs. adult is inferred from bounding box
   height relative to frame height and aspect ratio — no separate age-estimation model
   needed for the prototype.
