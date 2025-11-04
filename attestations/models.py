from django.db import models
from policies.models import Policy


class StaffMember(models.Model):
    DEPARTMENT_CHOICES = [
        ('security', 'Security'),
        ('engineering', 'Engineering'),
        ('hr', 'Human Resources'),
        ('finance', 'Finance'),
        ('legal', 'Legal'),
        ('administration', 'Administration'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES)
    role = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Attestation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('overdue', 'Overdue'),
    ]

    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='attestations')
    staff_member = models.ForeignKey(StaffMember, on_delete=models.CASCADE, related_name='attestations')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_date = models.DateField()
    due_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    reminders_sent = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-assigned_date']

    def __str__(self):
        return f"{self.staff_member.name} - {self.policy.policy_name}"
    
    @property
    def is_overdue(self):
        """Check if attestation is overdue"""
        from datetime import date
        if self.status == 'completed':
            return False
        return date.today() > self.due_date
    
    @property
    def days_until_due(self):
        """Calculate days until due date"""
        from datetime import date
        delta = (self.due_date - date.today()).days
        return delta if delta > 0 else 0


class AttestationCertificate(models.Model):
    attestation = models.OneToOneField(Attestation, on_delete=models.CASCADE, related_name='certificate')
    policy_version = models.CharField(max_length=20)
    issued_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Certificate - {self.attestation.staff_member.name} - {self.attestation.policy.policy_name}"
