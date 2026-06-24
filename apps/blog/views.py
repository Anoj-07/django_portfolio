from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.db.models import Q
from .models import BlogPost
from .forms import BlogPostForm, BlogCommentForm


def blog_list(request):
    posts = BlogPost.objects.filter(status='published')

    # Filters
    tag = request.GET.get('tag')
    search = request.GET.get('search')

    if tag:
        posts = posts.filter(tags__icontains=tag)

    if search:
        posts = posts.filter(
            Q(title__icontains=search) |
            Q(content__icontains=search) |
            Q(excerpt__icontains=search)
        )

    context = {
        'posts': posts,
        'search': search or '',
        'selected_tag': tag or '',
    }
    return render(request, 'blog/blog_list.html', context)


def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, status='published')

    comments = post.comments.filter(is_approved=True)

    if request.method == 'POST':
        comment_form = BlogCommentForm(request.POST)

        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.save()

            return redirect('blog:detail', slug=slug)

    else:
        comment_form = BlogCommentForm()

    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    }

    return render(request, 'blog/blog_detail.html', context)


def create_post(request):
    if request.method == 'POST':
        form = BlogPostForm(request.POST, request.FILES)

        if form.is_valid():
            post = form.save(commit=False)

            if post.status == 'published':
                post.published_at = timezone.now()

            post.author = request.user
            post.save()

            return redirect('blog_detail', slug=post.slug)

    else:
        form = BlogPostForm()

    return render(request, 'blog/create_post.html', {'form': form})