"""카테고리 장르 7종을 기본 데이터로 넣는다. (F628)

migrate 만 하면 카테고리가 생기도록 fixture 대신 데이터 마이그레이션으로 관리한다.
이미 loaddata 로 넣은 DB 에서도 중복되지 않도록 get_or_create 를 쓴다.
"""
from django.db import migrations

CATEGORY_NAMES = [
    '소설/시/희곡',
    '경제/경영',
    '자기계발',
    '인문/교양',
    '취미/실용',
    '어린이/청소년',
    '과학',
]


def load_categories(apps, schema_editor):
    Category = apps.get_model('books', 'Category')
    for name in CATEGORY_NAMES:
        Category.objects.get_or_create(name=name)


def unload_categories(apps, schema_editor):
    Category = apps.get_model('books', 'Category')
    Category.objects.filter(name__in=CATEGORY_NAMES).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('books', '0005_thread_mood_keywords'),
    ]

    operations = [
        migrations.RunPython(load_categories, unload_categories),
    ]
