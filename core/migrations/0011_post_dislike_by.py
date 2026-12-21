from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0010_remove_post_like_by_post_like_by'),
    ]

    operations = [
        migrations.AddField(
            model_name='post',
            name='dislike_by',
            field=models.ManyToManyField(blank=True, related_name='disliked_by', to='core.profile'),
        ),
    ]
