from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
# Create your models here.


class User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)

    contact_number = models.CharField(max_length=15, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    thought_content = models.TextField(max_length=500 , blank=True , null=True)


    last_login = models.DateTimeField(null=True, blank=True)
    def save(self, *args , **kwargs):
        if not self.pk:
            self.password = make_password(self.password)
        super().save(*args, **kwargs)
    def __str__(self):
        return self.name 


class Fundraiser(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Disabled', 'Disabled'),
        ('Rejected','Rejected')

    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    group_name = models.CharField(max_length=200)
    contact_number = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    document = models.FileField(upload_to='fundraiser_documents/')
    profile_picture = models.ImageField(upload_to='fundraiser_profile_pictures/', blank=True, null=True)
    city = models.CharField(max_length=100)
    address = models.TextField()

    bank_holder_name = models.CharField(max_length=200, blank=True, null=True)
    bank_name = models.CharField(max_length=200, blank=True, null=True)
    account_number = models.CharField(max_length=50, blank=True, null=True)
    ifsc_code = models.CharField(max_length=20, blank=True, null=True)
    branch_name = models.CharField(max_length=200, blank=True, null=True)
    upi_id = models.CharField(max_length=200, blank=True, null=True)


    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending') 
    date_registered = models.DateTimeField(auto_now_add=True)  
     
    def __str__(self):
        return self.group_name
    
    def save(self, *args , **kwargs):
        new = not self.pk
        super().save(*args, **kwargs)

        if not new and self.status == 'Approved':
            send_mail(
                subject= 'fundraiser account approved',
                message= f'congratulation {self.group_name}, your fundraiser account has been succesfully approved!',
                from_email= settings.DEFAULT_FROM_EMAIL,
                recipient_list=[self.email],
                fail_silently=True,
            )
class FundraiserDocument(models.Model):
    fundraiser = models.ForeignKey(Fundraiser, on_delete=models.CASCADE , related_name='documents')
    document = models.FileField(upload_to='fundraiser_documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class campaignImage(models.Model):
    title = models.CharField(max_length=1000, blank=True)
    image = models.ImageField(upload_to='campaign_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title 
    
class Campaign(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    fundraiser = models.ForeignKey(Fundraiser, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    camp_image = models.ImageField(upload_to='campaign_posts/')
    target_amount = models.DecimalField(max_digits=10, decimal_places=2)
    raised_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def progress(self):
        if not self.target_amount or self.target_amount == 0:
            return 0
        
        if not self.raised_amount:
            return 0
        
        try:
            return (self.raised_amount / self.target_amount) * 100
        except:
            return 0

    def is_target_reched(self):
        return self.raised_amount >= self.target_amount

    def __str__(self):
        return self.title
    

class Donation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    donated_at = models.DateTimeField(auto_now_add=True)

    razorpay_order_id = models.CharField(max_length=255, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=255, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=255, blank=True, null=True)
    payment_status = models.CharField(max_length=20, default='pending')

class Report(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    fundraiser = models.ForeignKey(Fundraiser, on_delete=models.CASCADE)
    campaign = models.ForeignKey('Campaign', on_delete=models.CASCADE , null = True, blank= True)
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_reviewed = models.BooleanField(default=False)

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Comment by {self.user.name} on {self.campaign.title}'
    
class ReapprovalRequest(models.Model):
    fundraiser = models.OneToOneField(Fundraiser , on_delete=models.CASCADE)
    reason = models.TextField(blank=True, null=True, help_text="optional message from the fundraiser")
    requested_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"Re-approval request for {self.fundraiser.group_name}"

