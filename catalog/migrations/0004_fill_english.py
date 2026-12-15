from django.db import migrations


def forwards(apps, schema_editor):
    from catalog.translations_en import fill_english

    fill_english(apps.get_model("catalog", "Category"), apps.get_model("catalog", "Product"))


class Migration(migrations.Migration):
    dependencies = [("catalog", "0003_category_name_en_product_description_en_and_more")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
