from django.test import override_settings

from jazzmin.apps import check_related_modal_frame_options

MODAL_ON = {"related_modal_active": True}


@override_settings(JAZZMIN_SETTINGS=MODAL_ON, X_FRAME_OPTIONS="DENY")
def test_related_modal_warns_when_frames_denied() -> None:
    assert [w.id for w in check_related_modal_frame_options(None)] == ["jazzmin.W001"]


@override_settings(JAZZMIN_SETTINGS=MODAL_ON, X_FRAME_OPTIONS="SAMEORIGIN")
def test_related_modal_quiet_when_frames_allowed() -> None:
    assert check_related_modal_frame_options(None) == []
