from fastapi import APIRouter, HTTPException
from app.modules.report_generator import ReportGenerator
from app.models import ReportRequest, MedicalReport
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)
generator = ReportGenerator()


@router.post("/generate-report", response_model=MedicalReport)
async def generate_report(request: ReportRequest):
    """
    Generate a medical report from CT findings using Claude API.
    Uses prompt caching for latency optimization.
    """
    try:
        result = await generator.generate(request)
        return result

    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate-report")
async def validate_report(report: MedicalReport):
    """Validate report format and medical content."""
    try:
        is_valid = await generator.validate(report)
        return {
            "is_valid": is_valid,
            "report_id": report.report_id
        }
    except Exception as e:
        logger.error(f"Report validation failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))