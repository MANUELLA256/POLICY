from django.db import models
from django.contrib.auth.models import User
from datetime import date
from dateutil.relativedelta import relativedelta


class Policy(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('review', 'Under Review'),
        ('archived', 'Archived'),
    ]

    DIVISION_CHOICES = [
        ('centralized_bank_office', 'Centralized Bank Office'),
        ('commercial_banking', 'Commercial Banking'),
        ('credit', 'Credit'),
        ('human_resource', 'Human Resource'),
        ('retail_microfinance', 'Retail & Microfinance'),
        ('business_technology', 'Business Technology'),
        ('security_investigation', 'Security & Investigation'),
        ('corporate_services', 'Corporate Services'),
        ('risk_management', 'Risk Management'),
        ('finance', 'Finance'),
        ('corporate_communication_marketing', 'Corporate Communication & Marketing'),
        ('strategy', 'Strategy'),
        ('compliance', 'Compliance'),
        ('legal', 'Legal'),
    ]
    
    # Predefined policy templates (number, name, division)
    POLICY_TEMPLATES = [
        # Centralized Bank Office
        ('1', 'Centralized Back Office Policy', 'centralized_bank_office'),
        ('2', 'Bankassurance Policy', 'centralized_bank_office'),
        
        # Credit
        ('3', 'Credit Policy', 'credit'),
        ('4', 'CRB policy', 'credit'),
        
        # Human Resource
        ('5', 'HR policy', 'human_resource'),
        ('6', 'Conflict of Interest Policy', 'human_resource'),
        
        # Retail & Microfinance
        ('7', 'E-banking Policy', 'retail_microfinance'),
        ('8', 'Agent Banking Policy', 'retail_microfinance'),
        
        # Business Technology
        ('9', 'Information Communication & Technology (ICT) Policy', 'business_technology'),
        ('10', 'Information Security Policy', 'business_technology'),
        
        # Security & Investigation
        ('11', 'Security and Investigations Policy', 'security_investigation'),
        ('12', 'Records Policy', 'security_investigation'),
        
        # Corporate Services
        ('13', 'Procurement and Disposal Policy', 'corporate_services'),
        ('14', 'Business Continuity Policy', 'corporate_services'),
        
        # Risk Management
        ('15', 'Anti-Fraud policy', 'risk_management'),
        ('16', 'Stress Testing Policy', 'risk_management'),
        ('17', 'Operational Risk Management Policy', 'risk_management'),
        ('18', 'Liquidity Policy', 'risk_management'),
        ('19', 'Risk Management Policy', 'risk_management'),
        ('20', 'Cyber Incident Management Policy', 'risk_management'),
        ('31', 'Strategic Risk Management Policy', 'risk_management'),
        ('43', 'Enterprise Risk Management Framework', 'risk_management'),
        
        # Finance
        ('21', 'Dividend policy', 'finance'),
        ('22', 'Finance Policy', 'finance'),
        ('23', 'Assets & Liabilities Management (ALM) Policy', 'finance'),
        
        # Corporate Communication & Marketing
        ('24', 'Branding Policy', 'corporate_communication_marketing'),
        ('25', 'Product Development and Research Policy', 'corporate_communication_marketing'),
        ('26', 'Marketing Policy', 'corporate_communication_marketing'),
        ('27', 'Communications and Social Media Policy', 'corporate_communication_marketing'),
        ('28', 'Customer Service Policy', 'corporate_communication_marketing'),
        
        # Strategy
        ('29', 'Merchant Acquiring Policy', 'strategy'),
        ('30', 'Project Management Policy', 'strategy'),
        ('32', 'Innovation Policy', 'strategy'),
        ('33', 'Data Quality & Information Management', 'strategy'),
        
        # Compliance
        ('34', 'Anti-Money Laundering and Know Your Customer', 'compliance'),
        ('35', 'Compliance Policy', 'compliance'),
        ('36', 'Data Protection & Privacy Policy', 'compliance'),
        ('39', 'Cybersecurity Framework', 'compliance'),
        
        # Legal
        ('37', 'Custodial Service Policy', 'legal'),
        ('38', 'Related Party Transactions Policy', 'legal'),
        ('40', 'Legal Services Policy', 'legal'),
        
        # Finance (Additional)
        ('41', 'Sustainability Policy', 'finance'),
        ('42', 'Operations Policy', 'finance'),
        
        # Corporate Services (Additional)
        ('44', 'Administration Policy', 'corporate_services'),
    ]

    # Core Policy Fields
    division = models.CharField(max_length=50, choices=DIVISION_CHOICES)
    policy_number = models.CharField(max_length=50, unique=True, help_text="Unique policy identifier (e.g., POL-001)")
    policy_name = models.CharField(max_length=255)
    date_of_creation = models.DateField()
    date_of_approval = models.DateField(null=True, blank=True)
    expiry_date = models.DateField()
    
    # Status and Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField(blank=True)
    owner = models.CharField(max_length=100)
    
    # Document Upload
    document = models.FileField(upload_to='policies/documents/', null=True, blank=True, help_text="Upload policy document (PDF, DOCX, etc.)")
    
    # Tracking
    total_employees = models.IntegerField(default=0)
    acknowledged_by = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Policies"
        ordering = ['-date_of_creation']

    def __str__(self):
        return f"{self.policy_number} - {self.policy_name}"

    @property
    def acknowledgment_rate(self):
        if self.total_employees == 0:
            return 0
        return round((self.acknowledged_by / self.total_employees) * 100)
    
    def get_recent_acknowledgments(self, limit=5):
        """Get recent acknowledgments for this policy"""
        return self.acknowledgments.select_related('user').order_by('-acknowledged_at')[:limit]
    
    def is_acknowledged_by(self, user):
        """Check if a specific user has acknowledged this policy"""
        return self.acknowledgments.filter(user=user).exists()
    
    @property
    def current_date(self):
        """Returns today's date"""
        return date.today()
    
    @property
    def time_to_expiry_months(self):
        """Calculate time to expiry in months"""
        today = date.today()
        if self.expiry_date <= today:
            return 0
        
        delta = relativedelta(self.expiry_date, today)
        total_months = delta.years * 12 + delta.months
        return total_months
    
    @property
    def time_to_expiry_days(self):
        """Calculate time to expiry in days"""
        today = date.today()
        delta = (self.expiry_date - today).days
        return delta if delta > 0 else 0
    
    @property
    def current_status_to_expiry(self):
        """Determine the current status based on time to expiry"""
        days = self.time_to_expiry_days
        
        if days <= 0:
            return 'expired'
        elif days <= 30:
            return 'critical'  # Less than 1 month
        elif days <= 90:
            return 'warning'   # Less than 3 months
        else:
            return 'normal'
    
    @property
    def category_for_time_to_expire(self):
        """Categorize based on time to expiry"""
        status = self.current_status_to_expiry
        
        status_map = {
            'expired': 'Expired - Immediate Action Required',
            'critical': 'Critical - Expires within 30 days',
            'warning': 'Warning - Expires within 90 days',
            'normal': 'Normal - More than 90 days'
        }
        
        return status_map.get(status, 'Unknown')


class PolicyAcknowledgment(models.Model):
    """Track individual employee acknowledgments of policies"""
    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='acknowledgments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    acknowledged_at = models.DateTimeField(auto_now_add=True)
    comments = models.TextField(blank=True, help_text="Optional comments from the employee")
    
    class Meta:
        unique_together = ['policy', 'user']
        ordering = ['-acknowledged_at']
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.policy.policy_name}"


class AuditLog(models.Model):
    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='audit_logs')
    action = models.CharField(max_length=100)
    user = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.TextField()

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.action} - {self.policy.policy_number} by {self.user}"
