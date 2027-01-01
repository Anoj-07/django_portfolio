"""Copy the content written on the development computer to the live site, once.

Each kind is skipped if the site already has any, so nothing is duplicated or
overwritten. After this has run, edit everything in the admin as usual.
"""
import json
from datetime import datetime
from pathlib import Path

from django.db import migrations

CONTENT = Path(__file__).resolve().parent.parent / 'first_content.json'


def add_content(apps, schema_editor):
    users = apps.get_model('auth', 'User').objects.filter(is_active=True).order_by('pk')
    owner = users.filter(username__iexact='anojrawal').first() or users.first()
    if owner is None:
        return  # a brand-new or test database: nobody to own the content

    content = json.loads(CONTENT.read_text(encoding='utf-8'))

    for name, rows in (('Experience', content['experience']), ('Education', content['education'])):
        model = apps.get_model('resume', name)
        if not model.objects.exists():
            for row in rows:
                model.objects.create(**row)

    project_model = apps.get_model('projects', 'Project')
    if not project_model.objects.exists():
        for row in content['projects']:
            created = datetime.fromisoformat(row.pop('created_at'))
            project = project_model.objects.create(author=owner, **row)
            # Keeps the order; created_at can't be set when creating.
            project_model.objects.filter(pk=project.pk).update(created_at=created)

    post_model = apps.get_model('blog', 'BlogPost')
    if not post_model.objects.exists():
        for row in content['posts']:
            row['published_at'] = datetime.fromisoformat(row['published_at'])
            post_model.objects.create(author=owner, **row)


class Migration(migrations.Migration):

    dependencies = [
        ('resume', '0001_initial'),
        ('projects', '0002_alter_project_thumbnail'),
        ('blog', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [migrations.RunPython(add_content, migrations.RunPython.noop)]
