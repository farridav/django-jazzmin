from collections.abc import Sequence

from django.apps import AppConfig
from django.conf import settings
from django.core import checks

__all__ = ["JazzminConfig"]


def check_related_modal_frame_options(
    app_configs: Sequence[AppConfig] | None, **kwargs: object
) -> list[checks.Warning]:
    """
    The related modal loads admin pages in an iframe, which Django's default X_FRAME_OPTIONS of DENY blocks
    """
    from jazzmin.settings import get_settings  # imports admin models, so not until the app registry is ready

    modal_active = get_settings()["related_modal_active"]
    frames_denied = (
        "django.middleware.clickjacking.XFrameOptionsMiddleware" in settings.MIDDLEWARE
        and settings.X_FRAME_OPTIONS.upper() == "DENY"
    )
    if modal_active and frames_denied:
        return [
            checks.Warning(
                "related_modal_active is on, but X_FRAME_OPTIONS is 'DENY', so the modal will be blank.",
                hint="Set X_FRAME_OPTIONS = 'SAMEORIGIN'.",
                id="jazzmin.W001",
            )
        ]
    return []


class JazzminConfig(AppConfig):
    name = "jazzmin"
    label = "jazzmin"
    verbose_name = "Jazzmin"

    def ready(self) -> None:
        checks.register(check_related_modal_frame_options)
