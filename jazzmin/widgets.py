from django.forms.widgets import Select, SelectMultiple

# The admin base template loads Tom Select's stylesheet, so the widgets only bring the script
WIDGET_JS = ("vendor/tom-select/tom-select.complete.min.js", "jazzmin/js/select_widget.js")


class JazzminSelect(Select):
    template_name = "jazzmin/widgets/select.html"

    class Media:
        js = WIDGET_JS


class JazzminSelectMultiple(SelectMultiple):
    template_name = "jazzmin/widgets/select.html"

    class Media:
        js = WIDGET_JS
