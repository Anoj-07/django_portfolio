from django.db import models


class RequestCount(models.Model):
    """How often one visitor did something in a time window. See limits.py."""
    scope = models.CharField(max_length=30)
    visitor = models.CharField(max_length=64)  # one-way hash of the IP address
    window = models.DateTimeField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['scope', 'visitor', 'window'], name='one_count_per_visitor_and_window'),
        ]

    def __str__(self):
        return f'{self.scope} {self.window}: {self.count}'
