# Generated manually on 2026-08-18

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('colmenas', '0002_colmena_apicultor'),
    ]

    operations = [
        migrations.RenameField(
            model_name='colmena',
            old_name='cantidad_abejas',
            new_name='cantidad_colmenas',
        ),
    ]
