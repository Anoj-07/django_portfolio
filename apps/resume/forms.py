from django import forms

from .models import Education, Experience

SHARED_FIELDS = ['start_date', 'end_date', 'location', 'description', 'is_published']
WIDGETS = {
    # The ISO format is the only one a date input accepts.
    'start_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
    'end_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
    'description': forms.Textarea(attrs={'rows': 5}),
}


class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ['role', 'company', 'company_url', 'employment_type', *SHARED_FIELDS]
        widgets = WIDGETS


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ['degree', 'institution', 'institution_url', 'grade', *SHARED_FIELDS]
        widgets = WIDGETS
