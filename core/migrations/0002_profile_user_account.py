import django.contrib.auth.hashers
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def link_profiles_to_users(apps, schema_editor):
    Profile = apps.get_model("core", "Profile")
    app_label, model_name = settings.AUTH_USER_MODEL.split(".")
    User = apps.get_model(app_label, model_name)
    database = schema_editor.connection.alias

    for profile in Profile.objects.using(database).all().iterator():
        user = User.objects.using(database).filter(username=profile.username).first()
        if user is None:
            user = User(
                username=profile.username,
                email=profile.email,
                password=django.contrib.auth.hashers.make_password(None),
            )
            user.save(using=database)
        else:
            user.email = profile.email
            user.save(using=database, update_fields=("email",))

        profile.user_id = user.pk
        profile.save(using=database, update_fields=("user",))

    linked_user_ids = Profile.objects.using(database).values_list("user_id", flat=True)
    for user in User.objects.using(database).exclude(pk__in=linked_user_ids).iterator():
        full_name = " ".join(
            part for part in (user.first_name, user.last_name) if part
        )
        Profile.objects.using(database).create(
            user_id=user.pk,
            name=full_name or user.username,
        )


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="profile",
            name="user",
            field=models.OneToOneField(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="profile",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(link_profiles_to_users, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="profile",
            name="username",
        ),
        migrations.RemoveField(
            model_name="profile",
            name="email",
        ),
        migrations.AlterField(
            model_name="profile",
            name="user",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="profile",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
