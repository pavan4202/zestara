from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from users.models import User
from video.models import Video, Classification
from .models import Setting


class UserLoginForm(AuthenticationForm):
    """A form for authenticating admin users."""
    username = forms.CharField(
        min_length=4, max_length=30,
        error_messages={
            'min_length': 'Username must be at least 4 characters long.',
            'max_length': 'Username cannot be more than 30 characters long.',
            'required': 'Username is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter your username'})
    )
    password = forms.CharField(
        max_length=30,
        error_messages={
            'max_length': 'Password cannot be more than 30 characters long.',
            'required': 'Password is required.',
        },
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'})
    )

    class Meta:
        """Metadata for the UserLoginForm."""
        model = User
        fields = ['username', 'password']

    error_messages = {'invalid_login': 'Invalid username or password.'}


class VideoPublishForm(forms.ModelForm):
    """A form for publishing a new video."""
    title = forms.CharField(
        min_length=4, max_length=200, required=True,
        error_messages={
            'min_length': 'Title must be at least 4 characters long.',
            'max_length': 'Title cannot be more than 200 characters long.',
            'required': 'Title is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter the title'})
    )
    desc = forms.CharField(
        min_length=4, max_length=200, required=True,
        error_messages={
            'min_length': 'Description must be at least 4 characters long.',
            'max_length': 'Description cannot be more than 200 characters long.',
            'required': 'Description is required.',
        },
        widget=forms.Textarea(attrs={'placeholder': 'Enter the description'})
    )
    cover = forms.ImageField(
        required=True,
        error_messages={'required': 'Cover image is required.'},
        widget=forms.FileInput(attrs={'class': 'n'})
    )
    status = forms.CharField(
        min_length=1, max_length=1, required=False,
        widget=forms.HiddenInput(attrs={'value': '0'})
    )

    class Meta:
        """Metadata for the VideoPublishForm."""
        model = Video
        fields = ['title', 'desc', 'status', 'cover', 'classification']


class VideoEditForm(forms.ModelForm):
    """A form for editing an existing video."""
    title = forms.CharField(
        min_length=4, max_length=200, required=True,
        error_messages={
            'min_length': 'Title must be at least 4 characters long.',
            'max_length': 'Title cannot be more than 200 characters long.',
            'required': 'Title is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter the title'})
    )
    desc = forms.CharField(
        min_length=4, max_length=200, required=True,
        error_messages={
            'min_length': 'Description must be at least 4 characters long.',
            'max_length': 'Description cannot be more than 200 characters long.',
            'required': 'Description is required.',
        },
        widget=forms.Textarea(attrs={'placeholder': 'Enter the description'})
    )
    cover = forms.ImageField(
        required=True,
        error_messages={'required': 'Cover image is required.'},
        widget=forms.FileInput(attrs={'class': 'n'})
    )
    status = forms.CharField(
        min_length=1, max_length=1, required=False,
        widget=forms.HiddenInput()
    )

    class Meta:
        """Metadata for the VideoEditForm."""
        model = Video
        fields = ['title', 'desc', 'status', 'cover', 'classification']


class UserAddForm(forms.ModelForm):
    """A form for adding a new user."""
    username = forms.CharField(
        min_length=4, max_length=30,
        error_messages={
            'min_length': 'Username must be at least 4 characters long.',
            'max_length': 'Username cannot be more than 30 characters long.',
            'required': 'Username is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter a username'})
    )
    password = forms.CharField(
        min_length=8, max_length=30,
        error_messages={
            'min_length': 'Password must be at least 8 characters long.',
            'max_length': 'Password cannot be more than 30 characters long.',
            'required': 'Password is required.',
        },
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter a password'})
    )

    class Meta:
        """Metadata for the UserAddForm."""
        model = User
        fields = ['username', 'password', 'is_staff']


def username_validate(value):
    """Validates that the username is not 'admin'."""
    if value == "admin":
        raise ValidationError('Cannot edit the super administrator account.')


class UserEditForm(forms.ModelForm):
    """A form for editing an existing user."""
    username = forms.CharField(
        min_length=4, max_length=30, required=True,
        validators=[username_validate],
        error_messages={
            'min_length': 'Username must be at least 4 characters long.',
            'max_length': 'Username cannot be more than 30 characters long.',
            'required': 'Username is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter a username'})
    )

    class Meta:
        """Metadata for the UserEditForm."""
        model = User
        fields = ['username', 'is_staff']


class ClassificationAddForm(forms.ModelForm):
    """A form for adding a new classification."""
    title = forms.CharField(
        min_length=2, max_length=30, required=True,
        error_messages={
            'min_length': 'Title must be at least 2 characters long.',
            'max_length': 'Title cannot be more than 30 characters long.',
            'required': 'Title is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter a title'})
    )

    class Meta:
        """Metadata for the ClassificationAddForm."""
        model = Classification
        fields = ['title', 'status']


class ClassificationEditForm(forms.ModelForm):
    """A form for editing an existing classification."""
    title = forms.CharField(
        min_length=2, max_length=30, required=True,
        error_messages={
            'min_length': 'Title must be at least 2 characters long.',
            'max_length': 'Title cannot be more than 30 characters long.',
            'required': 'Title is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter a title'})
    )

    class Meta:
        """Metadata for the ClassificationEditForm."""
        model = Classification
        fields = ['title', 'status']


class SettingForm(forms.ModelForm):
    """A form for updating site settings."""
    site_name = forms.CharField(
        min_length=2, max_length=50, required=True,
        error_messages={
            'min_length': 'Site name must be at least 2 characters long.',
            'max_length': 'Site name cannot be more than 50 characters long.',
            'required': 'Site name is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Enter the site name'})
    )
    site_description = forms.CharField(
        min_length=4, max_length=200, required=True,
        error_messages={
            'min_length': 'Site description must be at least 4 characters long.',
            'max_length': 'Site description cannot be more than 200 characters long.',
            'required': 'Site description is required.',
        },
        widget=forms.Textarea(attrs={'placeholder': 'Enter the site description'})
    )

    class Meta:
        """Metadata for the SettingForm."""
        model = Setting
        fields = ['site_name', 'site_description']