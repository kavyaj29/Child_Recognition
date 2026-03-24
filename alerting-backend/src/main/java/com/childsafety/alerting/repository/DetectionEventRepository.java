package com.childsafety.alerting.repository;

import com.childsafety.alerting.model.AlertStatus;
import com.childsafety.alerting.model.DetectionEvent;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.util.List;

/**
 * Spring Data JPA repository for DetectionEvent entities.
 * Provides CRUD + custom queries for incident log retrieval.
 */
@Repository
public interface DetectionEventRepository extends JpaRepository<DetectionEvent, Long> {

    /** Find all events by camera ID, ordered most recent first. */
    List<DetectionEvent> findByCameraIdOrderByTimestampDesc(String cameraId);

    /** Find all unresolved isolated events. */
    List<DetectionEvent> findByIsolatedTrueAndAlertStatusNot(AlertStatus status);

    /** Find events in a time window (for dashboard / reporting). */
    List<DetectionEvent> findByTimestampBetween(Instant start, Instant end);
}
