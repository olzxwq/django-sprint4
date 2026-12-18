from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, UserEditForm
from .models import Category, Comment, Post, Like

User = get_user_model()


def get_posts(posts=Post.objects, only_published=True):
    """Подготовить набор публикаций для вывода списком.

    posts — менеджер или QuerySet, из которого берём посты
    (например, Post.objects, category.posts или user.posts).
    only_published — если True, оставляем только то, что видно всем:
    пост опубликован, его категория опубликована и дата публикации
    уже наступила. Для страницы автора передаём False, чтобы
    он видел и отложенные, и снятые с публикации посты.
    """
    # select_related подтягивает связанные объекты одним SQL-запросом.
    posts = posts.select_related('author', 'category', 'location')
    if only_published:
        posts = posts.filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now(),
        )
    # annotate добавляет каждому посту поле comment_count —
    # количество комментариев (используется в шаблоне post_card.html).
    return posts.annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')


def get_page_obj(request, posts):
    """Разбить публикации на страницы по POSTS_BY_PAGE штук.

    Номер страницы берётся из адреса: ?page=2.
    Возвращает объект текущей страницы page_obj,
    который шаблоны перебирают в цикле.
    """
    paginator = Paginator(posts, POSTS_BY_PAGE)
    return paginator.get_page(request.GET.get('page'))


def index(request):
    """Главная страница: все опубликованные посты с пагинацией."""
    page_obj = get_page_obj(request, get_posts())
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def category_posts(request, category_slug):
    """Страница категории: опубликованные посты этой категории.

    Если категория не найдена или снята с публикации — ошибка 404.
    """
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    page_obj = get_page_obj(request, get_posts(category.posts))
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': page_obj,
    })


def post_detail(request, post_id):
    """Страница одной публикации с формой и списком комментариев.

    Автор видит свой пост всегда (даже отложенный или снятый
    с публикации). Остальные — только опубликованный, иначе 404.
    """
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        # Чужой пост ищем только среди опубликованных.
        post = get_object_or_404(get_posts(), pk=post_id)
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': CommentForm(),
        # Комментарии уже отсортированы «от старых к новым» (Meta.ordering).
        'comments': post.comments.select_related('author'),
    })


def profile(request, username):
    """Страница пользователя: информация о нём и его публикации.

    Хозяин страницы видит все свои посты, включая отложенные
    и снятые с публикации. Другие посетители — только опубликованные.
    """
    user = get_object_or_404(User, username=username)
    posts = get_posts(user.posts, only_published=request.user != user)
    return render(request, 'blog/profile.html', {
        'profile': user,
        'page_obj': get_page_obj(request, posts),
    })


@login_required
def edit_profile(request):
    """Редактирование своего профиля (только для вошедшего пользователя).

    Форма заполняется данными текущего пользователя (instance=...),
    после сохранения переходим на страницу профиля.
    """
    form = UserEditForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    """Создание новой публикации (только для вошедших пользователей).

    request.FILES нужен, чтобы получить загруженную картинку.
    commit=False создаёт объект без записи в БД: сначала
    указываем автора, потом сохраняем.
    """
    form = PostForm(request.POST or None, files=request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """Редактирование публикации — только её автором.

    Чужого пользователя перенаправляем на страницу поста.
    Используется тот же шаблон, что и для создания: blog/create.html.
    """
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id)
    form = PostForm(
        request.POST or None, files=request.FILES or None, instance=post
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Удаление публикации её автором.

    GET — показываем страницу подтверждения (шаблон create.html сам
    выводит пост, когда в адресе есть /delete/).
    POST — удаляем пост и возвращаемся в профиль.
    """
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', request.user.username)
    # Форма нужна шаблону только для вывода данных поста (form.instance).
    return render(request, 'blog/create.html', {
        'form': PostForm(instance=post)
    })


@login_required
def add_comment(request, post_id):
    """Добавление комментария к публикации (только POST-запросом)."""
    post = get_object_or_404(get_posts(), pk=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
    return redirect('blog:post_detail', post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование комментария — только его автором."""
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/comment.html', {
        'form': form,
        'comment': comment,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаление комментария его автором.

    GET — страница подтверждения (шаблон comment.html показывает
    текст комментария, когда в адресе есть /delete_comment/).
    POST — удаляем и возвращаемся к посту.
    """
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/comment.html', {'comment': comment})


@require_POST
@login_required
def like_post(request, post_id):
    post = get_object_or_404(get_posts(), pk=post_id)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
    return redirect('blog:post_detail', post_id)