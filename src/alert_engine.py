"""Alert generation and risk scoring engine."""

from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

from .models import SecurityEvent, AnomalyScore, Alert, Severity
from .utils import get_logger


class AlertEngine:
    """
    Alert generation and risk scoring engine.

    Combines anomaly scores from multiple detection methods
    and generates prioritized security alerts.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize alert engine.

        Args:
            config: Configuration dictionary with scoring weights and thresholds
        """
        self.config = config
        self.logger = get_logger("AlertEngine")

        # Scoring weights for different detection methods
        self.weights = config.get('weights', {
            'isolation_forest': 0.4,
            'statistical': 0.3,
            'clustering': 0.3
        })

        # Severity thresholds
        self.thresholds = config.get('thresholds', {
            'critical': 0.9,
            'high': 0.75,
            'medium': 0.5,
            'low': 0.25
        })

        # Alert rate limiting
        self.rate_limiting_enabled = config.get('rate_limiting', {}).get('enabled', True)
        self.max_alerts_per_minute = config.get('rate_limiting', {}).get('max_alerts_per_minute', 100)

        self.recent_alerts: List[Alert] = []

    def calculate_risk_score(
        self,
        event: SecurityEvent,
        anomaly_scores: List[AnomalyScore]
    ) -> float:
        """
        Calculate composite risk score from multiple anomaly scores.

        Args:
            event: Security event
            anomaly_scores: List of scores from different detection methods

        Returns:
            Composite risk score (0-1)
        """
        if not anomaly_scores:
            return 0.0

        # Create score dictionary by method
        scores_by_method = {score.method: score for score in anomaly_scores}

        weighted_sum = 0.0
        total_weight = 0.0

        for method, weight in self.weights.items():
            # Match method name (case-insensitive partial match)
            matching_score = None
            for score_method, score in scores_by_method.items():
                if method.lower() in score_method.lower():
                    matching_score = score
                    break

            if matching_score:
                # Weight by both configured weight and confidence
                effective_weight = weight * matching_score.confidence
                weighted_sum += matching_score.score * effective_weight
                total_weight += effective_weight

        if total_weight == 0:
            # Fallback to simple average
            return sum(s.score for s in anomaly_scores) / len(anomaly_scores)

        base_score = weighted_sum / total_weight

        # Apply multipliers based on event context
        multiplier = 1.0

        # Higher criticality assets get score boost
        if event.asset_criticality == 'critical':
            multiplier *= 1.3
        elif event.asset_criticality == 'high':
            multiplier *= 1.15

        # Threat intel matches get significant boost
        if event.threat_intel_match:
            multiplier *= 1.5

        # Failed logins are more suspicious
        if event.failed_login_count and event.failed_login_count > 3:
            multiplier *= 1.2

        final_score = min(base_score * multiplier, 1.0)

        return final_score

    def determine_severity(self, risk_score: float) -> Severity:
        """
        Determine alert severity based on risk score.

        Args:
            risk_score: Composite risk score (0-1)

        Returns:
            Severity level
        """
        if risk_score >= self.thresholds['critical']:
            return Severity.CRITICAL
        elif risk_score >= self.thresholds['high']:
            return Severity.HIGH
        elif risk_score >= self.thresholds['medium']:
            return Severity.MEDIUM
        elif risk_score >= self.thresholds['low']:
            return Severity.LOW
        else:
            return Severity.INFO

    def generate_alert(
        self,
        event: SecurityEvent,
        anomaly_scores: List[AnomalyScore],
        mitre_mapping: Optional[Dict[str, List[str]]] = None
    ) -> Optional[Alert]:
        """
        Generate security alert from anomaly detection results.

        Args:
            event: Security event
            anomaly_scores: List of anomaly scores
            mitre_mapping: Optional MITRE ATT&CK mapping

        Returns:
            Alert object or None if below threshold
        """
        risk_score = self.calculate_risk_score(event, anomaly_scores)

        # Only generate alerts above low threshold
        if risk_score < self.thresholds['low']:
            return None

        # Rate limiting check
        if self.rate_limiting_enabled:
            if len(self.recent_alerts) >= self.max_alerts_per_minute:
                self.logger.warning(f"Rate limit reached: {self.max_alerts_per_minute} alerts/min")
                return None

        severity = self.determine_severity(risk_score)

        # Generate alert title and description
        title, description = self._generate_alert_content(event, anomaly_scores, risk_score)

        # MITRE ATT&CK mapping
        mitre_tactics = []
        mitre_techniques = []

        if mitre_mapping:
            mitre_tactics = mitre_mapping.get('tactics', [])
            mitre_techniques = mitre_mapping.get('techniques', [])
        else:
            # Basic mapping based on event category
            mitre_tactics, mitre_techniques = self._basic_mitre_mapping(event)

        alert = Alert(
            alert_id=str(uuid.uuid4()),
            timestamp=datetime.utcnow(),
            event=event,
            severity=severity,
            risk_score=risk_score,
            anomaly_scores=anomaly_scores,
            title=title,
            description=description,
            mitre_tactics=mitre_tactics,
            mitre_techniques=mitre_techniques,
            status="new"
        )

        self.recent_alerts.append(alert)

        self.logger.info(f"Generated {severity.value.upper()} alert: {title} (score: {risk_score:.2f})")

        return alert

    def _generate_alert_content(
        self,
        event: SecurityEvent,
        anomaly_scores: List[AnomalyScore],
        risk_score: float
    ) -> tuple[str, str]:
        """Generate alert title and description."""

        # Identify primary anomaly indicator
        top_score = max(anomaly_scores, key=lambda x: x.score)

        # Build title
        title_parts = []

        if event.category.value == "authentication":
            if event.failed_login_count and event.failed_login_count > 0:
                title_parts.append("Suspicious Authentication Activity")
            else:
                title_parts.append("Anomalous Login Pattern")
        elif event.category.value == "network":
            title_parts.append("Unusual Network Behavior")
        elif event.category.value == "process":
            title_parts.append("Suspicious Process Activity")
        else:
            title_parts.append(f"Anomalous {event.category.value.title()} Activity")

        if event.user:
            title_parts.append(f"for user {event.user}")
        elif event.hostname:
            title_parts.append(f"on host {event.hostname}")

        title = " ".join(title_parts)

        # Build description
        description_parts = [
            f"Anomaly detected with risk score {risk_score:.2f}.",
            f"Primary detection method: {top_score.method} (score: {top_score.score:.2f}).",
        ]

        if event.source_ip:
            description_parts.append(f"Source IP: {event.source_ip}.")

        if event.destination_ip:
            description_parts.append(f"Destination IP: {event.destination_ip}.")

        if event.threat_intel_match:
            description_parts.append("⚠️  Matches threat intelligence indicators.")

        if event.asset_criticality in ['high', 'critical']:
            description_parts.append(f"Affected asset criticality: {event.asset_criticality.upper()}.")

        # Add anomaly details
        anomaly_details = []
        for score in anomaly_scores:
            if score.score > 0.5:
                details = score.details
                if 'num_anomalous_features' in details:
                    anomaly_details.append(
                        f"{score.method}: {details['num_anomalous_features']} anomalous features"
                    )
                elif 'is_anomaly' in details and details['is_anomaly']:
                    anomaly_details.append(f"{score.method}: flagged as anomaly")

        if anomaly_details:
            description_parts.append("Detection details: " + "; ".join(anomaly_details) + ".")

        description = " ".join(description_parts)

        return title, description

    def _basic_mitre_mapping(self, event: SecurityEvent) -> tuple[List[str], List[str]]:
        """Basic MITRE ATT&CK mapping based on event category."""

        mapping = {
            EventCategory.AUTHENTICATION: {
                'tactics': ['Credential Access', 'Initial Access'],
                'techniques': ['T1110']  # Brute Force
            },
            EventCategory.NETWORK: {
                'tactics': ['Command and Control', 'Exfiltration'],
                'techniques': ['T1071', 'T1041']  # Application Layer Protocol, Exfiltration Over C2
            },
            EventCategory.PROCESS: {
                'tactics': ['Execution', 'Defense Evasion'],
                'techniques': ['T1059', 'T1036']  # Command Scripting, Masquerading
            },
            EventCategory.FILE: {
                'tactics': ['Collection', 'Impact'],
                'techniques': ['T1005', 'T1486']  # Data from Local System, Encryption
            },
            EventCategory.DNS: {
                'tactics': ['Command and Control'],
                'techniques': ['T1071.004']  # DNS
            }
        }

        category_mapping = mapping.get(event.category, {'tactics': [], 'techniques': []})

        return category_mapping['tactics'], category_mapping['techniques']

    def clear_recent_alerts(self) -> None:
        """Clear recent alerts cache (for rate limiting)."""
        self.recent_alerts.clear()

    def get_alert_statistics(self) -> Dict[str, Any]:
        """Get statistics about generated alerts."""
        if not self.recent_alerts:
            return {
                'total_alerts': 0,
                'by_severity': {}
            }

        by_severity = {}
        for alert in self.recent_alerts:
            severity = alert.severity.value
            by_severity[severity] = by_severity.get(severity, 0) + 1

        return {
            'total_alerts': len(self.recent_alerts),
            'by_severity': by_severity,
            'average_risk_score': sum(a.risk_score for a in self.recent_alerts) / len(self.recent_alerts)
        }


from .models.event import EventCategory
