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
    content = forms.CharField(max_length=2000, widget=forms.Textarea(attrs={'rows': 5}))

    class Meta:
        model = BlogComment
        fields = ['author', 'email', 'content']
        widgets = {
            'author': forms.TextInput(attrs={'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
        }
