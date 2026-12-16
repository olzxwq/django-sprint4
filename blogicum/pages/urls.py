from django.urls import path

from . import views

app_name = 'pages'

# Статичные страницы подключены через классы (CBV): .as_view()
# превращает класс в функцию-обработчик. Адреса остались прежними.
urlpatterns = [
    path('about/', views.AboutView.as_view(), name='about'),
    path('rules/', views.RulesView.as_view(), name='rules'),
]
