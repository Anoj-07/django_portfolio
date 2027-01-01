from django.shortcuts import render

from .limits import MINUTE, is_limited

LOGIN_FAILURES = ('login-failed', 10, 15 * MINUTE)  # scope, limit, seconds

PERMISSIONS_POLICY = 'camera=(), geolocation=(), microphone=(), payment=(), usb=()'

# The admin theme uses Alpine.js and inline styles, which the strict policy in
# settings.SECURE_CSP blocks. Nothing may load from or post to other sites here either.
ADMIN_CSP = (
    "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
    "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; "
    "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
)


class SecurityMiddleware:
    """Login throttling, plus headers Django doesn't set itself."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers.setdefault('Permissions-Policy', PERMISSIONS_POLICY)
        match = request.resolver_match
        if match and match.app_name == 'admin':
            response.headers['Content-Security-Policy'] = ADMIN_CSP
        return response

    def process_view(self, request, view, args, kwargs):
        is_login = request.resolver_match.view_name == 'admin:login'
        if is_login and request.method == 'POST' and is_limited(request, *LOGIN_FAILURES):
            return render(request, '429.html', status=429)
