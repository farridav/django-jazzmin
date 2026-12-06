from bs4 import BeautifulSoup
from django import forms

from jazzmin.widgets import JazzminSelect, JazzminSelectMultiple

from .utils import as_tag

CHOICES = [("r", "Red"), ("g", "Green"), ("b", "Blue")]


class ColourForm(forms.Form):
    colour = forms.ChoiceField(choices=CHOICES, widget=JazzminSelect)
    colours = forms.MultipleChoiceField(choices=CHOICES, widget=JazzminSelectMultiple)


def test_select_widgets_render_tom_select() -> None:
    """
    Our select widgets render plain selects with the right options chosen, flagged for Tom Select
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
    assert html.count("data-jazzmin-select") == 2
    assert "vendor/tom-select/tom-select.complete.min.js" in str(form.media)
