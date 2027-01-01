"""The experience page, and adding, editing and deleting entries on the website."""
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.http import Http404
from django.views.generic import CreateView, DeleteView, TemplateView, UpdateView

from .forms import EducationForm, ExperienceForm
from .models import Education, Experience

FORMS = {'experience': ExperienceForm, 'education': EducationForm}


def resume_context(user):
    """What the experience and education sections need, on any page."""
    can_edit = user.is_staff and user.has_perms(['resume.change_experience', 'resume.change_education'])
    # Staff also see hidden entries, marked as hidden, so they can edit them.
    visible = {} if can_edit else {'is_published': True}
    return {
        'experience': Experience.objects.filter(**visible),
        'education': Education.objects.filter(**visible),
        'can_edit_resume': can_edit,
    }


class ResumePageView(TemplateView):
    template_name = 'resume/page.html'

    def get_context_data(self, **kwargs):
        return super().get_context_data(**resume_context(self.request.user), **kwargs)


class EntryMixin(PermissionRequiredMixin):
    """Staff with permission only. `kind` in the address picks the model."""
    action = ''  # Django's permission name: add, change or delete
    done = ''

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        if kwargs['kind'] not in FORMS:
            raise Http404
        self.entry_form = FORMS[kwargs['kind']]
        self.model = self.entry_form._meta.model

    def has_permission(self):
        user = self.request.user
        return user.is_staff and user.has_perm(f'resume.{self.action}_{self.model._meta.model_name}')

    def handle_no_permission(self):
        # Redirecting to the login page would tell anyone the private ADMIN_URL.
        if not self.request.user.is_authenticated:
            raise Http404
        return super().handle_no_permission()

    def get_queryset(self):
        return self.model.objects.all()

    def get_success_url(self):
        messages.success(self.request, f"{self.kwargs['kind'].capitalize()} {self.done}.")
        return self.object.get_absolute_url()

    def get_context_data(self, **kwargs):
        return super().get_context_data(kind=self.kwargs['kind'], **kwargs)


class EntryCreateView(EntryMixin, CreateView):
    action, done = 'add', 'added'
    template_name = 'resume/form.html'

    def get_form_class(self):
        return self.entry_form


class EntryUpdateView(EntryMixin, UpdateView):
    action, done = 'change', 'saved'
    template_name = 'resume/form.html'

    def get_form_class(self):
        return self.entry_form


class EntryDeleteView(EntryMixin, DeleteView):
    action, done = 'delete', 'deleted'
    template_name = 'resume/confirm_delete.html'
