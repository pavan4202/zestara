from helpers import AuthorRequiredMixin, get_page_list
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import *
from django.views import generic
#from ratelimit.decorators import ratelimit

from .models import Feedback

from .forms import ProfileForm, SignUpForm, UserLoginForm, ChangePwdForm, FeedbackForm
# Create your views here.

User = get_user_model()


def login(request):
    """Handles user login.

    On POST, authenticates the user and logs them in. On GET, displays the
    login form.

    Args:
        request: The HttpRequest object.

    Returns:
        A redirect to the 'next' page on successful login, or renders the
        login page with the form.
    """
    if request.method == 'POST':
        next_url = request.POST.get('next', '/')
        form = UserLoginForm(request=request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                auth_login(request, user)
                return redirect(next_url)
    else:
        next_url = request.GET.get('next', '/')
        form = UserLoginForm()
    return render(request, 'registration/login.html', {'form': form, 'next': next_url})


def signup(request):
    """Handles user registration.

    On POST, validates the sign-up form and creates a new user. On GET,
    displays the registration form.

    Args:
        request: The HttpRequest object.

    Returns:
        A redirect to the home page on successful registration, or renders the
        signup page with the form.
    """
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password2')
            user = authenticate(username=username, password=raw_password)
            auth_login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


def logout(request):
    """Logs the user out and redirects to the home page.

    Args:
        request: The HttpRequest object.

    Returns:
        A redirect to the home page.
    """
    auth_logout(request)
    return redirect('home')


@login_required
def toggle_subscription(request, pk):
    """Toggles the subscription status for the current user to the user with the given pk.

    Args:
        request: The HttpRequest object.
        pk (int): The primary key of the user to subscribe/unsubscribe to.

    Returns:
        A redirect to the profile page of the user being subscribed/unsubscribed to.
    """
    creator = get_object_or_404(User, pk=pk)
    user = request.user

    if creator in user.subscriptions.all():
        user.subscriptions.remove(creator)
        messages.success(request, f"You have unsubscribed from {creator.username}.")
    else:
        user.subscriptions.add(creator)
        messages.success(request, f"You have subscribed to {creator.username}.")

    return redirect('users:profile', pk=pk)


def change_password(request):
    """Handles password changes for the currently logged-in user.

    Args:
        request: The HttpRequest object.

    Returns:
        Renders the change password page with a form. On successful password
        change, it redirects back to the same page with a success message.
    """
    if request.method == 'POST':
        form = ChangePwdForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to keep the user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('users:change_password')
    else:
        form = ChangePwdForm(request.user)
    return render(request, 'registration/change_password.html', {'form': form})


class ProfileView(LoginRequiredMixin, AuthorRequiredMixin, generic.UpdateView):
    """A view for updating a user's profile.

    Requires the user to be logged in and to be the owner of the profile.
    """
    model = User
    form_class = ProfileForm
    template_name = 'users/profile.html'

    def get_success_url(self):
        """Redirects to the profile page on successful update."""
        messages.success(self.request, "Profile saved successfully.")
        return reverse('users:profile', kwargs={'pk': self.request.user.pk})




class CollectListView(generic.ListView):
    """A view for displaying a list of videos collected by a user."""
    model = User
    template_name = 'users/collect_videos.html'
    context_object_name = 'video_list'
    paginate_by = 10

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        page_list = get_page_list(paginator, page)
        context['page_list'] = page_list
        return context

    def get_queryset(self):
        """Returns the list of collected videos for the user."""
        user = get_object_or_404(User, pk=self.kwargs.get('pk'))
        return user.collected_videos.all()


class FeedbackView(LoginRequiredMixin, generic.CreateView):
    """A view for submitting feedback.

    Requires the user to be logged in.
    """
    model = Feedback
    form_class = FeedbackForm
    template_name = 'users/feedback.html'

    def post(self, request, *args, **kwargs):
        """Handles the POST request, with rate limiting."""
        was_limited = getattr(request, 'limited', False)
        if was_limited:
            messages.warning(self.request, "Slow down! You're submitting too frequently.")
            return render(request, 'users/feedback.html', {'form': FeedbackForm()})
        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        """Redirects to the feedback page on successful submission."""
        messages.success(self.request, "Thank you for your feedback!")
        return reverse('users:feedback')


class LikeListView(generic.ListView):
    """A view for displaying a list of videos liked by a user."""
    model = User
    template_name = 'users/like_videos.html'
    context_object_name = 'video_list'
    paginate_by = 10

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        page_list = get_page_list(paginator, page)
        context['page_list'] = page_list
        return context

    def get_queryset(self):
        """Returns the list of liked videos for the user."""
        user = get_object_or_404(User, pk=self.kwargs.get('pk'))
        return user.liked_videos.all()


class SubscriptionListView(generic.ListView):
    """A view for displaying a list of users that the current user is subscribed to."""
    model = User
    template_name = 'users/subscription_list.html'
    context_object_name = 'user_list'
    paginate_by = 10

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        page_list = get_page_list(paginator, page)
        context['page_list'] = page_list
        return context

    def get_queryset(self):
        """Returns the list of subscriptions for the user."""
        user = get_object_or_404(User, pk=self.kwargs.get('pk'))
        return user.subscriptions.all()