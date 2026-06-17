from django import forms
from .models import BlogPost, BlogComment


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title', 'content', 'excerpt', 'featured_image', 'status', 'tags']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'content': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full h-56'}),
            'excerpt': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full h-32'}),
            'featured_image': forms.FileInput(attrs={'class': 'file-input file-input-bordered w-full'}),
            'status': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'tags': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
        }


class BlogCommentForm(forms.ModelForm):
    class Meta:
        model = BlogComment
        fields = ['author', 'email', 'content']
        widgets = {
            'author': forms.TextInput(attrs={'class': 'input input-bordered w-full', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'input input-bordered w-full', 'placeholder': 'Your Email'}),
            'content': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full h-32', 'placeholder': 'Your Comment'}),
        }
