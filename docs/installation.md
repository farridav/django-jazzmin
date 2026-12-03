# Installation

Install the latest [pypi](https://pypi.org/project/django-jazzmin/) release with `pip install -U django-jazzmin`

Jazzmin supports Python 3.11+ and Django 5.2 LTS, 6.0 and 6.1, following the [Django](https://www.djangoproject.com/download/#supported-versions) and [Python](https://devguide.python.org/versions/) support schedules.

Add `jazzmin` to your `INSTALLED_APPS` before `django.contrib.admin`, and Voila!

```python
INSTALLED_APPS = [
    'jazzmin',

    'django.contrib.admin',
    [...]
]
```

See [configuration](./configuration.md) for optional customisation of the theme

See [development](./development.md) for notes on setting up for development
