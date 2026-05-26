from pydantic import BaseModel
from typing import Optional


class FindingItem(BaseModel):
    finding_type: str
    confidence: float
    description: Optional[str] = None


class ImageAnalysisResponse(BaseModel):
    image_id: str
    findings: list[FindingItem]
    processing_time_ms: float
    feature_vector_size: Optional[int] = None


class Finding(BaseModel):
    finding_type: str
    description: str
    confidence: float


class ReportRequest(BaseModel):
    patient_id: str
    findings: list[Finding]
    patient_context: Optional[str] = None


class MedicalReport(BaseModel):
    report_id: str
    patient_id: str
    narrative: str
    structured_findings: dict
    generation_time_ms: float