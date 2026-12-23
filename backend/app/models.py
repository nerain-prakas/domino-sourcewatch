from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


RequirementStatus = Literal[
    "confirmed", "rejected", "unknown", "needs_review", "unavailable"
]


class ApplicationCreate(BaseModel):
    name: str = Field(min_length=1)
    organization: str = Field(min_length=1)
    deadline: date
    timezone: str = Field(min_length=1)


class ApplicationRecord(ApplicationCreate):
    id: int


class RequirementRecord(BaseModel):
    id: int
    description: str
    status: RequirementStatus
    reviewed_by_user: bool
    evidence_id: int | None

    @classmethod
    def from_record(cls, record: dict) -> "RequirementRecord":
        safe_record = dict(record)
        if safe_record["status"] in {"unknown", "needs_review", "unavailable"}:
            safe_record["description"] = (
                f"Unverified requirement: {safe_record['description']}"
            )
        elif safe_record["status"] == "rejected":
            safe_record["description"] = (
                f"Rejected requirement: {safe_record['description']}"
            )
        return cls.model_validate(safe_record)


class ChangeEvent(BaseModel):
    change_id: int
    evidence_id: int
    requirement_id: int
    state: Literal["needs_review", "unavailable"]
    old_text: str
    new_text: str | None


class RequirementReview(BaseModel):
    status: RequirementStatus
    reviewed_by_user: bool


class LatestUsefulAnswer(BaseModel):
    status: Literal["ok", "uncertain", "no_useful_window"]
    date: date | None
    reason: str | None = None


class PlanOption(BaseModel):
    model_config = ConfigDict(extra="forbid")

    condition: Literal["accepted", "rejected", "unknown"]
    next_action: str
    status: Literal["possible", "blocked", "uncertain"]
    active: bool
    latest_useful_answer: LatestUsefulAnswer | None = None


class AffectedApplication(BaseModel):
    id: int
    name: str
    plans: list[PlanOption]
    latest_useful_answer: LatestUsefulAnswer
    question_draft: str


class ChangeResponse(BaseModel):
    requirement: RequirementRecord
    affected_applications: list[AffectedApplication]


class QuestionDraft(BaseModel):
    draft: str
    sent: Literal[False] = False

