import smtplib

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mass_mail, send_mail
from django.http import HttpResponseBadRequest, HttpResponse
from django.shortcuts import *
from django.utils.html import strip_tags
from django.views.generic import View


def get_page_list(paginator, page):
    """Generates a list of page numbers for pagination.

    This function creates a list of up to 10 page numbers to display in a
    pagination control, centered around the current page.

    Args:
        paginator: The Paginator object.
        page: The current Page object.

    Returns:
        A list of page numbers.
    """
    if paginator.num_pages > 10:
        if page.number <= 5:
            start_page = 1
        elif page.number > paginator.num_pages - 5:
            start_page = paginator.num_pages - 9
        else:
            start_page = page.number - 5
        page_list = list(range(start_page, start_page + 10))
    else:
        page_list = list(range(1, paginator.num_pages + 1))

    return page_list


def ajax_required(f):
    """A decorator to ensure that a view is only accessible via AJAX requests."""
    def wrap(request, *args, **kwargs):
        if not request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return HttpResponseBadRequest("AJAX request required.")
        return f(request, *args, **kwargs)

    wrap.__doc__ = f.__doc__
    wrap.__name__ = f.__name__
    return wrap


def send_html_email(subject, html_message, to_list):
    """Sends an email with an HTML body.

    Args:
        subject (str): The subject of the email.
        html_message (str): The HTML content of the email.
        to_list (list): A list of recipient email addresses.
    """
    plain_message = strip_tags(html_message)
    from_email = settings.EMAIL_HOST_USER
    send_mail(subject, plain_message, from_email, to_list, html_message=html_message)


def send_email(subject, content, to_list):
    """Sends a plain text email to multiple recipients.

    Args:
        subject (str): The subject of the email.
        content (str): The plain text content of the email.
        to_list (list): A list of recipient email addresses.

    Returns:
        An HttpResponse indicating success or failure.
    """
    try:
        message = (subject, content, settings.EMAIL_HOST_USER, to_list)
        send_mass_mail((message,))
    except smtplib.SMTPException as e:
        print(f"Failed to send email: {e}")
        return HttpResponse("fail")
    return HttpResponse("success")


class AuthorRequiredMixin(View):
    """A mixin to ensure that the current user is the author of the object."""

    def dispatch(self, request, *args, **kwargs):
        """Checks if the request user is the same as the object's user."""
        if self.get_object() != self.request.user:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class AdminUserRequiredMixin(View):
    """A mixin to ensure that the current user is a staff member."""

    def dispatch(self, request, *args, **kwargs):
        """Redirects to the admin login page if the user is not staff."""
        if not self.request.user.is_staff:
            return redirect('myadmin:login')
        return super().dispatch(request, *args, **kwargs)


class SuperUserRequiredMixin(View):
    """A mixin to ensure that the current user is a superuser."""

    def dispatch(self, request, *args, **kwargs):
        """Returns a 'Permission Denied' response if the user is not a superuser."""
        if not self.request.user.is_superuser:
            return HttpResponse('Permission Denied')
        return super().dispatch(request, *args, **kwargs)