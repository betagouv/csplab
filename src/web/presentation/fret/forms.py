from django import forms
from dsfr.forms import DsfrBaseForm
from referentiel.value_objects.department import Department
from referentiel.value_objects.verse import Verse

from application.ingestion.services.list_public_organismes import (
    PUBLIC_ORGANISME_REFERENTIELS,
)
from application.ingestion.services.list_public_parent_organismes import (
    list_public_parent_organismes,
)


class OrganismeChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.nom} ({obj.siret})"


class OrganismeFilterForm(DsfrBaseForm):
    name = forms.CharField(
        label="Nom",
        help_text="Une partie du nom, avec ou sans accents",
        required=False,
    )
    siret = forms.CharField(
        label="SIRET", help_text="Complet ou partiel", required=False
    )
    versants = forms.TypedMultipleChoiceField(
        label="Versant",
        choices=Verse.choices,
        coerce=Verse,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    departments = forms.MultipleChoiceField(
        label="Départements",
        help_text="La plupart des organismes de l'État n'ont pas de département",
        choices=[(code, f"{code} – {name}") for code, name in Department.NAMES.items()],
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    referentiel = forms.ChoiceField(
        label="Référentiel",
        choices=[("", "Tous"), *((r, r) for r in PUBLIC_ORGANISME_REFERENTIELS)],
        required=False,
    )
    parent = OrganismeChoiceField(
        label="Organisme parent",
        help_text="Affiche ses organismes rattachés, à tous les niveaux",
        queryset=None,
        empty_label="Tous",
        required=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["parent"].queryset = list_public_parent_organismes()
