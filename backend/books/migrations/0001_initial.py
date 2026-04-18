from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Book",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=255)),
                ("author", models.CharField(blank=True, max_length=255)),
                ("description", models.TextField(blank=True)),
                ("rating", models.FloatField(default=0.0)),
                ("review_count", models.PositiveIntegerField(default=0)),
                ("book_url", models.URLField(unique=True)),
                ("summary", models.TextField(blank=True)),
                ("genre", models.CharField(blank=True, max_length=120)),
                ("sentiment", models.CharField(blank=True, max_length=32)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "ordering": ["-created_at", "title"],
            },
        ),
    ]
