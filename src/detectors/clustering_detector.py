"""Clustering-based anomaly detector."""

from typing import List, Dict, Any
import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import pairwise_distances

from .base_detector import BaseDetector
from ..models import SecurityEvent, AnomalyScore


class ClusteringDetector(BaseDetector):
    """
    Anomaly detector using clustering algorithms.

    Detects anomalies as:
    - Outliers (points not belonging to any cluster in DBSCAN)
    - Points far from cluster centroids (KMeans)
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Clustering detector.

        Args:
            config: Configuration dictionary with keys:
                - algorithm: 'dbscan' or 'kmeans'
                - dbscan_eps: DBSCAN epsilon parameter
                - dbscan_min_samples: Minimum samples for DBSCAN core point
                - kmeans_n_clusters: Number of clusters for KMeans
        """
        super().__init__("Clustering", config)

        self.algorithm = config.get('algorithm', 'dbscan').lower()
        self.dbscan_eps = config.get('dbscan_eps', 0.5)
        self.dbscan_min_samples = config.get('dbscan_min_samples', 5)
        self.kmeans_n_clusters = config.get('kmeans_n_clusters', 5)

        self.scaler = StandardScaler()
        self.cluster_model = None
        self.cluster_centers = None
        self.cluster_distances = None  # Distribution of distances to centroids

    def train(self, events: List[SecurityEvent]) -> None:
        """
        Train clustering model on historical events.

        Args:
            events: List of security events (normal baseline)
        """
        if len(events) < 10:
            raise ValueError(f"Need at least 10 events for training, got {len(events)}")

        self.logger.info(f"Training {self.algorithm.upper()} clustering on {len(events)} events")

        # Extract features
        X = self.extract_features(events)
        X_scaled = self.scaler.fit_transform(X)

        if self.algorithm == 'dbscan':
            self.cluster_model = DBSCAN(
                eps=self.dbscan_eps,
                min_samples=self.dbscan_min_samples,
                n_jobs=-1
            )
            labels = self.cluster_model.fit_predict(X_scaled)

            # Calculate cluster centers for labeled points
            unique_labels = set(labels)
            unique_labels.discard(-1)  # Remove noise label

            if len(unique_labels) == 0:
                self.logger.warning("No clusters found! All points classified as noise. Adjusting eps...")
                # Retry with larger eps
                self.dbscan_eps *= 2
                self.cluster_model = DBSCAN(
                    eps=self.dbscan_eps,
                    min_samples=max(2, self.dbscan_min_samples // 2),
                    n_jobs=-1
                )
                labels = self.cluster_model.fit_predict(X_scaled)
                unique_labels = set(labels)
                unique_labels.discard(-1)

            self.cluster_centers = {}
            for label in unique_labels:
                cluster_points = X_scaled[labels == label]
                self.cluster_centers[label] = np.mean(cluster_points, axis=0)

            noise_count = sum(1 for l in labels if l == -1)
            self.logger.info(f"DBSCAN found {len(unique_labels)} clusters, {noise_count} noise points")

        elif self.algorithm == 'kmeans':
            self.cluster_model = KMeans(
                n_clusters=self.kmeans_n_clusters,
                random_state=42,
                n_init=10
            )
            labels = self.cluster_model.fit_predict(X_scaled)
            self.cluster_centers = {i: center for i, center in enumerate(self.cluster_model.cluster_centers_)}

            self.logger.info(f"KMeans created {self.kmeans_n_clusters} clusters")

        else:
            raise ValueError(f"Unknown clustering algorithm: {self.algorithm}")

        # Calculate distance statistics for anomaly scoring
        self._calculate_distance_stats(X_scaled, labels)

        self.is_trained = True

        from datetime import datetime
        self.training_timestamp = datetime.utcnow()

    def _calculate_distance_stats(self, X_scaled: np.ndarray, labels: np.ndarray) -> None:
        """Calculate distance statistics for anomaly scoring."""
        distances = []

        for i, point in enumerate(X_scaled):
            label = labels[i]

            if label == -1:  # Noise point in DBSCAN
                # Find distance to nearest cluster center
                if self.cluster_centers:
                    min_dist = min(
                        np.linalg.norm(point - center)
                        for center in self.cluster_centers.values()
                    )
                    distances.append(min_dist)
            else:
                # Distance to own cluster center
                center = self.cluster_centers.get(label)
                if center is not None:
                    dist = np.linalg.norm(point - center)
                    distances.append(dist)

        if distances:
            self.cluster_distances = {
                'mean': np.mean(distances),
                'std': np.std(distances),
                'median': np.median(distances),
                '95th_percentile': np.percentile(distances, 95),
                '99th_percentile': np.percentile(distances, 99)
            }
        else:
            self.cluster_distances = {
                'mean': 0, 'std': 1, 'median': 0,
                '95th_percentile': 1, '99th_percentile': 1
            }

    def detect(self, events: List[SecurityEvent]) -> List[AnomalyScore]:
        """
        Detect anomalies using clustering.

        Args:
            events: List of security events to analyze

        Returns:
            List of anomaly scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before detection")

        if not events:
            return []

        # Extract features
        X = self.extract_features(events)
        X = self._validate_features(X)
        X_scaled = self.scaler.transform(X)

        scores = []

        for i, point in enumerate(X_scaled):
            if self.algorithm == 'dbscan':
                # For DBSCAN, calculate distance to nearest cluster center
                if self.cluster_centers:
                    distances_to_clusters = {
                        label: np.linalg.norm(point - center)
                        for label, center in self.cluster_centers.items()
                    }
                    min_label = min(distances_to_clusters, key=distances_to_clusters.get)
                    min_distance = distances_to_clusters[min_label]
                    assigned_cluster = min_label
                else:
                    min_distance = 0
                    assigned_cluster = -1

            elif self.algorithm == 'kmeans':
                # Predict cluster assignment
                assigned_cluster = self.cluster_model.predict([point])[0]
                center = self.cluster_centers[assigned_cluster]
                min_distance = np.linalg.norm(point - center)

            # Normalize distance to anomaly score
            if self.cluster_distances['std'] > 0:
                # Z-score based on distance distribution
                z_score = (min_distance - self.cluster_distances['mean']) / self.cluster_distances['std']
                normalized_score = min(max(z_score / 3.0, 0.0), 1.0)  # Cap at 3 std devs
            else:
                normalized_score = 0.0

            # Also check against percentile thresholds
            percentile_score = 0.0
            if min_distance > self.cluster_distances['99th_percentile']:
                percentile_score = 1.0
            elif min_distance > self.cluster_distances['95th_percentile']:
                percentile_score = 0.7

            # Combine z-score and percentile score
            final_score = max(normalized_score, percentile_score)

            # Confidence based on how clear the outlier is
            confidence = min(min_distance / self.cluster_distances['95th_percentile'], 1.0) if self.cluster_distances['95th_percentile'] > 0 else 0.0

            score = AnomalyScore(
                method=self.name,
                score=float(final_score),
                confidence=float(confidence),
                details={
                    'assigned_cluster': int(assigned_cluster) if assigned_cluster != -1 else None,
                    'distance_to_center': float(min_distance),
                    'is_noise': assigned_cluster == -1,
                    'baseline_95th_percentile': float(self.cluster_distances['95th_percentile']),
                    'algorithm': self.algorithm
                }
            )
            scores.append(score)

        anomaly_count = sum(1 for s in scores if s.score > 0.5)
        self.logger.info(f"Detected {anomaly_count}/{len(events)} clustering anomalies")

        return scores

    def get_cluster_summary(self) -> Dict[str, Any]:
        """
        Get summary of clustering results.

        Returns:
            Dictionary with cluster information
        """
        if not self.is_trained:
            return {}

        return {
            'algorithm': self.algorithm,
            'num_clusters': len(self.cluster_centers) if self.cluster_centers else 0,
            'distance_stats': self.cluster_distances,
            'training_timestamp': self.training_timestamp.isoformat() if self.training_timestamp else None
        }
