from django.contrib.admin.sites import site
from django.http import HttpRequest, HttpResponse
from django.template.response import TemplateResponse


def custom_view(request: HttpRequest) -> HttpResponse:
    return TemplateResponse(request, "loans/custom.html", {**site.each_context(request), "title": "Custom view"})
