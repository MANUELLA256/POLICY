from django import forms
from .models import Policy


class PolicyForm(forms.ModelForm):
    # Add a custom field for policy template selection
    policy_template = forms.ChoiceField(
        required=False,
        label='Policy Template',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'policy-template-select'}),
        help_text='Select a predefined policy template or enter custom details below'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Build policy template choices
        template_choices = [('', '-- Select a policy template --')]
        
        # Group templates by division
        division_dict = dict(Policy.DIVISION_CHOICES)
        templates_by_division = {}
        
        for number, name, division in Policy.POLICY_TEMPLATES:
            if division not in templates_by_division:
                templates_by_division[division] = []
            templates_by_division[division].append((f"{number}|{name}|{division}", f"{number} - {name}"))
        
        # Create grouped choices
        for division_code, division_name in Policy.DIVISION_CHOICES:
            if division_code in templates_by_division:
                template_choices.append((division_name, templates_by_division[division_code]))
        
        self.fields['policy_template'].choices = template_choices
        
        # Make policy_number and policy_name read-only when editing
        if self.instance and self.instance.pk:
            self.fields['policy_number'].widget.attrs['readonly'] = True
    
    class Meta:
        model = Policy
        fields = [
            'division',
            'policy_number',
            'policy_name',
            'document',
            'date_of_creation',
            'date_of_approval',
            'expiry_date',
            'status',
            'description',
            'owner',
            'total_employees',
            'acknowledged_by',
        ]
        widgets = {
            'division': forms.Select(attrs={'class': 'form-select', 'id': 'id_division'}),
            'policy_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 1, 2, 3...', 'id': 'id_policy_number'}),
            'policy_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter policy name', 'id': 'id_policy_name'}),
            'document': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx'}),
            'date_of_creation': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_of_approval': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter policy description'}),
            'owner': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter policy owner'}),
            'total_employees': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'value': '0'}),
            'acknowledged_by': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'value': '0', 'readonly': 'readonly'}),
        }
        labels = {
            'division': 'Division',
            'policy_number': 'Policy Number',
            'policy_name': 'Policy Name',
            'document': 'Policy Document',
            'date_of_creation': 'Date of Creation',
            'date_of_approval': 'Date of Approval',
            'expiry_date': 'Expiry Date',
            'status': 'Status',
            'description': 'Description',
            'owner': 'Policy Owner',
            'total_employees': 'Total Employees',
            'acknowledged_by': 'Acknowledged By (Auto-calculated)',
        }
