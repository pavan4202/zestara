from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.core.exceptions import ValidationError
from .models import User, Feedback


def avatar_file_size(value):
    """Validates that the avatar file size does not exceed a given limit.

    Args:
        value: The file object to validate.

    Raises:
        ValidationError: If the file size is larger than the limit.
    """
    limit = 5 * 1024 * 1024
    if value.size > limit:
        raise ValidationError('The avatar file is too large, please limit it to 5MB.')


class ProfileForm(forms.ModelForm):
    """A form for updating a user's profile information."""
    nickname = forms.CharField(
        min_length=1, max_length=20, required=False,
        error_messages={
            'min_length': 'Nickname must be at least 1 character long.',
            'max_length': 'Nickname cannot be more than 20 characters long.',
        },
        widget=forms.TextInput()
    )
    avatar = forms.ImageField(
        required=False, validators=[avatar_file_size],
        widget=forms.FileInput(attrs={'class': 'n'})
    )
    email = forms.EmailField(
        required=True,
        error_messages={'invalid': 'Please enter a valid email address.'},
        widget=forms.EmailInput()
    )
    gender = forms.CharField(
        min_length=1, max_length=1, required=False,
        widget=forms.HiddenInput()
    )
    mobile = forms.CharField(
        min_length=10, max_length=10, required=False,
        error_messages={
            'min_length': 'Please enter a valid 10-digit mobile number.',
            'max_length': 'Please enter a valid 10-digit mobile number.',
        },
        widget=forms.NumberInput()
    )

    class Meta:
        """Metadata for the ProfileForm."""
        model = User
        fields = ['nickname', 'avatar', 'email', 'gender', 'mobile']


class UserLoginForm(AuthenticationForm):
    """A form for authenticating users."""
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
        min_length=4, max_length=30,
        error_messages={
            'min_length': 'Password must be at least 4 characters long.',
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


class SignUpForm(UserCreationForm):
    """A form for creating new user accounts."""
    username = forms.CharField(
        min_length=4, max_length=30,
        error_messages={
            'min_length': 'Username must be at least 4 characters long.',
            'max_length': 'Username cannot be more than 30 characters long.',
            'required': 'Username is required.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Choose a username'})
    )
    password2 = forms.CharField(
        min_length=4, max_length=30,
        error_messages={
            'min_length': 'Password must be at least 4 characters long.',
            'max_length': 'Password cannot be more than 30 characters long.',
            'required': 'Password confirmation is required.',
        },
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm your password'})
    )

    class Meta:
        """Metadata for the SignUpForm."""
        model = User
        fields = ('username',)

    error_messages = {'password_mismatch': 'The two passwords do not match.'}


class ChangePwdForm(PasswordChangeForm):
    """A form for changing a user's password."""
    old_password = forms.CharField(
        error_messages={'required': 'Old password is required.'},
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your old password'})
    )
    new_password1 = forms.CharField(
        error_messages={'required': 'New password is required.'},
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your new password'})
    )
    new_password2 = forms.CharField(
        error_messages={'required': 'Please confirm your new password.'},
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm your new password'})
    )


class SubscribeForm(forms.ModelForm):
    """A form for managing a user's subscription status."""

    class Meta:
        """Metadata for the SubscribeForm."""
        model = User
        fields = ['subscribe']


class FeedbackForm(forms.ModelForm):
    """A form for submitting user feedback."""
    content = forms.CharField(
        min_length=4, max_length=200,
        error_messages={
            'min_length': 'Feedback must be at least 4 characters long.',
            'max_length': 'Feedback cannot be more than 200 characters long.',
            'required': 'Feedback content is required.',
        },
        widget=forms.Textarea(attrs={'placeholder': 'Enter your feedback'})
    )
    contact = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your contact information (optional)'})
    )

    class Meta:
        """Metadata for the FeedbackForm."""
        model = Feedback
        fields = ['content', 'contact']