from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse


class Entry(models.Model):
    """What a job and a course have in common."""
    location = models.CharField(max_length=120, blank=True)
    start_date = models.DateField(help_text='Only the month and year are shown.')
    end_date = models.DateField(blank=True, null=True, help_text='Leave empty if this is ongoing.')
    description = models.TextField(blank=True, max_length=2000, help_text='Each line becomes a bullet point.')
    is_published = models.BooleanField('show on website', default=True)

    class Meta:
        abstract = True
        # Ongoing entries first, then the most recent.
        ordering = [models.F('end_date').desc(nulls_first=True), '-start_date']

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': 'The end date must be after the start date.'})

    @property
    def points(self):
        return [line.strip(' \t•-') for line in self.description.splitlines() if line.strip(' \t•-')]

    def get_absolute_url(self):
        return f"{reverse('experience')}#{self._meta.model_name}"


class Experience(Entry):
    EMPLOYMENT_TYPES = [
        ('full_time', 'Full-time'),
        ('part_time', 'Part-time'),
        ('freelance', 'Freelance'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
    ]

    role = models.CharField('job title', max_length=150)
    company = models.CharField(max_length=150)
    company_url = models.URLField('company website', blank=True)
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPES, default='full_time')

    class Meta(Entry.Meta):
        verbose_name_plural = 'experience'

    def __str__(self):
        return f'{self.role} at {self.company}'

    @property
    def heading(self):
        return self.role

    @property
    def place(self):
        return self.company

    @property
    def link(self):
        return self.company_url

    @property
    def detail(self):
        return self.get_employment_type_display()


class Education(Entry):
    degree = models.CharField('degree or course', max_length=150)
    institution = models.CharField('school or university', max_length=150)
    institution_url = models.URLField('school website', blank=True)
    grade = models.CharField(max_length=50, blank=True, help_text='For example: GPA 3.6 or First division.')

    class Meta(Entry.Meta):
        verbose_name_plural = 'education'

    def __str__(self):
        return f'{self.degree}, {self.institution}'

    @property
    def heading(self):
        return self.degree

    @property
    def place(self):
        return self.institution

    @property
    def link(self):
        return self.institution_url

    @property
    def detail(self):
        return self.grade
