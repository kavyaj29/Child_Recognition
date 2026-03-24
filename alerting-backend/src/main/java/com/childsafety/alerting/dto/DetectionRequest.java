package com.childsafety.alerting.dto;

import java.util.List;

/**
 * Incoming DTO from the Python Vision Engine.
 * Maps directly to the JSON payload structure.
 *
 * Example JSON:
 * {
 *   "camera_id": "CAM-01",
 *   "timestamp": 1711281600.0,
 *   "child_bbox": [120, 300, 200, 520],
 *   "nearest_adult_distance": 450.5,
 *   "isolated": true,
 *   "isolation_start": 1711281595.0
 * }
 */
public class DetectionRequest {

    private String camera_id;
    private double timestamp;
    private List<Integer> child_bbox;
    private Double nearest_adult_distance;
    private boolean isolated;
    private Double isolation_start;

    // ── Getters & Setters ──

    public String getCamera_id() { return camera_id; }
    public void setCamera_id(String camera_id) { this.camera_id = camera_id; }

    public double getTimestamp() { return timestamp; }
    public void setTimestamp(double timestamp) { this.timestamp = timestamp; }

    public List<Integer> getChild_bbox() { return child_bbox; }
    public void setChild_bbox(List<Integer> child_bbox) { this.child_bbox = child_bbox; }

    public Double getNearest_adult_distance() { return nearest_adult_distance; }
    public void setNearest_adult_distance(Double nearest_adult_distance) {
        this.nearest_adult_distance = nearest_adult_distance;
    }

    public boolean isIsolated() { return isolated; }
    public void setIsolated(boolean isolated) { this.isolated = isolated; }

    public Double getIsolation_start() { return isolation_start; }
    public void setIsolation_start(Double isolation_start) {
        this.isolation_start = isolation_start;
    }
}
