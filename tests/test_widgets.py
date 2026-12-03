from bs4 import BeautifulSoup
from django import forms

from jazzmin.widgets import JazzminSelect, JazzminSelectMultiple

from .utils import as_tag

CHOICES = [("r", "Red"), ("g", "Green"), ("b", "Blue")]


class ColourForm(forms.Form):
    colour = forms.ChoiceField(choices=CHOICES, widget=JazzminSelect)
    colours = forms.MultipleChoiceField(choices=CHOICES, widget=JazzminSelectMultiple)


def test_select_widgets_render_select2() -> None:
    """
    Our select widgets render plain selects with the right options chosen, initialised with Select2
    """
    form = ColourForm(initial={"colour": "g", "colours": ["r", "b"]})
    html = str(form)
    soup = BeautifulSoup(html, "html.parser")

    single = as_tag(soup.find("select", attrs={"name": "colour"}))
    multiple = as_tag(soup.find("select", attrs={"name": "colours"}))

    assert not single.has_attr("multiple")
    assert [o["value"] for o in single.find_all("option", selected=True)] == ["g"]
    assert multiple.has_attr("multiple")
    assert [o["value"] for o in multiple.find_all("option", selected=True)] == ["r", "b"]
    assert "django.jQuery('#id_colour').select2(" in html
    assert "vendor/select2/js/select2.min.js" in str(form.media)
