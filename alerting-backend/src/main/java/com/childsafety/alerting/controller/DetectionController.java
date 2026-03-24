package com.childsafety.alerting.controller;

import com.childsafety.alerting.dto.DetectionRequest;
import com.childsafety.alerting.model.DetectionEvent;
import com.childsafety.alerting.service.AlertService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * REST controller for the Child Safety Alerting Microservice.
 *
 * Endpoints:
 *   POST /api/v1/detections         — Receive detection from Vision Engine
 *   GET  /api/v1/incidents/active    — List unresolved incidents
 *   GET  /api/v1/incidents/{camId}   — Incident history for a camera
 *   PUT  /api/v1/incidents/{id}/ack  — Acknowledge an alert
 *   PUT  /api/v1/incidents/{id}/resolve — Resolve an incident
 */
@RestController
@RequestMapping("/api/v1")
@CrossOrigin(origins = "*") // Allow Vision Engine from any host
public class DetectionController {

    private final AlertService alertService;

    public DetectionController(AlertService alertService) {
        this.alertService = alertService;
    }

    // ─────────────────────────────────────────────────────────────────
    // Detection ingestion (called by the Python Vision Engine)
    // ─────────────────────────────────────────────────────────────────

    @PostMapping("/detections")
    public ResponseEntity<DetectionEvent> receiveDetection(
            @RequestBody DetectionRequest request) {

        DetectionEvent processed = alertService.processDetection(request);
        return ResponseEntity.ok(processed);
    }

    // ─────────────────────────────────────────────────────────────────
    // Incident dashboard endpoints
    // ─────────────────────────────────────────────────────────────────

    @GetMapping("/incidents/active")
    public ResponseEntity<List<DetectionEvent>> getActiveIncidents() {
        return ResponseEntity.ok(alertService.getActiveIncidents());
    }

    @GetMapping("/incidents/{cameraId}")
    public ResponseEntity<List<DetectionEvent>> getIncidentsByCamera(
            @PathVariable String cameraId) {
        return ResponseEntity.ok(alertService.getIncidentsByCamera(cameraId));
    }

    @PutMapping("/incidents/{id}/ack")
    public ResponseEntity<DetectionEvent> acknowledgeAlert(@PathVariable Long id) {
        return ResponseEntity.ok(alertService.acknowledgeAlert(id));
    }

    @PutMapping("/incidents/{id}/resolve")
    public ResponseEntity<DetectionEvent> resolveIncident(@PathVariable Long id) {
        return ResponseEntity.ok(alertService.resolveIncident(id));
    }
}
