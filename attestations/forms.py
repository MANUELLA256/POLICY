from django import forms
from .models import Attestation, StaffMember
from policies.models import Policy
from datetime import date, timedelta


class AttestationForm(forms.ModelForm):
    """Form for creating/editing attestations"""
    
    class Meta:
        model = Attestation
        fields = ['policy', 'staff_member', 'assigned_date', 'due_date']
        widgets = {
            'policy': forms.Select(attrs={'class': 'form-select'}),
            'staff_member': forms.Select(attrs={'class': 'form-select'}),
            'assigned_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'policy': 'Policy',
            'staff_member': 'Staff Member',
            'assigned_date': 'Assigned Date',
            'due_date': 'Due Date',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show active policies
        self.fields['policy'].queryset = Policy.objects.filter(status='active')
        
        # Set default dates if creating new
        if not self.instance.pk:
            self.fields['assigned_date'].initial = date.today()
            self.fields['due_date'].initial = date.today() + timedelta(days=30)
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        # Set status to pending if creating new
        if not instance.pk:
            instance.status = 'pending'
        if commit:
            instance.save()
        return instance


class BulkAttestationForm(forms.Form):
    """Form for assigning a policy to multiple staff members"""
    
    policy = forms.ModelChoiceField(
        queryset=Policy.objects.filter(status='active'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Policy'
    )
    
    staff_members = forms.ModelMultipleChoiceField(
        queryset=StaffMember.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label='Select Staff Members'
    )
    
    assigned_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        initial=date.today,
        label='Assigned Date'
    )
    
    due_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        initial=lambda: date.today() + timedelta(days=30),
        label='Due Date'
    )
    
    department_filter = forms.ChoiceField(
        choices=[('', 'All Departments')] + StaffMember.DEPARTMENT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Filter by Department'
    )


class StaffMemberForm(forms.ModelForm):
    """Form for creating/editing staff members"""
    
    class Meta:
        model = StaffMember
        fields = ['name', 'email', 'department', 'role']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'role': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job Title'}),
        }
        labels = {
            'name': 'Full Name',
            'email': 'Email Address',
            'department': 'Department',
            'role': 'Role/Position',
        }


class AttestationCompletionForm(forms.Form):
    """Form for staff to complete an attestation"""
    
    confirmation = forms.BooleanField(
        required=True,
        label='I have read and understood this policy',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    comments = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Optional comments or questions...'
        }),
        label='Comments (Optional)'
    )
