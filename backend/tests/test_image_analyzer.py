import pytest
import io
from PIL import Image
import numpy as np
from app.modules.image_analyzer import ImageAnalyzer


@pytest.fixture
def analyzer():
    return ImageAnalyzer()


@pytest.fixture
def sample_image():
    """Create a simple test image."""
    img_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes


@pytest.mark.asyncio
async def test_image_analysis(analyzer, sample_image):
    """Test image analysis functionality."""
    result = await analyzer.analyze(sample_image)

    assert result.image_id is not None
    assert result.findings is not None
    assert len(result.findings) > 0
    assert result.processing_time_ms > 0


@pytest.mark.asyncio
async def test_image_load(analyzer, sample_image):
    """Test image loading."""
    image = analyzer._load_image(sample_image)
    assert image is not None
    assert len(image.shape) == 2  # Grayscale


@pytest.mark.asyncio
async def test_feature_extraction(analyzer):
    """Test feature extraction."""
    test_image = np.random.rand(100, 100)
    features = analyzer._extract_features(test_image)

    assert features is not None
    assert len(features) > 0


@pytest.mark.asyncio
async def test_finding_detection(analyzer):
    """Test finding detection."""
    # Create a test image with high variance
    test_image = np.ones((100, 100)) * 255
    test_image[40:60, 40:60] = 0

    features = analyzer._extract_features(test_image)
    findings = analyzer._detect_findings(features)

    assert len(findings) > 0
    assert any(f.confidence > 0 for f in findings)