from datetime import UTC, datetime
from hashlib import sha256
from typing import Annotated, Any, ClassVar, Literal
from uuid import UUID

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    Field,
    HttpUrl,
    PositiveInt,
    StringConstraints,
    ValidationError,
    ValidatorFunctionWrapHandler,
    WrapValidator,
    model_validator,
)
from pydantic_core import PydanticOmit

from referentiel.exceptions.news_errors import UnsupportedVersionError
from referentiel.value_objects.region import Region


def _to_utc(value: datetime) -> datetime:
    return value.astimezone(UTC)


def _omit_unknown_type(value: Any, handler: ValidatorFunctionWrapHandler) -> Any:
    try:
        return handler(value)
    except ValidationError as error:
        if error.errors()[0]["type"] == "union_tag_invalid":
            raise PydanticOmit from error
        raise


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Slug = Annotated[str, StringConstraints(pattern=r"^[-a-zA-Z0-9_]+$")]
ImageName = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}\.(jpg|png|webp)$")]
UtcDatetime = Annotated[AwareDatetime, AfterValidator(_to_utc)]


class VersionedModel(BaseModel):
    SUPPORTED_VERSION: ClassVar[int]

    version: int

    @model_validator(mode="before")
    @classmethod
    def refuse_unsupported_version(cls, data: Any) -> Any:
        if isinstance(data, dict) and "version" in data:
            version = data["version"]
            if version != cls.SUPPORTED_VERSION:
                raise UnsupportedVersionError(
                    cls.__name__, version, cls.SUPPORTED_VERSION
                )
        return data


class Image(BaseModel):
    name: ImageName
    width: PositiveInt
    height: PositiveInt
    alt: Text | None


class HeadingBlock(BaseModel):
    type: Literal["heading"] = "heading"
    text: Text


class ParagraphBlock(BaseModel):
    type: Literal["paragraph"] = "paragraph"
    html: Text


class ImageBlock(BaseModel):
    type: Literal["image"] = "image"
    image: Image


class LinkBlock(BaseModel):
    type: Literal["link"] = "link"
    label: Text
    url: HttpUrl


Block = Annotated[
    HeadingBlock | ParagraphBlock | ImageBlock | LinkBlock,
    Field(discriminator="type"),
]


class News(VersionedModel):
    SUPPORTED_VERSION = 1

    content_type: Literal["news"]
    id: UUID
    slug: Slug
    title: Text
    badge: Text | None
    summary: Text | None
    image: Image | None
    featured: bool
    body: list[Annotated[Block, WrapValidator(_omit_unknown_type)]]
    external_url: HttpUrl | None
    region: Region | None
    published_at: UtcDatetime
    expires_at: UtcDatetime | None


class ManifestEntry(BaseModel):
    content_type: str
    id: UUID
    digest: str


class Manifest(VersionedModel):
    SUPPORTED_VERSION = 1

    entries: list[ManifestEntry]


def content_digest(payload: bytes) -> str:
    return sha256(payload).hexdigest()
