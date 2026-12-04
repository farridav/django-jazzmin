from __future__ import annotations

import logging
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, NotRequired, ParamSpec, TypedDict, TypeVar
from urllib.parse import urlencode

from django.apps import apps
from django.contrib.admin import ListFilter
from django.contrib.admin.helpers import AdminForm
from django.contrib.auth.models import AbstractUser
from django.db.models.base import Model, ModelBase
from django.db.models.options import Options
from django.urls import NoReverseMatch, reverse
from django.utils.text import capfirst
from django.utils.translation import gettext

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)
T = TypeVar("T")
P = ParamSpec("P")
R = TypeVar("R")


class AppModelLink(TypedDict):
    url: str
    model: str
    name: str


class MenuItem(TypedDict):
    """
    A menu entry as the templates render it: a link, or a group or app dropdown with children. Models Django lists
    also carry add_url and view_only for the dashboard.
    """

    name: str
    url: NotRequired[str | None]
    children: NotRequired[list[MenuItem] | None]
    new_window: NotRequired[bool]
    icon: NotRequired[str]
    add_url: NotRequired[str | None]
    view_only: NotRequired[bool]
    custom: NotRequired[bool]


def order_with_respect_to(
    original: list[T], reference: Sequence[object], getter: Callable[[T], object] = lambda x: x
) -> list[T]:
    """
    Order a list based on the location of items in the reference list, optionally, use a getter to pull values out of
    the first list
    """
    ranking = []
    max_num = len(original)
    for item in original:
        try:
            pos = reference.index(getter(item))
        except ValueError:
            pos = max_num

        ranking.append(pos)

    return [y for x, y in sorted(zip(ranking, original), key=lambda x: x[0])]


def get_admin_url(
    instance: str | type[Model] | Model, admin_site: str = "admin", from_app: bool = False, **kwargs: str
) -> str:
    """
    Return the admin URL for the given instance, model class or <app>.<model> string
    """
    url = "#"

    try:
        if isinstance(instance, str):
            app_label, model_name = instance.split(".")
            model_name = model_name.lower()
            url = reverse(
                f"admin:{app_label}_{model_name}_changelist",
                current_app=admin_site,
            )

        # Model class
        elif isinstance(instance, ModelBase):
            opts = instance._meta
            url = reverse(
                f"admin:{opts.app_label}_{opts.model_name}_changelist",
                current_app=admin_site,
            )

        # Model instance
        elif isinstance(instance, Model):
            opts = instance._meta
            url = reverse(
                f"admin:{opts.app_label}_{opts.model_name}_change",
                args=(instance.pk,),
                current_app=admin_site,
            )

    except (NoReverseMatch, ValueError):
        # If we are not walking through the models within an app, let the user know this url cant be reversed
        if not from_app:
            logger.warning(gettext("Could not reverse url from {instance}".format(instance=instance)))

    if kwargs:
        url += f"?{urlencode(kwargs)}"

    return str(url)


def get_filter_id(spec: ListFilter) -> str:
    return str(getattr(spec, "field_path", getattr(spec, "parameter_name", spec.title)))


def get_custom_url(url: str, admin_site: str = "admin") -> str:
    """
    Take in a custom url, and try to reverse it
    """
    if not url:
        logger.warning("No url supplied in custom link")
        return "#"

    if "/" in url:
        return url
    try:
        resolved = reverse(url.lower(), current_app=admin_site)
        return str(resolved)
    except NoReverseMatch:
        logger.warning(f"Couldnt reverse {url}")
        return "#" + url


def get_model_meta(model_str: str) -> None | Options[Model]:
    """
    Get model meta class
    """
    try:
        app, model = model_str.split(".")
        model_klass: type[Model] = apps.get_registered_model(app, model)
        return model_klass._meta
    except (ValueError, LookupError):
        return None


def get_app_admin_urls(app: str, admin_site: str = "admin") -> list[AppModelLink]:
    """
    For the given app string, get links to all the app models admin views
    """
    if app not in apps.app_configs:
        logger.warning(f"{app} not found when generating links")
        return []

    models: list[AppModelLink] = []
    for model in apps.app_configs[app].get_models():
        url = get_admin_url(model, admin_site=admin_site, from_app=True)

        # We have no admin class
        if url == "#":
            continue

        models.append(
            {
                "url": url,
                "model": f"{model._meta.app_label}.{model._meta.model_name}",
                "name": str(capfirst(model._meta.verbose_name_plural)),
            }
        )

    return models


def get_view_permissions(user: AbstractUser) -> set[str]:
    """
    Get "app_label.model_name" for every model the user can view or change
    """
    models = set()
    for perm in user.get_all_permissions():
        app, codename = perm.split(".", 1)
        action, _, model = codename.lower().partition("_")
        if action in ("view", "change"):
            models.add(f"{app}.{model}")
    return models


def has_fieldsets_check(adminform: AdminForm) -> bool:
    fieldsets = adminform.fieldsets
    if not fieldsets or (len(fieldsets) == 1 and fieldsets[0][0] is None):
        return False
    return True


def attr(**kwargs: str | bool | Sequence[str]) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Attach attributes to a function via a decorator."""

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        for key, value in kwargs.items():
            setattr(func, key, value)
        return func

    return decorator


def get_installed_apps() -> list[str]:
    return [app_config.label for app_config in apps.get_app_configs()]
