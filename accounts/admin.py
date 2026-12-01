from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('어린왕자의 서재 회원 정보', {
            'fields': (
                'gender', 'age', 'weekly_reading_time',
                'annual_reading_count', 'profile_image', 'followings', 'categories',
            ),
        }),
    )
    list_display = ('username', 'email', 'last_name', 'first_name', 'is_staff')
