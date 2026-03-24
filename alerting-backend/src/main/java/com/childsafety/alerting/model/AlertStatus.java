package com.childsafety.alerting.model;

/**
 * Lifecycle status of a security alert.
 */
public enum AlertStatus {
    /** Detection received, alert not yet triggered */
    PENDING,
    /** Alert has been dispatched (email / SMS / push) */
    SENT,
    /** Security personnel acknowledged the alert */
    ACKNOWLEDGED,
    /** Incident resolved (child reunited with guardian) */
    RESOLVED
}
