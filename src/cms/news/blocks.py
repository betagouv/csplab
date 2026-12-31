from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, URLValidator
from wagtail import blocks
from wagtail.blocks.struct_block import StructBlockValidationError
from wagtail.images.blocks import ImageChooserBlock

validate_web_url = URLValidator(
    schemes=["https"],
    message="Un lien doit être une adresse complète, qui commence par https://.",
    code="https_required",
)
validate_paragraph_links = RegexValidator(
    r'(?i)<a(?! href="(https://|mailto:))',
    "Un lien doit commencer par https:// ou mener à une adresse électronique.",
    inverse_match=True,
)


class ImageBlock(blocks.StructBlock):
    image = ImageChooserBlock(label="image")
    alt_text = blocks.CharBlock(required=False, label="texte alternatif")
    decorative = blocks.BooleanBlock(required=False, label="image décorative")

    class Meta:
        icon = "image"
        label = "image"

    def clean(self, value):
        value = super().clean(value)
        if (
            not self.is_deferred_validation
            and bool(value["alt_text"]) == value["decorative"]
        ):
            raise StructBlockValidationError(
                block_errors={
                    "alt_text": ValidationError(
                        "Écrivez un texte alternatif ou cochez "
                        "« image décorative », pas les deux."
                    )
                }
            )
        return value


class LinkBlock(blocks.StructBlock):
    label = blocks.CharBlock(label="libellé")
    url = blocks.URLBlock(label="adresse web", validators=[validate_web_url])

    class Meta:
        icon = "link"
        label = "lien"


class BodyBlock(blocks.StreamBlock):
    heading = blocks.CharBlock(label="intertitre", icon="title")
    paragraph = blocks.RichTextBlock(
        label="paragraphe",
        features=["bold", "italic", "superscript", "ul", "ol", "link"],
        validators=[validate_paragraph_links],
    )
    image = ImageBlock()
    link = LinkBlock()
