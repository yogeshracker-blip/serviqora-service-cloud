from fastapi import APIRouter

router = APIRouter(prefix="/modules", tags=["Platform Modules"])

MODULES = [
    {
        "name": "Serviqora Request",
        "slug": "request",
        "status": "available",
        "description": "Customer requests, agent queues, workflow, comments, and audit history.",
    },
    {
        "name": "Serviqora Incident",
        "slug": "incident",
        "status": "foundation",
        "description": "Incident and major-incident operating model.",
    },
    {
        "name": "Serviqora Change",
        "slug": "change",
        "status": "roadmap",
        "description": "Risk-aware change planning, approvals, and scheduling.",
    },
    {
        "name": "Serviqora Assets",
        "slug": "assets",
        "status": "roadmap",
        "description": "Assets, configuration items, relationships, and lifecycle.",
    },
    {
        "name": "Serviqora Automate",
        "slug": "automate",
        "status": "foundation",
        "description": "Event-driven rules and workflow automation foundation.",
    },
    {
        "name": "Serviqora AI",
        "slug": "ai",
        "status": "roadmap",
        "description": "AI-assisted triage, summarization, knowledge, and AIOps.",
    },
    {
        "name": "Serviqora Knowledge",
        "slug": "knowledge",
        "status": "roadmap",
        "description": "Knowledge authoring, search, recommendations, and deflection.",
    },
    {
        "name": "Serviqora Status",
        "slug": "status",
        "status": "roadmap",
        "description": "Public service status, incidents, components, and subscriptions.",
    },
]


@router.get("")
async def list_modules() -> list[dict[str, str]]:
    return MODULES
