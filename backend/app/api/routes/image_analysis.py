from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import io
from app.modules.image_analyzer import ImageAnalyzer
from app.models import ImageAnalysisResponse
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)
analyzer = ImageAnalyzer()


@router.post("/analyze-image", response_model=ImageAnalysisResponse)
async def analyze_image(file: UploadFile = File(...)):
    """
    Analyze CT image and extract findings.
    Expects DICOM or standard image format (PNG, JPG).
    """
    try:
        contents = await file.read()
        image_data = io.BytesIO(contents)

        result = await analyzer.analyze(image_data)
        return result

    except Exception as e:
        logger.error(f"Image analysis failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze-batch")
async def analyze_batch(files: List[UploadFile] = File(...)):
    """Analyze multiple CT images in batch."""
    try:
        results = []
        for file in files:
            contents = await file.read()
            image_data = io.BytesIO(contents)
            result = await analyzer.analyze(image_data)
            results.append(result)

        return {
            "batch_id": "batch_001",
            "total_images": len(files),
            "results": results
        }

    except Exception as e:
        logger.error(f"Batch analysis failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))