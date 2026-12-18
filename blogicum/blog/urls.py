from django.urls import path

from . import views

# Пространство имён: в шаблонах пишем {% url 'blog:index' %} и т.п.
app_name = 'blog'

urlpatterns = [
    path('', views.index, name='index'),
    # Публикации
    path('posts/create/', views.create_post, name='create_post'),
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),
    path('posts/<int:post_id>/edit/', views.edit_post, name='edit_post'),
    path('posts/<int:post_id>/delete/', views.delete_post,
         name='delete_post'),
    # Комментарии
    path('posts/<int:post_id>/comment/', views.add_comment,
         name='add_comment'),
    path('posts/<int:post_id>/edit_comment/<int:comment_id>/',
         views.edit_comment, name='edit_comment'),
    path('posts/<int:post_id>/delete_comment/<int:comment_id>/',
         views.delete_comment, name='delete_comment'),
    # Категории
    path('category/<slug:category_slug>/', views.category_posts,
         name='category_posts'),
    # Пользователи. edit_profile/ стоит отдельно от profile/<username>/,
    # чтобы адреса не пересекались.
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('like/<int:post_id>/', views.like_post, name='like_post'),
]
