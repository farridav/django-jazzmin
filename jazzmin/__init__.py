from importlib.metadata import version as package_version

# Read from the installed package metadata rather than hard coding it.
version = package_version("django-jazzmin")
