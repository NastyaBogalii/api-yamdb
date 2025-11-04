from pathlib import os

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-dev-key-for-local-only')
