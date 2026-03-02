import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Profile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "role",
                    models.CharField(
                        choices=[("admin", "Admin"), ("employee", "Employee"), ("manager", "Manager")],
                        default="employee",
                        max_length=20,
                    ),
                ),
                (
                    "user",
                    models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="profile", to=settings.AUTH_USER_MODEL),
                ),
            ],
        ),
        migrations.CreateModel(
            name="TaskLead",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255)),
                ("mobile_no", models.CharField(max_length=20)),
                (
                    "status",
                    models.CharField(
                        choices=[("pending", "Pending"), ("interested", "Interested"), ("not_interested", "Not Interested")],
                        default="pending",
                        max_length=20,
                    ),
                ),
                ("notes", models.TextField(blank=True)),
                ("called_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "assigned_by",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="assigned_leads", to=settings.AUTH_USER_MODEL),
                ),
                (
                    "assigned_to",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="employee_leads", to=settings.AUTH_USER_MODEL),
                ),
            ],
        ),
    ]
