package com.childsafety.alerting.service;

import com.childsafety.alerting.dto.DetectionRequest;
import com.childsafety.alerting.model.AlertStatus;
import com.childsafety.alerting.model.DetectionEvent;
import com.childsafety.alerting.repository.DetectionEventRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Core service that:
 *   1. Receives detection payloads from the Vision Engine.
 *   2. Tracks isolation duration per camera-child pair.
 *   3. Triggers alerts when isolation exceeds the configurable threshold.
 *   4. Persists every detection as an incident log entry.
 */
@Service
public class AlertService {

    private static final Logger log = LoggerFactory.getLogger(AlertService.class);

    /** Duration (seconds) a child must be isolated before an alert fires. */
    private static final double ISOLATION_THRESHOLD_S = 5.0;

    private final DetectionEventRepository repository;

    /**
     * In-memory isolation timers.
     * Key = "cameraId::bboxSignature"  →  Value = epoch millis when isolation started.
     *
     * In production, this should be replaced with Redis or a distributed cache
     * to support horizontal scaling across multiple Spring Boot instances.
     */
    private final Map<String, Long> isolationTimers = new ConcurrentHashMap<>();

    public AlertService(DetectionEventRepository repository) {
        this.repository = repository;
    }

    /**
     * Process an incoming detection from the Vision Engine.
     *
     * @param request the detection payload
     * @return the persisted DetectionEvent with updated alert status
     */
    public DetectionEvent processDetection(DetectionRequest request) {

        // ── Map DTO → Entity ──
        DetectionEvent event = new DetectionEvent();
        event.setCameraId(request.getCamera_id());
        event.setTimestamp(Instant.ofEpochSecond((long) request.getTimestamp()));
        event.setChildBbox(request.getChild_bbox().toString());
        event.setNearestAdultDistance(request.getNearest_adult_distance());
        event.setIsolated(request.isIsolated());
        event.setIsolationStart(request.getIsolation_start());

        // ── Isolation timer logic ──
        String timerKey = request.getCamera_id() + "::" + request.getChild_bbox();

        if (request.isIsolated()) {
            long now = System.currentTimeMillis();
            Long started = isolationTimers.putIfAbsent(timerKey, now);

            double elapsed = (started != null)
                    ? (now - started) / 1000.0
                    : 0.0;

            if (elapsed >= ISOLATION_THRESHOLD_S) {
                // ── ALERT TRIGGERED ──
                event.setAlertStatus(AlertStatus.SENT);
                dispatchAlert(event);
                isolationTimers.remove(timerKey); // reset after alert
            } else {
                event.setAlertStatus(AlertStatus.PENDING);
            }
        } else {
            // Child is near an adult → clear any running timer
            isolationTimers.remove(timerKey);
            event.setAlertStatus(AlertStatus.RESOLVED);
        }

        // ── Persist to database ──
        DetectionEvent saved = repository.save(event);
        log.info("Detection processed: camera={}, isolated={}, status={}",
                saved.getCameraId(), saved.isIsolated(), saved.getAlertStatus());

        return saved;
    }

    /**
     * Dispatch alert to security personnel.
     * In a real system this would integrate with:
     *   - Email (JavaMailSender)
     *   - SMS (Twilio / AWS SNS)
     *   - Push notifications (Firebase)
     *   - Physical alarm trigger
     */
    private void dispatchAlert(DetectionEvent event) {
        log.warn("🚨 SECURITY ALERT: Unaccompanied child detected! " +
                 "Camera={}, BBox={}, Distance to nearest adult={}px",
                event.getCameraId(),
                event.getChildBbox(),
                event.getNearestAdultDistance());

        // TODO: Integrate actual notification channel
        //   mailService.sendAlert(event);
        //   smsService.sendAlert(event);
    }

    /** Retrieve all unresolved incidents. */
    public List<DetectionEvent> getActiveIncidents() {
        return repository.findByIsolatedTrueAndAlertStatusNot(AlertStatus.RESOLVED);
    }

    /** Retrieve incident history for a specific camera. */
    public List<DetectionEvent> getIncidentsByCamera(String cameraId) {
        return repository.findByCameraIdOrderByTimestampDesc(cameraId);
    }

    /** Acknowledge an alert (security guard marks it as seen). */
    public DetectionEvent acknowledgeAlert(Long eventId) {
        DetectionEvent event = repository.findById(eventId)
                .orElseThrow(() -> new RuntimeException("Event not found: " + eventId));
        event.setAlertStatus(AlertStatus.ACKNOWLEDGED);
        return repository.save(event);
    }

    /** Resolve an incident (child reunited with guardian). */
    public DetectionEvent resolveIncident(Long eventId) {
        DetectionEvent event = repository.findById(eventId)
                .orElseThrow(() -> new RuntimeException("Event not found: " + eventId));
        event.setAlertStatus(AlertStatus.RESOLVED);
        return repository.save(event);
    }
}
