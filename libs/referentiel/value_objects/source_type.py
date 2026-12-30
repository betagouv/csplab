from referentiel.value_objects._choices import TextChoices


class SourceType(TextChoices):
    TALENTSOFT = "talentsoft", "talentsoft"
    API = "api", "api"
    ATS = "ats", "ats"
