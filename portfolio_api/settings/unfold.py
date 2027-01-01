"""Look and sidebar of the admin (django-unfold)."""
from django.urls import reverse


def _list(model):
    """Link to an admin list. Looked up by name, so a custom ADMIN_URL works.

    Returns a function that Unfold calls when it draws the sidebar. Don't use
    reverse_lazy here: Vercel prints every setting during the build, which would
    load the site's URLs before Django is ready and stop the deploy.
    """
    return lambda request: reverse(f"admin:{model}_changelist")


UNFOLD = {
    "SITE_TITLE": "Portfolio Admin",
    "SITE_HEADER": "Anoj Rawal",
    "SITE_URL": "/",
    "SITE_SYMBOL": "code",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "font": {
            "subtle-light": "100 116 139",
            "subtle-dark":  "148 163 184",
            "default-light": "11 43 48",
            "default-dark":  "223 240 242",
            "important-light": "7 26 32",
            "important-dark":  "244 250 251",
        },
        # Teal Blue / Cyan palette  (matches --color-accent: #0e7490)
        "primary": {
            "50":  "236 253 252",
            "100": "204 251 241",
            "200": "153 246 228",
            "300": "94 234 212",
            "400": "45 212 191",
            "500": "20 184 166",
            "600": "13 148 136",
            "700": "15 118 110",
            "800": "17 94 89",
            "900": "19 78 74",
            "950": "4 47 46",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Content",
                "items": [
                    {"title": "Blog Posts", "icon": "article", "link": _list("blog_blogpost")},
                    {"title": "Projects", "icon": "work", "link": _list("projects_project")},
                    {"title": "Comments", "icon": "comment", "link": _list("blog_blogcomment")},
                ],
            },
            {
                "title": "Resume",
                "items": [
                    {"title": "Experience", "icon": "business_center", "link": _list("resume_experience")},
                    {"title": "Education", "icon": "school", "link": _list("resume_education")},
                ],
            },
            {
                "title": "Contacts",
                "items": [
                    {"title": "Messages", "icon": "mail", "link": _list("contact_contactmessage")},
                    {"title": "Newsletter", "icon": "notifications", "link": _list("contact_newsletter")},
                ],
            },
            {
                "title": "Users",
                "items": [
                    {"title": "Users", "icon": "person", "link": _list("auth_user")},
                    {"title": "Profiles", "icon": "manage_accounts", "link": _list("users_userprofile")},
                ],
            },
        ],
    },
}
