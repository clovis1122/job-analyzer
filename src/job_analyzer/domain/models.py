from pydantic import BaseModel, ConfigDict, Field


class Location(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw: str | None = None
    street: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    zip: str | None = None


class JobExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = None
    company: str | None = None
    location: Location = Field(default_factory=Location)
    skills_required: list[str] = Field(default_factory=list)
    duration: str | None = None
    level: str | None = None
    salary: str | None = None
