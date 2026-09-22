from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('blog', '0013_alter_post_thumbnail'),
        ('media', '0001_initial'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    sql="""
                        ALTER TABLE blog_category
                        RENAME COLUMN thumbnail TO thumbnail_legacy;
                    """,
                    reverse_sql="""
                        ALTER TABLE blog_category
                        RENAME COLUMN thumbnail_legacy TO thumbnail;
                    """,
                ),
            ],
            state_operations=[
                migrations.RemoveField(
                    model_name='category',
                    name='thumbnail',
                ),
                migrations.AddField(
                    model_name='category',
                    name='thumbnail_legacy',
                    field=models.CharField(
                        max_length=500,
                        null=True,
                        blank=True,
                    ),
                ),
                migrations.AddField(
                    model_name='category',
                    name='thumbnail',
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='blog_category_thumbnail',
                        to='media.media',
                    ),
                ),
            ],
        ),
    ]
