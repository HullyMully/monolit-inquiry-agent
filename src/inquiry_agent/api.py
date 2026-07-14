from fastapi import FastAPI

from .agent import InquiryAgent
from .models import InquiryRequest, InquiryResult
from .settings import Settings

settings = Settings()
agent = InquiryAgent(settings)

app = FastAPI(
    title="Monolit Inquiry Agent",
    description="Классификация и суммаризация текстовых обращений",
    version="0.1.0",
)


@app.get("/health")
async def health() -> dict[str, str | bool]:
    return {"status": "ok", "ai_enabled": settings.can_use_ai}


@app.post("/v1/process", response_model=InquiryResult)
async def process_inquiry(request: InquiryRequest) -> InquiryResult:
    return await agent.process(request)
