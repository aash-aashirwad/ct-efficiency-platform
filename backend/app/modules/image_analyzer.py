import time
import io
from typing import List, Optional
import cv2
import numpy as np
from PIL import Image
from sklearn.preprocessing import StandardScaler
from app.utils.logger import get_logger
from app.models import ImageAnalysisResponse, FindingItem

logger = get_logger(__name__)


class ImageAnalyzer:
    """CT image analyzer using scikit-learn for feature extraction."""

    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_cache = {}

    async def analyze(self, image_data: io.BytesIO) -> ImageAnalysisResponse:
        """
        Analyze CT image and extract findings.

        Process:
        1. Load and preprocess image
        2. Extract texture and statistical features
        3. Detect anomalies
        """
        start_time = time.time()

        try:
            image = self._load_image(image_data)
            features = self._extract_features(image)
            findings = self._detect_findings(features)

            processing_time = (time.time() - start_time) * 1000

            return ImageAnalysisResponse(
                image_id=f"img_{int(time.time() * 1000)}",
                findings=findings,
                processing_time_ms=processing_time,
                feature_vector_size=len(features) if features is not None else 0
            )

        except Exception as e:
            logger.error(f"Image analysis error: {e}")
            raise

    def _load_image(self, image_data: io.BytesIO) -> np.ndarray:
        """Load image from bytes (handles DICOM, PNG, JPG)."""
        try:
            image = Image.open(image_data)
            img_array = np.array(image)

            if len(img_array.shape) == 3:
                img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

            return img_array.astype(np.float32)

        except Exception as e:
            logger.error(f"Failed to load image: {e}")
            raise ValueError("Invalid image format")

    def _extract_features(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Extract statistical and texture features from image.
        Uses scikit-learn compatible features for low latency.
        """
        try:
            features = []

            # Statistical features
            features.extend([
                np.mean(image),
                np.std(image),
                np.var(image),
                np.median(image),
                np.percentile(image, 25),
                np.percentile(image, 75),
            ])

            # Edge detection (Sobel)
            sobelx = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
            sobely = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)
            features.extend([
                np.mean(sobelx),
                np.std(sobelx),
                np.mean(sobely),
                np.std(sobely),
            ])

            # Histogram features
            hist, _ = np.histogram(image, bins=32)
            features.extend(hist[:16])

            return np.array(features)

        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            return None

    def _detect_findings(self, features: Optional[np.ndarray]) -> List[FindingItem]:
        """
        Detect abnormalities based on extracted features.
        Simple rule-based detection for MVP.
        """
        findings = []

        if features is None or len(features) == 0:
            return findings

        mean_intensity = features[0]
        std_intensity = features[1]
        variance = features[2]

        if variance > 500:
            findings.append(FindingItem(
                finding_type="high_variance",
                confidence=0.75,
                description="High intensity variance detected"
            ))

        if mean_intensity < 50:
            findings.append(FindingItem(
                finding_type="low_density",
                confidence=0.6,
                description="Low density region detected"
            ))

        if std_intensity > 100:
            findings.append(FindingItem(
                finding_type="edge_detection",
                confidence=0.65,
                description="Significant edges detected"
            ))

        return findings if findings else [
            FindingItem(
                finding_type="normal",
                confidence=0.9,
                description="No abnormalities detected"
            )
        ]