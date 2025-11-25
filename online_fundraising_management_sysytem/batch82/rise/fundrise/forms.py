from django import forms
from .models import *
import re
from decimal import Decimal

class SignUpForm(forms.ModelForm):
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['name', 'email', 'password']
        widgets = {
            'password': forms.PasswordInput(),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        # Allow only letters and spaces
        if not re.match(r'^[A-Za-z\s]+$', name):
            raise forms.ValidationError("Name should contain only letters and spaces.")
        return name

    def clean_password(self):
        password = self.cleaned_data.get('password')
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$'
        if not re.match(pattern, password):
            raise forms.ValidationError(
                "Password must be 8+ chars, include 1 uppercase, 1 lowercase, and 1 digit."
            )
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm = cleaned_data.get("confirm_password")
        if password and confirm and password != confirm:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data


class FundraiserSignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    
    class Meta:
        model = Fundraiser
        fields = ['group_name', 'contact_number', 'email', 'document']

    def clean_group_name(self):
        group_name = self.cleaned_data.get('group_name')
        if not re.match(r'^[A-Za-z\s]+$', group_name):
            raise forms.ValidationError("Group name should contain only letters and spaces.")
        return group_name

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data



class CampaignForm(forms.ModelForm):
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Apply the 'form-control' class to styling fields (Title, Description, Amount, Image)
        for field_name in ['title', 'description', 'target_amount', 'camp_image']:
            self.fields[field_name].widget.attrs.update({'class': 'form-control'})

        # Customize description widget for better size
        self.fields['description'].widget.attrs.update({'rows': 4})
        self.fields['target_amount'].widget.attrs.update({'min': '500'})

        # Ensure the target amount is treated as a number input and has a placeholder
        self.fields['target_amount'].widget.input_type = 'number'
        self.fields['target_amount'].widget.attrs.update({'step': '0.01', 'placeholder': 'e.g., 500.00'})


    class Meta:
        model = Campaign
        fields = ['title', 'description', 'camp_image', 'target_amount']

    # Your existing clean_title method
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if not re.match(r'^[A-Za-z\s]+$', title):
            raise forms.ValidationError("Title should contain only letters and spaces.")
        return title
    def clean_target_amount(self):
        from decimal import Decimal
        amount = self.cleaned_data.get('target_amount')
        if amount <Decimal('500'):
            raise forms.ValidationError("minimum target amount must be  ₹500.")
        return amount
    
    
class DonationForm(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ['amount']
        widgets = {
            'amount': forms.NumberInput(attrs={'min': '1', 'class': 'form-control'}),}

class CommentForm(forms.ModelForm):
    class Meta :
        model = Comment  
        fields = {
            'text': forms.Textarea(attrs = {'rows': 4 , 'placeholder': 'share your thoughts....', 'class': 'form-control'}),
        }
        labels = {
            'text': 'your comment',
        }
class ThoughtForm(forms.ModelForm):
    thought_content = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share your thoughts...', "maxlength": '500', }
        ), required=False , label=False
    )
    class Meta:
        model = User
        fields = ['thought_content']


class PaymentForm(forms.Form):
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('1'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter donation amount'
        })
    )
