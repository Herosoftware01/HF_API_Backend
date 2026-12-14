from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('production_live_scan', '0063_neck_piping_stock_machine_id'),
    ]

    operations = [
        migrations.AlterField(
            model_name='neck_piping_stock',
            name='stock_kg',
            field=models.DecimalField(decimal_places=4, max_digits=38),
        ),
    ]
