import urllib.request
from pathlib import Path

from django.conf import settings
from django.db import migrations


COUNTRIES = {
    "sa": "Saudi Arabia",
    "iq": "Iraq",
    "kw": "Kuwait",
    "ae": "United Arab Emirates",
    "eg": "Egypt",
    "it": "Italy",
    "es": "Spain",
    "gr": "Greece",
    "tr": "Turkey",
    "in": "India",
    "us": "United States",
    "cl": "Chile",
    "pe": "Peru",
    "ec": "Ecuador",
    "mx": "Mexico",
    "af": "Afghanistan",
    "ir": "Iran",
    "sy": "Syria",
    "om": "Oman",
    "ye": "Yemen",
    "fr": "France",
    "sd": "Sudan",
}

PLANT_COUNTRIES = {
    "Date Palm": ["sa", "iq", "kw", "ae", "eg"],
    "Olive Tree": ["it", "es", "gr", "tr"],
    "Mango": ["in"],
    "Strawberry": ["us", "cl"],
    "Tomato": ["pe", "ec", "mx"],
    "Carrot": ["af", "ir"],
    "Mint": ["gr", "tr", "it"],
    "Lavender": ["fr", "es", "it"],
    "Rose": ["ir", "sy", "tr"],
    "Aloe Vera": ["sa", "om", "ye"],
    "Watermelon": ["sd", "eg"],
}


def download_flag(code):
    folder = Path(settings.MEDIA_ROOT) / "flags"
    folder.mkdir(parents=True, exist_ok=True)
    file_path = folder / f"{code}.png"
    if file_path.exists():
        return
    try:
        request = urllib.request.Request(
            f"https://flagcdn.com/w320/{code}.png",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            file_path.write_bytes(response.read())
    except Exception as error:
        print(f"\n  could not download flag {code}: {error}")


def add_countries(apps, schema_editor):
    Country = apps.get_model("plants", "Country")
    Plant = apps.get_model("plants", "Plant")

    countries = {}
    for code, name in COUNTRIES.items():
        download_flag(code)
        country, created = Country.objects.get_or_create(
            name=name, defaults={"flag": f"flags/{code}.png"}
        )
        countries[code] = country

    for plant_name, codes in PLANT_COUNTRIES.items():
        for plant in Plant.objects.filter(name__iexact=plant_name):
            plant.countries.add(*[countries[code] for code in codes])


def remove_countries(apps, schema_editor):
    Country = apps.get_model("plants", "Country")
    Country.objects.filter(name__in=COUNTRIES.values()).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("plants", "0003_country_plant_countries"),
    ]

    operations = [
        migrations.RunPython(add_countries, remove_countries),
    ]
