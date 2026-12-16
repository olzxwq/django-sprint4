from django import forms
from django.contrib.auth import get_user_model

from .models import Comment, Post

User = get_user_model()


class PostForm(forms.ModelForm):
    """Форма создания и редактирования публикации.

    ModelForm сама строит поля по модели Post.
    Поле author исключаем: автора подставляем во view
    (это всегда текущий пользователь), а is_published и created_at
    управляются админом и автоматически.
    """

    class Meta:
        model = Post
        exclude = ('author', 'is_published', 'created_at')
        widgets = {
            # Виджет календаря с выбором даты и времени в браузере.
            'pub_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
        }


class CommentForm(forms.ModelForm):
    """Форма добавления и редактирования комментария (только текст)."""

    class Meta:
        model = Comment
        fields = ('text',)


class UserEditForm(forms.ModelForm):
    """Форма редактирования профиля: имя, фамилия, логин и e-mail."""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
