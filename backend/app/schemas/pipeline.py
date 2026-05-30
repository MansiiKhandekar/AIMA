"""
Pipeline and Agent status Pydantic schemas.
"""
from datetime import datetime
from typing import Dict, List, Optional

from app.schemas.base import AMIABaseModel


class PipelineRunSchema(AMIABaseModel):
    id: str
    status: str
    tickers_scanned: int
    signals_found: int
    duration_ms: Optional[float] = None
    error_message: Optional[str] = None
    triggered_at: datetime
    created_at: datetime


class PipelineTriggerResponse(AMIABaseModel):
    run_id: str
    message: str
    status: str


class PipelineStatusResponse(AMIABaseModel):
    is_running: bool
    last_run_at: Optional[datetime] = None
    last_run_id: Optional[str] = None
    next_run_in_seconds: Optional[int] = None


class AgentStatusSchema(AMIABaseModel):
    name: str
    status: str          # idle | running | error
    last_run_at: Optional[datetime] = None
    last_duration_ms: Optional[float] = None
    error: Optional[str] = None


class AgentStatusResponse(AMIABaseModel):
    agents: List[AgentStatusSchema]
    pipeline_status: PipelineStatusResponse


class ConfidenceWeightSchema(AMIABaseModel):
    id: str
    version: str
    volume_weight: float
    momentum_weight: float
    sentiment_weight: float
    false_breakout_weight: float
    accuracy_on_fit: float
    signals_used_for_fit: int
    is_active: bool
    created_at: datetime
