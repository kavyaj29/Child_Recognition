package com.childsafety.alerting.model;

import jakarta.persistence.*;
import java.time.Instant;
import java.util.List;

/**
 * Represents a detection event received from the Python Vision Engine.
 * Persisted to the database as an incident log entry.
 */
@Entity
@Table(name = "detection_events")
public class DetectionEvent {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String cameraId;

    @Column(nullable = false)
    private Instant timestamp;

    /** Child bounding box coordinates [x1, y1, x2, y2] stored as CSV */
    @Column(nullable = false)
    private String childBbox;

    /** Pixel distance to the nearest adult (null = no adults in frame) */
    private Double nearestAdultDistance;

    /** Whether the child is classified as isolated */
    @Column(nullable = false)
    private boolean isolated;

    /** Epoch seconds when isolation was first detected */
    private Double isolationStart;

    /** Alert status: PENDING, SENT, ACKNOWLEDGED, RESOLVED */
    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private AlertStatus alertStatus = AlertStatus.PENDING;

    // ── Getters & Setters ──

    public Long getId() { return id; }

    public String getCameraId() { return cameraId; }
    public void setCameraId(String cameraId) { this.cameraId = cameraId; }

    public Instant getTimestamp() { return timestamp; }
    public void setTimestamp(Instant timestamp) { this.timestamp = timestamp; }

    public String getChildBbox() { return childBbox; }
    public void setChildBbox(String childBbox) { this.childBbox = childBbox; }

    public Double getNearestAdultDistance() { return nearestAdultDistance; }
    public void setNearestAdultDistance(Double nearestAdultDistance) {
        this.nearestAdultDistance = nearestAdultDistance;
    }

    public boolean isIsolated() { return isolated; }
    public void setIsolated(boolean isolated) { this.isolated = isolated; }

    public Double getIsolationStart() { return isolationStart; }
    public void setIsolationStart(Double isolationStart) { this.isolationStart = isolationStart; }

    public AlertStatus getAlertStatus() { return alertStatus; }
    public void setAlertStatus(AlertStatus alertStatus) { this.alertStatus = alertStatus; }
}
