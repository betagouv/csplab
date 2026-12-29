from django.contrib import admin
from referentiel.value_objects.category import Category

from infrastructure.django_apps.referentiel.models.concours import ConcoursModel
from infrastructure.django_apps.referentiel.models.corps import CorpsModel
from infrastructure.django_apps.referentiel.models.emploi_reference import (
    EmploiReferenceModel,
)
from infrastructure.django_apps.referentiel.models.metier import MetierModel
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.django_apps.referentiel.models.offer_localisation import (
    OfferLocalisationModel,
)
from infrastructure.django_apps.utils.admin import (
    ReadOnlyAdminMixin,
    ReadOnlyInlineMixin,
)


class OfferCategoryFilter(admin.SimpleListFilter):
    title = "catégorie"
    parameter_name = "category"

    def lookups(self, request, model_admin):
        return Category.choices

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(categories__contains=[self.value()])
        return queryset


class OfferLocalisationInline(ReadOnlyInlineMixin, admin.TabularInline):
    model = OfferLocalisationModel
    fields = (
        "position",
        "area",
        "country",
        "region",
        "department",
        "label",
        "latitude",
        "longitude",
    )
    extra = 0


@admin.register(OfferModel)
class OfferAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    inlines = (OfferLocalisationInline,)
    list_display = (
        "reference",
        "code_emploi_csp",
        "verse",
        "title",
        "categories_display",
        "offer_nature",
        "beginning_date",
        "processed_at",
        "status",
        "archived_at",
    )
    list_filter = (
        "verse",
        OfferCategoryFilter,
        "offer_nature",
        ("localisations__region", admin.AllValuesFieldListFilter),
        "created_at",
        "updated_at",
        "processed_at",
        "status",
        "archived_at",
    )
    search_fields = (
        "reference",
        "title",
        "profile",
        "mission",
        "organization",
        "code_emploi_csp",
    )

    @admin.display(description="Catégories")
    def categories_display(self, obj: OfferModel) -> str:
        return ", ".join(obj.categories)


@admin.register(CorpsModel)
class CorpsAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = (
        "code",
        "short_label",
        "category",
        "ministry",
        "diploma_level",
        "access_modalities",
        "processed_at",
        "archived_at",
    )
    list_filter = (
        "category",
        "ministry",
        "diploma_level",
        "processed_at",
        "archived_at",
    )
    search_fields = ("code", "short_label", "long_label")

    fieldsets = (
        (
            "Informations générales",
            {"fields": ("id", "code", "short_label", "long_label")},
        ),
        ("Classification", {"fields": ("category", "ministry", "diploma_level")}),
        ("Modalités d'accès", {"fields": ("access_modalities",)}),
        (
            "Métadonnées",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )


@admin.register(ConcoursModel)
class ConcoursAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = (
        "nor_original",
        "corps",
        "grade",
        "category",
        "ministry",
        "open_position_number",
        "written_exam_date",
        "processed_at",
        "archived_at",
    )
    list_filter = (
        "category",
        "ministry",
        "written_exam_date",
        "processed_at",
        "archived_at",
    )
    search_fields = ("nor_original", "corps", "grade")

    fieldsets = (
        (
            "Informations générales",
            {"fields": ("id", "nor_original", "corps", "grade")},
        ),
        ("Classification", {"fields": ("category", "ministry")}),
        ("Modalités d'accès", {"fields": ("access_modality",)}),
        (
            "Détails du concours",
            {"fields": ("open_position_number", "written_exam_date")},
        ),
        ("NOR associés", {"fields": ("nor_list",)}),
        (
            "Métadonnées",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )


@admin.register(MetierModel)
class MetierAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = (
        "external_id",
        "libelle_long",
        "domaine_fonctionnel_code",
        "offer_family_code",
        "emploi_reference",
        "processed_at",
        "archived_at",
    )
    list_select_related = ("emploi_reference",)
    list_filter = (
        "domaine_fonctionnel_code",
        "offer_family_code",
        "processed_at",
        "archived_at",
    )
    search_fields = (
        "id",
        "external_id",
        "libelle_long",
        "domaine_fonctionnel_code",
        "offer_family_code",
    )


@admin.register(EmploiReferenceModel)
class EmploiReferenceAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = (
        "code",
        "label",
        "functional_area_code",
        "job_family_referential",
        "archived_at",
    )
    list_filter = ("job_family_referential", "functional_area_code", "archived_at")
    search_fields = ("code", "label")
