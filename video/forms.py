from django import forms
from comment.models import Comment


class CommentForm(forms.ModelForm):
    """A form for creating a new comment.

    This form is used to collect the content of a comment from the user.
    """
    content = forms.CharField(
        error_messages={'required': 'Comment cannot be empty.'},
        widget=forms.Textarea(attrs={'placeholder': 'Leave a comment'})
    )

    class Meta:
        """Metadata for the CommentForm."""
        model = Comment
        fields = ['content']