from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("restaurants", "0002_contactmessage_faq_pricingplan_category_name_az_and_more")]
    operations = [
        migrations.AddField(model_name="restaurant", name="name_az", field=models.CharField(blank=True, max_length=200)),
        migrations.AddField(model_name="restaurant", name="name_ru", field=models.CharField(blank=True, max_length=200)),
    ]
