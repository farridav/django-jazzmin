from django.contrib.auth.models import User
from django.db.models.signals import ModelSignal, pre_save
from django.dispatch import receiver


@receiver(pre_save, sender=User)
def add_user_levels_actions(
    sender: type[User], instance: User, **kwargs: ModelSignal | bool | str | frozenset[str] | None
) -> None:
    """
    Dont allow our test user to change their password
    """
    if instance.username == "test@test.com":
        instance.set_password("test")
