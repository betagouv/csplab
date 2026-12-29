from django.db import migrations

NEW_VALUES = {"OUI": "VACANT", "NON": "SUSCEPTIBLE_VACANT"}


def convert_job_vacancy(apps, schema_editor):
    OfferModel = apps.get_model("referentiel", "OfferModel")
    for old, new in NEW_VALUES.items():
        OfferModel.objects.filter(job_vacancy=old).update(job_vacancy=new)


def restore_job_vacancy(apps, schema_editor):
    OfferModel = apps.get_model("referentiel", "OfferModel")
    for old, new in NEW_VALUES.items():
        OfferModel.objects.filter(job_vacancy=new).update(job_vacancy=old)


class Migration(migrations.Migration):
    dependencies = [
        ("referentiel", "0068_emplois_reference"),
    ]

    operations = [
        migrations.RunPython(convert_job_vacancy, restore_job_vacancy, elidable=True),
    ]
