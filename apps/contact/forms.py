# contact/forms.py

from django import forms
from .models import ContactMessage, Newsletter


class ContactMessageForm(forms.ModelForm):
    message = forms.CharField(max_length=5000, widget=forms.Textarea(attrs={
        'placeholder': 'Tell me what you have in mind…',
        'rows': 5,
    }))

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Your name',
                'autocomplete': 'name',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'you@example.com',
                'autocomplete': 'email',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+1 (555) 000-0000',
                'autocomplete': 'tel',
            }),
            'subject': forms.TextInput(attrs={
                'placeholder': 'What is this about?',
            }),
        }


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = Newsletter
        fields = ['email']
        widgets = {
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email',
                'autocomplete': 'email',
                'required': True,
            }),
        }