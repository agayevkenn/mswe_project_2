from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator


class BookmarkInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: HttpUrl
    title: str = Field(min_length=1, max_length=120)
    tags: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Title must not be empty")
        return cleaned

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, values: list[str]) -> list[str]:
        cleaned = []
        for value in values:
            tag = value.strip().lower()
            if not tag:
                raise ValueError("Tags must not be empty")
            if len(tag) > 30:
                raise ValueError("Each tag must be 30 characters or fewer")
            if tag not in cleaned:
                cleaned.append(tag)
        return cleaned


class BookmarkOutput(BaseModel):
    id: str
    url: str
    title: str
    tags: list[str]
    created_at: str
    updated_at: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[dict[str, str]] | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody


class HealthOutput(BaseModel):
    status: str
    database: str
