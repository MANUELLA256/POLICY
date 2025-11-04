from django.db import models
from policies.models import Policy


class Obligation(models.Model):
    CATEGORY_CHOICES = [
        ('regulatory', 'Regulatory'),
        ('compliance', 'Compliance'),
        ('internal', 'Internal'),
        ('legal', 'Legal'),
    ]

    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in-progress', 'In Progress'),
        ('completed', 'Completed'),
        ('overdue', 'Overdue'),
    ]

    FREQUENCY_CHOICES = [
        ('one-time', 'One-time'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('annually', 'Annually'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    owner = models.CharField(max_length=100)
    assigned_to = models.TextField(help_text="Comma-separated list of assigned staff")
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    due_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    next_due_date = models.DateField(null=True, blank=True)
    related_policies = models.ManyToManyField(Policy, related_name='obligations', blank=True)
    evidence = models.TextField(blank=True, help_text="Comma-separated list of evidence documents")
    notes = models.TextField(blank=True)
    reminders_sent = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['due_date']

    def __str__(self):
        return self.title

    @property
    def assigned_to_list(self):
        return [name.strip() for name in self.assigned_to.split(',') if name.strip()]

    @property
    def evidence_list(self):
        return [doc.strip() for doc in self.evidence.split(',') if doc.strip()]
    
    @property
    def is_overdue(self):
        """Check if obligation is overdue"""
        from datetime import date
        if self.status == 'completed':
            return False
        return self.due_date < date.today()
    
    @property
    def days_until_due(self):
        """Calculate days until due date (negative if overdue)"""
        from datetime import date
        delta = self.due_date - date.today()
        return delta.days
    
    @property
    def completion_percentage(self):
        """Calculate completion percentage based on status"""
        status_percentages = {
            'pending': 0,
            'in-progress': 50,
            'completed': 100,
            'overdue': 0,
        }
        return status_percentages.get(self.status, 0)
    
    def update_status(self):
        """Auto-update status based on dates"""
        from datetime import date
        if self.status != 'completed':
            if self.due_date < date.today():
                self.status = 'overdue'
                self.save()
