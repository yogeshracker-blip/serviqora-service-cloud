from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_requests: int
    open_requests: int
    in_progress_requests: int
    waiting_requests: int
    resolved_requests: int
    unassigned_requests: int
