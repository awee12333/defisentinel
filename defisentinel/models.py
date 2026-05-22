from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime
import uuid

RiskLevel = Literal["critical", "high", "medium", "low", "safe"]

class Protocol(BaseModel):
    name: str
    chain: str = "ethereum"
    tvl: float = 0.0
    category: str = "defi"  # lending, dex, bridge, yield, etc.

class RiskFactor(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    protocol: str
    category: str  # smart_contract, liquidity, oracle, governance, market
    title: str
    description: str
    severity: RiskLevel
    score: float = 0.0  # 0-100
    confidence: float = 0.8
    agent_source: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class RiskAssessment(BaseModel):
    run_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:16])
    protocol: str
    overall_score: float = 0.0  # 0-100 (higher = riskier)
    risk_level: RiskLevel = "safe"
    factors: list[RiskFactor] = []
    summary: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Alert(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    protocol: str
    risk_level: RiskLevel
    title: str
    description: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TokenUsage(BaseModel):
    agent_name: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    model: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
