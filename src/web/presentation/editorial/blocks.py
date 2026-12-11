from uuid import uuid4

from django.core.exceptions import ValidationError
from wagtail import blocks
from wagtail.blocks.struct_block import StructBlockValidationError
from wagtail.images.blocks import ImageChooserBlock

RICH_TEXT_FEATURES = ["bold", "italic", "ol", "ul", "link"]
STRUCTURE = "Structure"
CONTENT = "Contenu"
NAVIGATION = "Navigation"
EMPHASIS = "Mise en valeur"
PICTOGRAMS = [
    ("buildings/school.svg", "École"),
    ("buildings/city-hall.svg", "Mairie"),
    ("health/health.svg", "Santé"),
    ("institutions/justice.svg", "Justice"),
    ("institutions/police.svg", "Police"),
    ("institutions/firefighter.svg", "Pompiers"),
    ("digital/innovation.svg", "Numérique"),
    ("digital/calendar.svg", "Calendrier"),
    ("document/document.svg", "Document"),
    ("environment/leaf.svg", "Environnement"),
    ("map/location-france.svg", "Territoire"),
    ("leisure/community.svg", "Communauté"),
]
ALERT_TYPES = [
    ("info", "Information"),
    ("success", "Succès"),
    ("warning", "Avertissement"),
    ("error", "Erreur"),
]


class HeadingTagMixin:
    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["heading_tag"] = f"h{context.get('level', 2)}"
        return context


def _rich_text():
    return blocks.RichTextBlock(features=RICH_TEXT_FEATURES)


class SectionTitleBlock(blocks.StructBlock):
    title = blocks.CharBlock(label="Titre")

    class Meta:
        label = "Titre de section"
        label_format = "{title}"
        icon = "title"
        group = STRUCTURE
        help_text = (
            "Ouvre une section. C'est le seul moyen de poser un titre : "
            "le niveau se déduit de la position."
        )
        description = help_text
        template = "editorial/blocks/section_title.html"
        preview_value = {"title": "Les métiers du service public"}


class BannerBlock(blocks.StructBlock):
    title = blocks.CharBlock(label="Titre")
    text = blocks.TextBlock(label="Texte", required=False)
    button_label = blocks.CharBlock(label="Libellé du bouton", required=False)
    button_url = blocks.URLBlock(label="Lien du bouton", required=False)
    image = ImageChooserBlock(label="Image décorative", required=False)

    class Meta:
        label = "Bandeau"
        label_format = "{title}"
        icon = "pick"
        group = STRUCTURE
        help_text = (
            "Grand encadré d'accroche en tête de page, avec un bouton facultatif."
        )
        description = help_text
        template = "editorial/blocks/banner.html"
        preview_value = {
            "title": "Rejoignez la fonction publique",
            "text": "Plus de 3 millions d'agents au service de l'intérêt général.",
            "button_label": "Voir les offres",
            "button_url": "https://choisirleservicepublic.gouv.fr/",
        }

    def clean(self, value):
        result = super().clean(value)
        if bool(result["button_label"]) != bool(result["button_url"]):
            raise StructBlockValidationError(
                non_block_errors=[
                    ValidationError("Renseignez le libellé et le lien du bouton.")
                ]
            )
        return result


class AccordionItemBlock(blocks.StructBlock):
    title = blocks.CharBlock(label="Question ou titre")
    content = _rich_text()


class AccordionBlock(blocks.StructBlock):
    entries = blocks.ListBlock(AccordionItemBlock(), label="Volets", min_num=1)

    class Meta:
        label = "Accordéon"
        icon = "list-ul"
        group = STRUCTURE
        help_text = "Liste de volets dépliables, utile pour une foire aux questions."
        description = help_text
        template = "editorial/blocks/accordion.html"
        preview_value = {
            "entries": [
                {"title": "Qui peut candidater ?", "content": "<p>Tout le monde.</p>"},
                {"title": "Comment postuler ?", "content": "<p>En ligne.</p>"},
            ]
        }

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["accordion_items"] = [
            {
                "id": f"accordion-{uuid4().hex[:10]}",
                "title": entry["title"],
                "content": entry["content"],
                "heading_tag": f"h{context.get('level', 2)}",
            }
            for entry in value["entries"]
        ]
        return context


