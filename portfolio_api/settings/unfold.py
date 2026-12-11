from portfolio_api.settings.base import * 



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
                    {"title": "Blog Posts", "icon": "article", "link": "/admin/blog/blogpost/"},
                    {"title": "Projects", "icon": "work", "link": "/admin/projects/project/"},
                    {"title": "Comments", "icon": "comment", "link": "/admin/blog/blogcomment/"},
                ],
            },
            {
                "title": "Contacts",
                "items": [
                    {"title": "Messages", "icon": "mail", "link": "/admin/contact/contactmessage/"},
                    {"title": "Newsletter", "icon": "notifications", "link": "/admin/contact/newsletter/"},
                ],
            },
            {
                "title": "Users",
                "items": [
                    {"title": "Users", "icon": "person", "link": "/admin/auth/user/"},
                    {"title": "Profiles", "icon": "manage_accounts", "link": "/admin/users/userprofile/"},
                ],
            },
        ],
    },
}