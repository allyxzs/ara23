from pydantic import BaseModel, Field

class ResearchRequest(BaseModel):
    question: str = Field(min_length=8, max_length=1200)
    max_sources: int = Field(default=6, ge=3, le=12)

class Source(BaseModel):
    id: str
    title: str
    url: str
    snippet: str
    domain: str
    score: float = 0
    evidence_note: str = ""

class Claim(BaseModel):
    text: str
    source_ids: list[str] = []
    confidence: int = 0
    confidence_label: str = "Baixa"
    caveat: str = ""

class ResearchResponse(BaseModel):
    question: str
    summary: str
    report: str
    subquestions: list[str]
    claims: list[Claim]
    sources: list[Source]
    limitations: list[str]
    mode: str
