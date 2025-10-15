from datetime import date, datetime
from django.utils.timezone import is_aware
from datetime import timezone

from django import template
register = template.Library()


@register.filter
def time_since(value, default="just now"):
    """
    Returns a human-readable string representing the time since the given date.

    Args:
        value (datetime): The date to compare against.
        default (str): The default string to return if the time is very recent.

    Returns:
        str: A string like "2 days ago", "3 hours ago", etc.
    """
    if not isinstance(value, date):
        return value
    now = datetime.now(timezone.utc if is_aware(value) else None)
    diff = now - value
    periods = (
        (diff.days / 365, "year"),
        (diff.days / 30, "month"),
        (diff.days / 7, "week"),
        (diff.days, "day"),
        (diff.seconds / 3600, "hour"),
        (diff.seconds / 60, "minute"),
        (diff.seconds, "second"),
    )
    for period, singular in periods:
        if int(period) > 0:
            plural = "s" if int(period) > 1 else ""
            return f"{int(period)} {singular}{plural} ago"
    return default


@register.simple_tag
def user_liked_class(video, user):
    """
    Returns a CSS class name based on whether the user has liked the video.

    Args:
        video (Video): The video object.
        user (User): The user object.

    Returns:
        str: "red" if the user has liked the video, "grey" otherwise.
    """
    return "red" if video.user_liked(user) == 0 else "grey"


@register.simple_tag
def user_collected_class(video, user):
    """
    Returns a CSS class name based on whether the user has collected the video.

    Args:
        video (Video): The video object.
        user (User): The user object.

    Returns:
        str: "red" if the user has collected the video, "grey" otherwise.
    """
    return "red" if video.user_collected(user) == 0 else "grey"