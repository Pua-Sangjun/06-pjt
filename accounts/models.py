from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    GENDER_CHOICES = [
        ('M', '남성'),
        ('F', '여성'),
    ]

    # username, password, first_name(이름), last_name(성), email 은 AbstractUser 제공
    gender = models.CharField('성별', max_length=1, choices=GENDER_CHOICES, blank=True)
    age = models.PositiveIntegerField('나이', null=True, blank=True)
    weekly_reading_time = models.PositiveIntegerField(
        '주간 평균 독서 시간(시간)', null=True, blank=True
    )
    annual_reading_count = models.PositiveIntegerField(
        '연간 독서량(권)', null=True, blank=True
    )
    profile_image = models.ImageField(
        '프로필 사진', upload_to='profile_images/', blank=True
    )
    followings = models.ManyToManyField(
        'self', symmetrical=False, related_name='followers', blank=True
    )
    # F628: 선호 장르 (다중 선택)
    categories = models.ManyToManyField(
        'books.Category', verbose_name='관심 장르', related_name='users', blank=True
    )

    def __str__(self):
        return self.username
