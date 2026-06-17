# contact/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import CreateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.urls import reverse_lazy
from django.contrib import messages
from .models import ContactMessage, Newsletter
from .forms import ContactMessageForm, NewsletterForm


class ContactCreateView(CreateView):
    model         = ContactMessage
    form_class    = ContactMessageForm
    template_name = 'contact/contact_form.html'   # ← your contact page
    success_url   = reverse_lazy('contact:success')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Your message has been sent successfully!')
        return response

    def form_invalid(self, form):
        messages.error(self.request, 'Please fix the errors below and try again.')
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Mirror the homepage logic: prefer a specific username, fallback to first active user
        from django.contrib.auth.models import User
        from apps.users.models import UserProfile

        about_user = User.objects.filter(username__iexact='anojrawal', is_active=True).first()
        if not about_user:
            about_user = User.objects.filter(is_active=True).first()

        profile = None
        if about_user:
            profile = UserProfile.objects.get_or_create(user=about_user)[0]

        # Provide contact details to the template with sensible fallbacks
        contact_email = about_user.email if about_user and about_user.email else ''
        contact_phone = profile.phone if profile and profile.phone else ''
        contact_location = profile.location if profile and profile.location else ''

        context.update({
            'contact_email': contact_email,
            'contact_phone': contact_phone,
            'contact_location': contact_location,
        })
        return context


def contact_success(request):
    return render(request, 'contact/contact_success.html')  # ← was wrong template


@require_POST
def subscribe_newsletter(request):
    form = NewsletterForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, 'You have been subscribed to our newsletter!')
    return redirect('/')


class MessageListView(LoginRequiredMixin, ListView):
    model               = ContactMessage
    template_name       = 'contact/message_list.html'  # ← was wrong template
    context_object_name = 'contact_messages'
    paginate_by         = 20

    def get_queryset(self):
        return ContactMessage.objects.all().order_by('-created_at')


@require_POST
@login_required
def mark_message_as_replied(request, pk):
    if not request.user.is_staff:
        return redirect('contact:list')
    message = get_object_or_404(ContactMessage, pk=pk)
    message.replied = True
    message.save()
    messages.success(request, 'Message marked as replied!')
    return redirect('contact:list')