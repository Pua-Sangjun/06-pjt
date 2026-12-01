from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField('카테고리', max_length=20, unique=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    category = models.ForeignKey(
        Category,
        verbose_name='카테고리',
        on_delete=models.SET_NULL,
        null=True,
        related_name='books',
    )
    title = models.CharField('제목', max_length=100)
    description = models.TextField('설명')
    rating = models.FloatField(
        '회원 리뷰 평점',
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )
    author = models.CharField('저자', max_length=50)
    # F625: AI가 생성한 작가 정보 (BookForm에서는 입력받지 않음)
    author_info = models.TextField('작가 정보', blank=True)
    author_works = models.JSONField('작가 대표작', default=list, blank=True)
    author_image = models.URLField('작가 사진', blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='books',
    )

    def __str__(self):
        return self.title


class Thread(models.Model):
    book = models.ForeignKey('books.Book', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    like_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='like_threads', blank=True
    )
    title = models.CharField(max_length=100)
    content = models.TextField()
    reading_date = models.DateField()
    cover_image = models.ImageField(upload_to='thread_covers/', blank=True)
    # 커버를 만들 때 AI가 뽑은 감정 키워드 5개
    mood_keywords = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('books:thread_detail', args=[self.pk])


class Comment(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content