class TableBlock(blocks.StructBlock):
    caption = blocks.CharBlock(label="Titre du tableau")
    header = blocks.ListBlock(blocks.CharBlock(label="Colonne"), label="En-têtes")
    rows = blocks.ListBlock(
        blocks.ListBlock(blocks.CharBlock(label="Cellule"), label="Ligne"),
        label="Lignes",
    )

    class Meta:
        label = "Tableau"
        label_format = "{caption}"
        icon = "table"
        group = STRUCTURE
        help_text = "Tableau de données : titre, en-têtes de colonnes, puis lignes."
        description = help_text
        template = "editorial/blocks/table.html"
        preview_value = {
            "caption": "Grille indiciaire",
            "header": ["Catégorie", "Niveau"],
            "rows": [["A", "Cadres"], ["B", "Techniciens"]],
        }

    def clean(self, value):
        result = super().clean(value)
        width = len(result["header"])
        if any(len(row) != width for row in result["rows"]):
            raise StructBlockValidationError(
                block_errors={
                    "rows": ValidationError(
                        "Chaque ligne doit avoir autant de cellules que d'en-têtes."
                    )
                }
            )
        return result

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["table_id"] = f"table-{uuid4().hex[:10]}"
        return context


class TextBlock(blocks.RichTextBlock):
    def __init__(self, **kwargs):
        super().__init__(features=RICH_TEXT_FEATURES, **kwargs)

    class Meta:
        label = "Texte"
        icon = "doc-full"
        group = CONTENT
        help_text = "Paragraphes avec gras, italique, listes et liens. Pas de titres."
        description = help_text
        template = "editorial/blocks/text.html"
        preview_value = (
            "<p>Les agents publics <b>exercent</b> des métiers <i>variés</i>.</p>"
        )


class ImageBlock(blocks.StructBlock):
    image = ImageChooserBlock(label="Image")
    alt = blocks.CharBlock(label="Texte alternatif", required=False)
    decorative = blocks.BooleanBlock(label="Image décorative", required=False)
    caption = blocks.CharBlock(label="Légende", required=False)

    class Meta:
        label = "Image"
        label_format = "{alt}"
        icon = "image"
        group = CONTENT
        help_text = (
            "Image choisie dans la médiathèque. Texte alternatif obligatoire, "
            "sauf si l'image est purement décorative."
        )
        description = help_text
        template = "editorial/blocks/image.html"
        preview_value = {
            "image": None,
            "alt": "Agents devant un bâtiment public",
            "decorative": False,
            "caption": "Une légende",
        }

    def clean(self, value):
        result = super().clean(value)
        if not result["alt"] and not result["decorative"]:
            raise StructBlockValidationError(
                block_errors={
                    "alt": ValidationError(
                        "Renseignez le texte alternatif ou cochez « Image décorative »."
                    )
                }
            )
        return result

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["alt_text"] = "" if value["decorative"] else value["alt"]
        return context


class QuoteBlock(blocks.StructBlock):
    text = blocks.TextBlock(label="Citation")
    author = blocks.CharBlock(label="Auteur", required=False)
    source = blocks.CharBlock(label="Source", required=False)

    class Meta:
        label = "Citation"
        label_format = "{text}"
        icon = "openquote"
        group = CONTENT
        help_text = "Citation d'une personne, avec son nom et sa source."
        description = help_text
        template = "editorial/blocks/quote.html"
        preview_value = {
            "text": "Servir l'État, c'est servir chacun.",
            "author": "Une agente",
            "source": "Témoignage",
        }


class AlertBlock(HeadingTagMixin, blocks.StructBlock):
    kind = blocks.ChoiceBlock(choices=ALERT_TYPES, label="Type", default="info")
    title = blocks.CharBlock(label="Titre")
    text = blocks.TextBlock(label="Message", required=False)

    class Meta:
        label = "Alerte"
        label_format = "{title}"
        icon = "warning"
        group = CONTENT
        help_text = "Message important : information, succès, avertissement ou erreur."
        description = help_text
        template = "editorial/blocks/alert.html"
        preview_value = {
            "kind": "info",
            "title": "Inscriptions ouvertes",
            "text": "Jusqu'au 30 juin.",
        }


class CardItemBlock(blocks.StructBlock):
    title = blocks.CharBlock(label="Titre")
    description = blocks.TextBlock(label="Description", required=False)
    url = blocks.URLBlock(label="Lien")
    image = ImageChooserBlock(label="Image décorative", required=False)


