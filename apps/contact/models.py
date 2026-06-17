from django.db import models
from django.core.mail import send_mail
from django.conf import settings


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    replied = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Message from {self.name} - {self.subject}"
    
    def mark_as_read(self):
        self.is_read = True
        self.save()
    
    def send_confirmation_email(self):
        subject = f"We received your message - {self.subject}"
        message = f"Hi {self.name},\n\nThank you for reaching out to us. We have received your message and will get back to you soon.\n\nBest regards"
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [self.email])


class Newsletter(models.Model):
    email = models.EmailField(unique=True)
    subscribed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.email

