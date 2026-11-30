from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .graph import research_graph
from .schemas import ResearchRequest, ResearchResponse
from .config import settings

app = FastAPI(title="Ara 23 Research API", version="1.0.0", description="Pesquisa assistida com citações ligadas às evidências coletadas.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
async def health():
    return {"status":"ok", "search_configured": bool(settings.tavily_api_key or settings.serper_api_key), "model_configured": bool(settings.openai_api_key)}

@app.post("/api/research", response_model=ResearchResponse)
async def research(request: ResearchRequest):
    try:
        state = await research_graph.ainvoke({"question":request.question, "max_sources":request.max_sources})
        sources = state.get("sources", [])
        claims = state.get("claims", [])
        source_map = {s["id"]:s for s in sources}
        for source in sources:
            source["evidence_note"] = "Trecho coletado pela busca; relevância não confirma a veracidade da página."
        for claim in claims:
            score = int(claim.get("confidence", 0))
            claim["confidence"] = score
            claim["confidence_label"] = "Alta" if score >= 75 else "Média" if score >= 50 else "Baixa"
        return ResearchResponse(question=request.question, summary=state.get("summary", ""), report=state.get("report", ""), subquestions=state.get("subquestions", []), claims=claims, sources=sources, limitations=state.get("limitations", []), mode=state.get("mode", "live"))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
