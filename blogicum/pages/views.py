from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    """Статичная страница «О проекте».

    TemplateView просто отображает указанный шаблон.
    """

    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Статичная страница «Правила»."""

    template_name = 'pages/rules.html'


def page_not_found(request, exception):
    """Своя страница для ошибки 404 «Страница не найдена»."""
    return render(request, 'pages/404.html', status=404)


def csrf_failure(request, reason=''):
    """Своя страница для ошибки 403 при неверном CSRF-токене."""
    return render(request, 'pages/403csrf.html', status=403)


def server_error(request):
    """Своя страница для ошибки 500 «Ошибка сервера»."""
    return render(request, 'pages/500.html', status=500)