class CardsBlock(HeadingTagMixin, blocks.StructBlock):
    cards = blocks.ListBlock(CardItemBlock(), label="Cartes", min_num=1, max_num=6)

    class Meta:
        label = "Cartes"
        icon = "form"
        group = NAVIGATION
        help_text = (
            "Plusieurs cartes cliquables côte à côte, avec titre et description."
        )
        description = help_text
        template = "editorial/blocks/cards.html"
        preview_value = {
            "cards": [
                {"title": "Concours", "description": "Trouver un concours", "url": "/"},
                {"title": "Offres", "description": "Voir les offres", "url": "/"},
            ]
        }


class TileItemBlock(blocks.StructBlock):
    title = blocks.CharBlock(label="Titre")
    description = blocks.CharBlock(label="Description", required=False)
    url = blocks.URLBlock(label="Lien")
    pictogram = blocks.ChoiceBlock(
        choices=PICTOGRAMS, label="Pictogramme", required=False
    )


class TilesBlock(HeadingTagMixin, blocks.StructBlock):
    tiles = blocks.ListBlock(TileItemBlock(), label="Tuiles", min_num=1, max_num=8)

    class Meta:
        label = "Tuiles"
        icon = "grip"
        group = NAVIGATION
        help_text = "Petites tuiles de navigation, avec un titre court."
        description = help_text
        template = "editorial/blocks/tiles.html"
        preview_value = {
            "tiles": [
                {"title": "Santé", "description": "", "url": "/"},
                {"title": "Éducation", "description": "", "url": "/"},
            ]
        }


class ButtonItemBlock(blocks.StructBlock):
    label = blocks.CharBlock(label="Libellé")
    url = blocks.URLBlock(label="Lien")
    secondary = blocks.BooleanBlock(label="Bouton secondaire", required=False)


class ButtonsBlock(blocks.StructBlock):
    buttons = blocks.ListBlock(ButtonItemBlock(), label="Boutons", min_num=1, max_num=4)

    class Meta:
        label = "Boutons"
        icon = "link"
        group = NAVIGATION
        help_text = "Un ou plusieurs boutons qui mènent vers une page."
        description = help_text
        template = "editorial/blocks/buttons.html"
        preview_value = {
            "buttons": [
                {"label": "Postuler", "url": "/", "secondary": False},
                {"label": "En savoir plus", "url": "/", "secondary": True},
            ]
        }


class HighlightBlock(blocks.StructBlock):
    text = blocks.TextBlock(label="Texte")

    class Meta:
        label = "Mise en avant"
        label_format = "{text}"
        icon = "pick"
        group = EMPHASIS
        help_text = "Phrase importante, mise en relief par un filet de couleur."
        description = help_text
        template = "editorial/blocks/highlight.html"
        preview_value = {
            "text": "Le concours est ouvert à tous, sans condition de diplôme."
        }


class FigureItemBlock(blocks.StructBlock):
    value = blocks.CharBlock(label="Chiffre")
    label = blocks.CharBlock(label="Légende")


class KeyFiguresBlock(blocks.StructBlock):
    figures = blocks.ListBlock(
        FigureItemBlock(), label="Chiffres", min_num=1, max_num=4
    )

    class Meta:
        label = "Chiffres clés"
        icon = "decimal"
        group = EMPHASIS
        help_text = "Un à quatre chiffres marquants, avec leur légende."
        description = help_text
        template = "editorial/blocks/key_figures.html"
        preview_value = {
            "figures": [
                {"value": "5,7 M", "label": "d'agents publics"},
                {"value": "1 200", "label": "offres ouvertes"},
            ]
        }


FREE_PAGE_BLOCKS = [
    ("section_title", SectionTitleBlock()),
    ("banner", BannerBlock()),
    ("accordion", AccordionBlock()),
    ("table", TableBlock()),
    ("text", TextBlock()),
    ("image", ImageBlock()),
    ("quote", QuoteBlock()),
    ("alert", AlertBlock()),
    ("cards", CardsBlock()),
    ("tiles", TilesBlock()),
    ("buttons", ButtonsBlock()),
    ("highlight", HighlightBlock()),
    ("key_figures", KeyFiguresBlock()),
]
