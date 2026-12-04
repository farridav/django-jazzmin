from django import forms
from django.forms.widgets import Select, SelectMultiple


class JazzminSelect(Select):
    template_name = "jazzmin/widgets/select.html"

    @property
    def media(self) -> forms.Media:
        return forms.Media(
            css={"all": ("vendor/select2/css/select2.min.css",)},
            js=("vendor/select2/js/select2.min.js", "jazzmin/js/select_widget.js"),
        )


class JazzminSelectMultiple(SelectMultiple):
    template_name = "jazzmin/widgets/select.html"

    def build_attrs(
        self, base_attrs: dict[str, str | bool], extra_attrs: dict[str, str | bool] | None = None
    ) -> dict[str, str | bool]:
        merged = dict(extra_attrs) if extra_attrs else {}
        merged["multiple"] = "multiple"
        return {**base_attrs, **merged}

    @property
    def media(self) -> forms.Media:
        return forms.Media(
            css={"all": ("vendor/select2/css/select2.min.css",)},
            js=("vendor/select2/js/select2.min.js", "jazzmin/js/select_widget.js"),
        )
