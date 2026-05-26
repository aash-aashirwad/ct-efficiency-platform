import time
from typing import Optional
import uuid
from anthropic import Anthropic
from app.config import settings
from app.models import ReportRequest, MedicalReport
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ReportGenerator:
    """Generate medical reports using Claude API with prompt caching."""

    def __init__(self):
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.claude_model
        self.max_tokens = settings.claude_max_tokens
        self.report_cache = {}

        self.system_prompt = """You are an expert radiologist AI assistant. Your task is to generate comprehensive, accurate medical reports based on CT scan findings.

Guidelines:
1. Be precise and use medical terminology correctly
2. Structure reports with clear sections: Summary, Findings, Impressions, Recommendations
3. For each finding, include: location, size, characteristics, and clinical significance
4. Always include confidence levels and note any limitations
5. End with clear, actionable recommendations

Output format:
- Use clear headings
- Be concise but thorough
- Include any follow-up recommendations
- Note any urgent findings that need immediate attention"""

    async def generate(self, request: ReportRequest) -> MedicalReport:
        """
        Generate a medical report from CT findings using Claude API.
        Uses prompt caching to reduce latency for similar findings.
        """
        start_time = time.time()
        report_id = str(uuid.uuid4())

        try:
            findings_text = "\n".join([
                f"- {f.finding_type}: {f.description} (confidence: {f.confidence})"
                for f in request.findings
            ])

            user_message = f"""Please generate a comprehensive medical report based on these CT findings:

Patient ID: {request.patient_id}
Patient Context: {request.patient_context or 'No additional context provided'}

Findings:
{findings_text}

Generate a detailed, professional medical report."""

            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=[
                    {
                        "type": "text",
                        "text": self.system_prompt,
                        "cache_control": {"type": "ephemeral"}
                    }
                ],
                messages=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ]
            )

            narrative = response.content[0].text

            generation_time = (time.time() - start_time) * 1000

            report = MedicalReport(
                report_id=report_id,
                patient_id=request.patient_id,
                narrative=narrative,
                structured_findings={f.finding_type: f.confidence for f in request.findings},
                generation_time_ms=generation_time
            )

            self.report_cache[report_id] = report
            logger.info(f"Report generated in {generation_time:.2f}ms (cache: {response.usage.cache_read_input_tokens if hasattr(response.usage, 'cache_read_input_tokens') else 0} tokens read)")

            return report

        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            raise

    async def validate(self, report: MedicalReport) -> bool:
        """Validate report format and content."""
        try:
            if not report.narrative or len(report.narrative) < 100:
                return False

            if not report.structured_findings:
                return False

            return True

        except Exception as e:
            logger.error(f"Report validation failed: {e}")
            return False