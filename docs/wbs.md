# Work Breakdown Structure (WBS)
## Smart Child Safety & Crowd Monitoring System

---

### 1.0 Project Management
- 1.1 Project Charter & Scope Definition
- 1.2 Sprint Planning (3 sprints × 2 weeks)
- 1.3 Risk Assessment & Mitigation Planning
- 1.4 Stakeholder Communication Plan
- 1.5 Final Documentation & Handoff

---

### 2.0 Sprint 1 — Vision Engine (Weeks 1–2)
- **2.1 Environment Setup**
  - 2.1.1 Python 3.11+ virtual environment
  - 2.1.2 Install OpenCV, Ultralytics, NumPy, Requests
  - 2.1.3 Acquire YOLO26 pre-trained weights (`yolo26n.pt`)
- **2.2 Video Ingestion Pipeline**
  - 2.2.1 `cv2.VideoCapture` wrapper for RTSP / file / webcam
  - 2.2.2 Frame pre-processing (resize, normalize)
  - 2.2.3 FPS throttle for resource-constrained hardware
- **2.3 Person Detection (YOLO26)**
  - 2.3.1 Integrate Ultralytics YOLO inference
  - 2.3.2 Filter for COCO class 0 ("person")
  - 2.3.3 Confidence threshold tuning
- **2.4 Child vs. Adult Classification**
  - 2.4.1 Bounding box height ratio heuristic
  - 2.4.2 Aspect ratio (h/w) range filter
  - 2.4.3 Unit tests with synthetic bounding boxes
- **2.5 Isolation Tracker**
  - 2.5.1 Euclidean distance between child & adult centers
  - 2.5.2 Timer-based isolation duration tracking
  - 2.5.3 JSON payload construction
- **2.6 Backend Integration**
  - 2.6.1 HTTP POST to Spring Boot endpoint
  - 2.6.2 Retry logic & local queue on failure
- **2.7 Visualization & Debug**
  - 2.7.1 Annotated bounding boxes (color-coded)
  - 2.7.2 On-screen stats overlay

---

### 3.0 Sprint 2 — Alerting Backend (Weeks 3–4)
- **3.1 Spring Boot Project Setup**
  - 3.1.1 Initialize Maven project (Spring Web, JPA, H2, Actuator)
  - 3.1.2 Application configuration (`application.properties`)
- **3.2 Data Model & Persistence**
  - 3.2.1 `DetectionEvent` JPA entity
  - 3.2.2 `AlertStatus` enum (PENDING → SENT → ACKNOWLEDGED → RESOLVED)
  - 3.2.3 `DetectionEventRepository` with custom queries
  - 3.2.4 H2 console for development debugging
- **3.3 Alert Service Logic**
  - 3.3.1 Isolation timer tracking (in-memory `ConcurrentHashMap`)
  - 3.3.2 Threshold-based alert triggering
  - 3.3.3 Alert dispatch (email / SMS / push stub)
- **3.4 REST API**
  - 3.4.1 `POST /api/v1/detections` — receive events
  - 3.4.2 `GET /api/v1/incidents/active` — dashboard feed
  - 3.4.3 `GET /api/v1/incidents/{cameraId}` — camera history
  - 3.4.4 `PUT /api/v1/incidents/{id}/ack` — acknowledge
  - 3.4.5 `PUT /api/v1/incidents/{id}/resolve` — resolve
- **3.5 Integration Testing**
  - 3.5.1 End-to-end test: Python → REST → DB
  - 3.5.2 Load test with simulated multi-camera payloads

---

### 4.0 Sprint 3 — Cloud & Logging (Weeks 5–6)
- **4.1 Containerization**
  - 4.1.1 Dockerfile for Vision Engine (Python + CUDA base)
  - 4.1.2 Dockerfile for Alerting Backend (JDK 17 slim)
  - 4.1.3 `docker-compose.yml` for local orchestration
- **4.2 Kubernetes Deployment**
  - 4.2.1 Deployment manifests (1 Vision pod per camera)
  - 4.2.2 Spring Boot Deployment + HPA (auto-scaling)
  - 4.2.3 Ingress / API Gateway (Nginx)
- **4.3 Message Queue (Optional)**
  - 4.3.1 Kafka / RabbitMQ integration for high-throughput streams
  - 4.3.2 Replace synchronous HTTP with async messaging
- **4.4 Centralized Logging**
  - 4.4.1 ELK Stack (Elasticsearch + Logstash + Kibana)
  - 4.4.2 Structured JSON logging from both services
  - 4.4.3 Dashboard for incident trends & KPIs
- **4.5 Monitoring & Alerting**
  - 4.5.1 Prometheus metrics (inference latency, alert rate)
  - 4.5.2 Grafana dashboards
  - 4.5.3 PagerDuty / Slack integration for ops alerts

---

### 5.0 Quality Assurance & Acceptance
- 5.1 Functional testing (all sprint deliverables)
- 5.2 Performance benchmarking (30 FPS target)
- 5.3 Security review (API auth, data privacy)
- 5.4 User acceptance testing with security staff
- 5.5 Documentation review & sign-off
