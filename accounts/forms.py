from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    PasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)

REQUIRED_PROFILE_FIELDS = (
    'email', 'last_name', 'first_name', 'gender',
    'age', 'weekly_reading_time', 'annual_reading_count',
)

PROFILE_FIELDS = REQUIRED_PROFILE_FIELDS + ('profile_image', 'categories')


class ProfileFieldsMixin:
    """두 폼이 공통으로 쓰는 필수값 지정 + Bootstrap 클래스 부여."""

    def setup_fields(self):
        for name in REQUIRED_PROFILE_FIELDS:
            if name in self.fields:
                self.fields[name].required = True
        if 'gender' in self.fields:
            # 빈 선택지('---------') 없이 라디오 버튼으로 표시
            self.fields['gender'].widget = forms.RadioSelect()
            self.fields['gender'].choices = get_user_model().GENDER_CHOICES
        if 'categories' in self.fields:
            self.fields['categories'].widget = forms.CheckboxSelectMultiple()
            self.fields['categories'].widget.choices = self.fields['categories'].choices
            self.fields['categories'].help_text = ''
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.RadioSelect):
                widget.attrs['class'] = 'form-check-input'
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = 'form-select'
            else:
                widget.attrs['class'] = 'form-control'


class CustomUserCreationForm(ProfileFieldsMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ('username',) + PROFILE_FIELDS

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setup_fields()


class CustomUserChangeForm(ProfileFieldsMixin, UserChangeForm):
    # 비밀번호는 change_password 화면에서 따로 변경한다.
    password = None

    class Meta(UserChangeForm.Meta):
        model = get_user_model()
        fields = PROFILE_FIELDS
        widgets = {
            'profile_image': forms.ClearableFileInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setup_fields()


class CustomPasswordChangeForm(ProfileFieldsMixin, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setup_fields()
