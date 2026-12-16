from django.db import migrations, models


def set_existing_marathi_names(apps, schema_editor):
    Pandal = apps.get_model('accounts', 'Pandal')
    names = {
        'Lalbaugcha Raja Sarvajanik Ganeshotsav Mandal': 'लालबागचा राजा सार्वजनिक गणेशोत्सव मंडळ',
        'Chinchpokli Sarvajanik Utsav Mandal': 'चिंचपोकळी सार्वजनिक उत्सव मंडळ',
    }
    for english_name, marathi_name in names.items():
        Pandal.objects.filter(name=english_name).update(name_marathi=marathi_name)


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0006_userprofile'),
    ]

    operations = [
        migrations.AddField(
            model_name='pandal',
            name='name_marathi',
            field=models.CharField(blank=True, default='', max_length=140),
        ),
        migrations.RunPython(set_existing_marathi_names, migrations.RunPython.noop),
    ]
