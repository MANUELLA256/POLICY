from django import forms
from .models import Obligation
from policies.models import Policy
from datetime import date, timedelta


class ObligationForm(forms.ModelForm):
    """Form for creating/editing obligations"""
    
    assigned_to = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        help_text='Enter staff names separated by commas (e.g., John Doe, Jane Smith)',
        label='Assigned To'
    )
    
    evidence = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        help_text='Enter document names separated by commas',
        label='Evidence Documents'
    )
    
    class Meta:
        model = Obligation
        fields = [
            'title', 'description', 'category', 'priority', 'status',
            'owner', 'assigned_to', 'frequency', 'due_date',
            'completed_date', 'next_due_date', 'related_policies',
            'evidence', 'notes'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'owner': forms.TextInput(attrs={'class': 'form-control'}),
            'frequency': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'completed_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'next_due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'related_policies': forms.CheckboxSelectMultiple(),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'title': 'Obligation Title',
            'description': 'Description',
            'category': 'Category',
            'priority': 'Priority Level',
            'status': 'Status',
            'owner': 'Owner/Department',
            'assigned_to': 'Assigned To',
            'frequency': 'Frequency',
            'due_date': 'Due Date',
            'completed_date': 'Completed Date',
            'next_due_date': 'Next Due Date',
            'related_policies': 'Related Policies',
            'evidence': 'Evidence Documents',
            'notes': 'Additional Notes',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set default dates if creating new
        if not self.instance.pk:
            self.fields['due_date'].initial = date.today() + timedelta(days=30)
            self.fields['status'].initial = 'pending'
        
        # Make completed_date and next_due_date not required
        self.fields['completed_date'].required = False
        self.fields['next_due_date'].required = False
        
        # Only show active policies
        self.fields['related_policies'].queryset = Policy.objects.filter(status='active')
    
    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        completed_date = cleaned_data.get('completed_date')
        frequency = cleaned_data.get('frequency')
        next_due_date = cleaned_data.get('next_due_date')
        
        # If status is completed, require completed_date
        if status == 'completed' and not completed_date:
            self.add_error('completed_date', 'Completed date is required when status is "Completed"')
        
        # If frequency is recurring, suggest next_due_date
        if frequency != 'one-time' and status == 'completed' and not next_due_date:
            # Auto-calculate next due date based on frequency
            due_date = cleaned_data.get('due_date')
            if due_date:
                if frequency == 'monthly':
                    cleaned_data['next_due_date'] = due_date + timedelta(days=30)
                elif frequency == 'quarterly':
                    cleaned_data['next_due_date'] = due_date + timedelta(days=90)
                elif frequency == 'annually':
                    cleaned_data['next_due_date'] = due_date + timedelta(days=365)
        
        return cleaned_data


class ObligationCompletionForm(forms.Form):
    """Simple form for marking an obligation as completed"""
    
    completed_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        initial=date.today,
        label='Completion Date'
    )
    
    evidence = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter evidence documents (comma-separated)'}),
        label='Evidence Documents',
        help_text='Optional: List any evidence or supporting documents'
    )
    
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add any completion notes...'}),
        label='Completion Notes',
        help_text='Optional: Add any relevant notes about the completion'
    )
    
    confirmed = forms.BooleanField(
        required=True,
        label='I confirm that this obligation has been completed',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )


class ObligationFilterForm(forms.Form):
    """Form for filtering obligations"""
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by title or description...'
        })
    )
    
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'All Statuses')] + Obligation.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    category = forms.ChoiceField(
        required=False,
        choices=[('', 'All Categories')] + Obligation.CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    priority = forms.ChoiceField(
        required=False,
        choices=[('', 'All Priorities')] + Obligation.PRIORITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
