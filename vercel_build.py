"""Runs on Vercel during every deploy. See "buildCommand" in vercel.json.

Vercel installs requirements.txt before this and collects static files itself.
If a step fails, the deploy stops and the previous version stays online.
"""
import os
import subprocess
import sys

APPS = ['blog', 'chatbot', 'contact', 'projects', 'resume', 'security', 'users']


def manage(*args, **env):
    print('>>> python manage.py', *args, flush=True)
    return subprocess.run([sys.executable, 'manage.py', *args], env={**os.environ, **env}).returncode


# Migrations are created and committed on your computer. One created here would be
# lost after the deploy, so this only checks that none was forgotten.
if manage('makemigrations', '--check', '--dry-run', *APPS):
    sys.exit(
        'The migration check failed. If changes are listed above, run "python manage.py makemigrations", '
        'commit the new file and push. Otherwise the error above says what is wrong.'
    )

# Preview deploys may share the live database, so only production changes it.
if os.environ.get('VERCEL_ENV', 'production') != 'production':
    print('Preview deploy: skipping migrate.')
    sys.exit()

# Neon's direct address, if there is one, is the recommended one for migrations.
direct = os.environ.get('DATABASE_URL_UNPOOLED')
if manage('migrate', '--noinput', **({'DATABASE_URL': direct} if direct else {})):
    sys.exit('The migration failed, so this version was not deployed. The error is above.')
