import json
from typing import TypedDict, Any
from urllib.parse import urlparse
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .config import settings
from .search import search_web

class ResearchState(TypedDict, total=False):
    question: str
    max_sources: int
    subquestions: list[str]
    sources: list[dict]
    claims: list[dict]
    summary: str
    report: str
    limitations: list[str]
    mode: str
    error: str

def llm():
    if not settings.openai_api_key:
        return None
    kwargs = {"model": settings.openai_model, "api_key": settings.openai_api_key, "temperature": 0.1}
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return ChatOpenAI(**kwargs)

def parse_json(text: str, fallback):
    try:
        clean = text.strip().removeprefix("```json").removesuffix("```").strip()
        return json.loads(clean)
    except Exception:
        return fallback

async def researcher(state: ResearchState):
    model = llm()
    fallback = [state["question"], f"Evidências e limitações sobre: {state['question']}"]
    if model:
        prompt = [SystemMessage(content="Divida a pergunta em 3 a 5 subperguntas de pesquisa, curtas e não redundantes. Retorne somente JSON válido: {\"subquestions\":[...]}."), HumanMessage(content=state["question"])]
        data = parse_json((await model.ainvoke(prompt)).content, {"subquestions": fallback})
        questions = data.get("subquestions", fallback)[:5]
    else:
        questions = fallback
    found = []
    for query in questions:
        found.extend(await search_web(query, min(4, state["max_sources"])))
    unique = {}
    for item in found:
        if item.get("url") and item["url"] not in unique:
            unique[item["url"]] = item
    sources = list(unique.values())[:state["max_sources"]]
    for i, source in enumerate(sources, 1):
        source["id"] = f"S{i}"
        source["domain"] = urlparse(source["url"]).netloc.removeprefix("www.")
    return {"subquestions": questions, "sources": sources, "mode": "live"}

async def critic(state: ResearchState):
    sources = state.get("sources", [])
    if not sources:
        return {"claims": [], "limitations": ["A busca não retornou fontes verificáveis; nenhuma afirmação foi criada."], "error": "Nenhuma fonte encontrada."}
    model = llm()
    evidence = [{"id": s["id"], "title": s["title"], "url": s["url"], "snippet": s["snippet"][:1100]} for s in sources]
    claims = []
    limitations = []
    if model:
        prompt = [SystemMessage(content="Você é um crítico de evidências. Use APENAS os trechos fornecidos. Extraia até 7 afirmações verificáveis diretamente sustentadas pelos trechos. Cada afirmação precisa de source_ids existentes. Não complete lacunas. Retorne JSON: {\"claims\":[{\"text\":...,\"source_ids\":[...],\"confidence\":0-100,\"caveat\":...}],\"limitations\":[...]}. Quando houver discordância, reduza confiança e explique."), HumanMessage(content=json.dumps({"question":state["question"],"evidence":evidence}, ensure_ascii=False))]
        data = parse_json((await model.ainvoke(prompt)).content, {})
        valid_ids = {s["id"] for s in sources}
        claims = [c for c in data.get("claims", []) if c.get("source_ids") and set(c["source_ids"]).issubset(valid_ids)][:7]
        limitations = data.get("limitations", [])
    else:
        for source in sources[:5]:
            snippet = " ".join(source["snippet"].split())
            if len(snippet) > 35:
                claims.append({"text": snippet[:260].rstrip(" .") + ("…" if len(snippet) > 260 else "."), "source_ids": [source["id"]], "confidence": max(25, min(90, int(float(source.get("score", .5))*100))), "caveat": "Trecho do resultado de busca; consulte a página original para validar contexto e data."})
        limitations = ["Sem modelo de linguagem: os itens são trechos de resultados, não uma síntese contextual.", "A pontuação é heurística e não representa probabilidade estatística."]
    if not claims:
        limitations.append("Não foi possível extrair afirmações com suporte explícito nos trechos recebidos.")
    return {"claims": claims, "limitations": limitations}

async def writer(state: ResearchState):
    claims = state.get("claims", [])
    model = llm()
    summary = "A pesquisa não encontrou evidências suficientes para responder com segurança." if not claims else "A pesquisa encontrou evidências citáveis. Leia cada afirmação junto às fontes vinculadas e considere as limitações abaixo."
    if model and claims:
        prompt = [SystemMessage(content="Redija uma síntese concisa em português usando exclusivamente afirmações e ressalvas fornecidas. Preserve referências [S1]. Não crie novos fatos. Retorne apenas o texto."), HumanMessage(content=json.dumps({"question":state["question"],"claims":claims}, ensure_ascii=False))]
        summary = (await model.ainvoke(prompt)).content.strip()
    report = "\n\n".join(f"{c['text']} {' '.join('['+sid+']' for sid in c['source_ids'])}" for c in claims)
    return {"summary": summary, "report": report}

def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("researcher", researcher)
    graph.add_node("critic", critic)
    graph.add_node("writer", writer)
    graph.add_edge(START, "researcher")
    graph.add_edge("researcher", "critic")
    graph.add_edge("critic", "writer")
    graph.add_edge("writer", END)
    return graph.compile()

research_graph = build_graph()
