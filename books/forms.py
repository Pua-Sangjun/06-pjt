from django import forms

from .models import Book, Comment, Thread


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ('category', 'title', 'author', 'rating', 'description')
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'author': forms.TextInput(attrs={'class': 'form-control'}),
            'rating': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 0, 'max': 5, 'step': 0.1}
            ),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }


class ThreadForm(forms.ModelForm):
    class Meta:
        model = Thread
        fields = ('title', 'content', 'reading_date')
        labels = {'title': '제목', 'content': '내용', 'reading_date': '독서일'}
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
            'reading_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('content',)
        labels = {'content': ''}
        widgets = {
            'content': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '댓글을 남겨보세요…', 'aria-label': '댓글'}),
        }
