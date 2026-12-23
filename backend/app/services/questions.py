from datetime import date

from app.models import QuestionDraft


def create_question_draft(
    organization: str, name: str, deadline: date
) -> QuestionDraft:
    draft = (
        f"Dear {organization}, does the current notice still accept individual "
        f"semester marksheets, or is a consolidated marksheet required? We are "
        f"preparing our application for {name} and want to confirm before the "
        f"{deadline.isoformat()} deadline."
    )
    return QuestionDraft(draft=draft)

