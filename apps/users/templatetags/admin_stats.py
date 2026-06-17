from django import template
from django.db.models import Avg

register = template.Library()


@register.simple_tag
def get_admin_stats():
    """Return a dict of site statistics for the admin dashboard charts."""
    stats = {}
    try:
        from apps.blog.models import BlogPost, BlogComment
    except Exception:
        BlogPost = BlogComment = None

    try:
        from apps.projects.models import Project
    except Exception:
        Project = None

    try:
        from apps.contact.models import ContactMessage, Newsletter
    except Exception:
        ContactMessage = Newsletter = None

    try:
        from apps.users.models import UserProfile
    except Exception:
        UserProfile = None

    stats['blog_posts'] = BlogPost.objects.count() if BlogPost else 0
    stats['blog_comments'] = BlogComment.objects.count() if BlogComment else 0
    stats['projects'] = Project.objects.count() if Project else 0
    stats['messages'] = ContactMessage.objects.count() if ContactMessage else 0
    stats['subscribers'] = Newsletter.objects.count() if Newsletter else 0
    # average experience years across profiles
    if UserProfile:
        avg = UserProfile.objects.aggregate(avg_exp=Avg('experience_years'))['avg_exp']
        stats['avg_experience'] = round(avg or 0, 1)
    else:
        stats['avg_experience'] = 0

    return stats
