import logging

from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from .forms import BookForm, CommentForm, ThreadForm
from .models import Book, Category, Comment, Thread
from .utils import fill_author_info, generate_cover

logger = logging.getLogger(__name__)


@require_safe
def index(request):
    # 카드에 보여줄 대표 표지: 커버가 있는 최신 쓰레드
    covers = Prefetch(
        'thread_set',
        queryset=Thread.objects.exclude(cover_image='').order_by('-pk'),
        to_attr='covers',
    )
    books = Book.objects.select_related('category').prefetch_related(covers).order_by('-pk')
    categories = Category.objects.order_by('pk')

    # ?category=<pk> 로 카테고리 필터링
    selected = request.GET.get('category')
    if selected and selected.isdigit():
        selected = int(selected)
        books = books.filter(category_id=selected)
    else:
        selected = None

    context = {
        'books': books,
        'categories': categories,
        'selected': selected,
    }
    return render(request, 'books/index.html', context)


@login_required
@require_http_methods(['GET', 'POST'])
def create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.user = request.user
            fill_author_info(book)
            book.save()
            return redirect('books:detail', book.pk)
    else:
        form = BookForm()
    context = {
        'form': form,
    }
    return render(request, 'books/create.html', context)


@require_safe
def detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    context = {
        'book': book,
        # 대표 표지: 커버가 있는 최신 쓰레드 (도서 목록 카드와 같은 기준)
        'cover': book.thread_set.exclude(cover_image='').order_by('-pk').first(),
    }
    return render(request, 'books/detail.html', context)


@login_required
@require_http_methods(['GET', 'POST'])
def update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.user != book.user:
        return redirect('books:detail', book.pk)

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            book = form.save(commit=False)
            # 저자가 바뀌었거나 아직 작가 정보가 없으면 다시 생성
            if 'author' in form.changed_data or not book.author_info:
                fill_author_info(book)
            book.save()
            return redirect('books:detail', book.pk)
    else:
        form = BookForm(instance=book)
    context = {
        'book': book,
        'form': form,
    }
    return render(request, 'books/update.html', context)


@login_required
@require_POST
def delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.user != book.user:
        return redirect('books:detail', book.pk)
    book.delete()
    return redirect('books:index')


@login_required
@require_http_methods(['GET', 'POST'])
def thread_create(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    if request.method == 'POST':
        form = ThreadForm(request.POST)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.book = book
            thread.user = request.user
            thread.save()
            # 커버 생성이 실패해도 쓰레드 저장은 유지
            try:
                generate_cover(thread)
            except Exception:
                logger.exception('thread %s 커버 생성 실패', thread.pk)
            return redirect('books:thread_detail', thread.pk)
    else:
        form = ThreadForm()
    return render(request, 'books/thread_create.html', {'form': form, 'book': book})


@require_http_methods(['GET'])
def thread_detail(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    context = {
        'thread': thread,
        'comments': thread.comment_set.select_related('user'),
        'comment_form': CommentForm(),
    }
    return render(request, 'books/thread_detail.html', context)


@login_required
@require_http_methods(['GET', 'POST'])
def thread_update(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    if request.user != thread.user:
        return redirect('books:thread_detail', thread.pk)
    if request.method == 'POST':
        form = ThreadForm(request.POST, instance=thread)
        if form.is_valid():
            form.save()
            return redirect('books:thread_detail', thread.pk)
    else:
        form = ThreadForm(instance=thread)
    return render(request, 'books/thread_update.html', {'form': form, 'thread': thread})


@login_required
@require_POST
def thread_delete(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    book_pk = thread.book.pk
    if request.user == thread.user:
        thread.delete()
        return redirect('books:detail', book_pk)
    return redirect('books:thread_detail', thread.pk)


@login_required
@require_POST
def like(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    if thread.like_users.filter(pk=request.user.pk).exists():
        thread.like_users.remove(request.user)
    else:
        thread.like_users.add(request.user)
    return redirect('books:thread_detail', thread.pk)


@login_required
@require_POST
def comment_create(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.thread = thread
        comment.user = request.user
        comment.save()
    return redirect('books:thread_detail', thread.pk)


@login_required
@require_POST
def comment_delete(request, thread_pk, comment_pk):
    comment = get_object_or_404(Comment, pk=comment_pk, thread_id=thread_pk)
    if request.user == comment.user:
        comment.delete()
    return redirect('books:thread_detail', thread_pk)
