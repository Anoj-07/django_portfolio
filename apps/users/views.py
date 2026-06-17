from django.shortcuts import render, redirect
from django.views.generic import DetailView, UpdateView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.urls import reverse_lazy
from .models import UserProfile
from .forms import UserForm, UserProfileForm


class HomePageView(TemplateView):
    template_name = 'users/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        about_user = User.objects.filter(username__iexact='anojrawal', is_active=True).first()
        if not about_user:
            about_user = User.objects.filter(is_active=True).first()

        profile = None
        project_count = 0
        blog_count = 0

        if about_user:
            profile = UserProfile.objects.get_or_create(user=about_user)[0]
            project_count = getattr(about_user, 'projects', []).count() if hasattr(about_user, 'projects') else 0
            blog_count = about_user.blog_posts.filter(status='published').count() if hasattr(about_user, 'blog_posts') else 0

        skills = profile.skill_list if profile and profile.skill_list else [
            'Django',
            'Django REST Framework',
            'Python',
            'REST APIs',
            'Web application architecture',
            'Database design',
        ]

        display_name = None
        if profile and profile.display_name:
            display_name = profile.display_name
        elif about_user and about_user.get_full_name():
            display_name = about_user.get_full_name()
        else:
            display_name = 'Anoj Rawal'

        context.update({
            'about_user': about_user,
            'profile': profile,
            'skills': skills,
            'display_name': display_name,
            'project_count': project_count,
            'blog_count': blog_count,
        })
        return context


class UserProfileDetailView(DetailView):
    model = User
    template_name = 'users/profile_detail.html'
    context_object_name = 'profile_user'
    slug_field = 'username'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        context['profile'] = UserProfile.objects.get_or_create(user=user)[0]
        context['blog_posts'] = user.blog_posts.filter(status='published').count()
        context['projects'] = user.projects.count()
        return context


class UserProfileUpdateView(LoginRequiredMixin, UpdateView):
    template_name = 'users/profile_edit.html'
    form_class = UserProfileForm
    
    def get_object(self):
        return UserProfile.objects.get_or_create(user=self.request.user)[0]
    
    def get_success_url(self):
        return reverse_lazy('users:detail', kwargs={'username': self.request.user.username})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['user_form'] = UserForm(self.request.POST, instance=self.request.user)
        else:
            context['user_form'] = UserForm(instance=self.request.user)
        return context
    
    def form_valid(self, form):
        context = self.get_context_data()
        user_form = context['user_form']
        if user_form.is_valid():
            user_form.save()
            self.object = form.save()
            return redirect(self.get_success_url())
        else:
            return self.render_to_response(context)


def user_list(request):
    users = User.objects.filter(is_active=True).prefetch_related('profile')
    return render(request, 'users/user_list.html', {'users': users})
