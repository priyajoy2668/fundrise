from django.shortcuts import render , redirect , get_object_or_404
from .models import *
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required
from .forms import *
from django.contrib.auth import authenticate , login , logout
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.hashers import check_password 
from django.conf import settings
from django.db.models.functions import TruncMonth
from django.db.models import Count
import json
from decimal import Decimal
from django.urls import reverse
from django.http import JsonResponse, HttpResponse , HttpResponseForbidden
import razorpay
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from random import randint
from email.mime.image import MIMEImage
from django.utils.html import strip_tags
from .email_utils import send_html_email_with_logo
# Create your views here.

razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def home(request):
    images = campaignImage.objects.all().order_by('-uploaded_at')
    campaigns = Campaign.objects.filter(is_approved=True, fundraiser__status = 'Approved').order_by('-created_at')
    thoughts = User.objects.exclude(thought_content__isnull=True).exclude(thought_content__exact='').order_by('-id')
    return render(request, 'index.html', {
        'images':images, 
        'campaigns': campaigns, 
        'thoughts': thoughts})

def banner_image(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        image = request.FILES.get('image')
        if image:
            campaignImage.objects.create(title=title, image=image)
            print('image uploaded succesfully')
        else:
            print("no image found in form")
        return redirect('admin_page')
    users = User.objects.all()
    images = campaignImage.objects.all().order_by('-uploaded_at')
    campaigns = Campaign.objects.all()
    return render(request, 'banner_image.html', {'users':users, 'images':images, 'campaigns':campaigns})

def upload_image(request):
    if request.method == 'POST':
        image = request.FILES.get('image')
        title = request.POST.get('title')
        if image:
            campaignImage.objects.create(title=title, image=image)
        return redirect('carousal_page')
    images = campaignImage.objects.all()
    return render(request, 'admin.html',{'images': images})


def edit_image(request, id):
    image_obj = get_object_or_404(campaignImage, id=id)

    if request.method == 'POST':
        image_obj.title = request.POST.get('title', image_obj.title)

        # fix: force Django to replace image even if filename is same
        if 'image' in request.FILES:
            new_image = request.FILES['image']
            image_obj.image.delete(save=False)   # delete old file from folder
            image_obj.image = new_image          # assign new file

        image_obj.save()
        return redirect('banner_image')

    return render(request, 'edit_image.html', {'image': image_obj})


def delete_image(request,id):
    image_obj = get_object_or_404(campaignImage, id=id)
    image_obj.delete()
    return redirect('admin_page')

def carousal_page(request):
    images = campaignImage.objects.all().order_by('-uploaded_at')
    return render(request, 'index.html', {'images':images})

def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # send_mail(
            #     'Welcome to Our Platform',
            #     f'Hello {user.name}, your account has been created successfully!',
            #     'fundrise.donation.management1@gmail.com',  
            #     [user.email],
            #     fail_silently=False
            # )
            send_html_email_with_logo(
            to_email=user.email,
            subject='Welcome to Our Platform',
            logo_path='static/img/email_logo.png',
            message=f"Hello {user.name}, Your account hase been created successfully!!!",
        )
            messages.success(request, 'Account created successfully. Please login.')
            return redirect('login')
        else:

            return render(request, 'signup.html', {'form': form})
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})

def profile_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    user = User.objects.get(id=user_id)
    return render(request, 'profile.html', {'user': user})

def admin_view(request):
    users = User.objects.all()
    return render(request, 'admin.html', {'users':users})

def userlist(request):
    users = User.objects.all().order_by('-id')
    return render(request,'userlist.html',{'users':users})

def remove_user_thought(request, id):
    user = get_object_or_404(User, id=id)
    user.thought_content=''
    user.save()

    messages.success(request, f"removed the thought of {user.name}")
    return redirect('userlist')


def logout_view(request):
    request.session.flush()
    messages.success(request, "YOU HAVE BEEN LOGGED OUT SUCCESFULLY.")
    return redirect('home')

def fundraiser_signup(request):
    if request.method == 'POST':
        form = FundraiserSignupForm(request.POST, request.FILES)
        if form.is_valid():
            group_name = form.cleaned_data['group_name']
            password = form.cleaned_data['password']
            email = form.cleaned_data['email']

            user = User.objects.create(
                name=group_name,  
                email=email,
                password=(password),
            )

            fundraiser = form.save(commit=False)
            fundraiser.user = user
            fundraiser.save()

            messages.success(request, "Fundraiser account created. Awaiting approval.")

            # send_mail(
            #     subject='Fundraiser Registration Received',
            #     message=f'Thank you {fundraiser.group_name} for registering as a fundraiser. Your application is under review.',
            #     from_email=settings.DEFAULT_FROM_EMAIL,
            #     recipient_list=[fundraiser.email],
            #     fail_silently=True,
            # )
            send_html_email_with_logo(
                to_email=user.email,
                subject='FUNDRAISER REGISTRATION RECEIVED',
                logo_path='static/img/email_logo.png',
                message=f"Thank you {fundraiser.group_name} for registering as a fundraiser. Your application is under review.",
            )

            return redirect('login')
    else:
        form = FundraiserSignupForm()
    return render(request, 'fundraiser_signup.html', {'form': form})



def admin_dashboard(request):
    fundraisers = Fundraiser.objects.all()
    return render(request, 'admin_dashboard.html', {'fundraisers': fundraisers})

def approve_fundraiser(request, id):
    fundraiser = get_object_or_404(Fundraiser, id=id)
    fundraiser.status = 'Approved'
    fundraiser.save()
    # send_mail(
    #     subject='Fundraiser Approved!',
    #     message=f'Congratulations {fundraiser.group_name}, your fundraiser account has been approved! you can now create campaigns and start raising funds.',
    #     from_email=settings.DEFAULT_FROM_EMAIL,
    #     recipient_list=[fundraiser.email],
    #     fail_silently=True,
    # )
    send_html_email_with_logo(
        to_email=fundraiser.email,
        subject='Fundraiser Approved',
        logo_path='static/img/email_logo.png',
        message=f"Congratulations {fundraiser.group_name}, Your fundraiser account has been approved!! you can create campaigns and start raising funds.",
    )
    messages.success(request, 'fundraiser approved and mail sent.')
    return redirect('admin_dashboard')

def reject_fundraiser(request, id):
    fundraiser = get_object_or_404(Fundraiser, id=id)
    fundraiser.status = 'Rejected'
    fundraiser.save()
    # send_mail(
    #     subject='Fundraiser Application Rejected',
    #     message=f'Dear {fundraiser.group_name}, we regret to inform you that your fundraiser application has been rejected. For more information, please contact support.',
    #     from_email=settings.DEFAULT_FROM_EMAIL,
    #     recipient_list=[fundraiser.email],
    #     fail_silently=True,
    # )
    send_html_email_with_logo(
        to_email=fundraiser.email,
        subject='Fundraiser Application Rejected',
        logo_path='static/img/email_logo.png',
        message=f"Dear {fundraiser.group_name}, we regret to inform you that your fundraiser application has been rejected. for more information, please contact support.",
    )
    messages.success(request, 'fundraiser rejected and mail sent.')
    return redirect('admin_dashboard')

def edit_campaign(request, id):
    fid = request.session.get('fundraiser_id')
    campaign = get_object_or_404(Campaign, id=id, fundraiser_id=fid)

    if request.method == 'POST':
        form = CampaignForm(request.POST, request.FILES, instance=campaign)
        if form.is_valid():
            form.save()
            messages.success(request, f"Campaign '{campaign.title}' updated successfully.")
            return redirect('fundraiser_dashboard')
    else:
        form = CampaignForm(instance=campaign)

    return render(request, 'edit_campaign.html', {'form': form, 'campaign': campaign})


def delete_campaign(request, id):
    """Allow a logged-in fundraiser to delete their campaign."""
    fid = request.session.get('fundraiser_id')
    campaign = get_object_or_404(Campaign, id=id, fundraiser_id=fid)

    if request.method == 'POST':
        campaign.delete()
        messages.success(request, f"Campaign '{campaign.title}' deleted successfully.")
        return redirect('fundraiser_dashboard')

    return render(request, 'delete_campaign.html', {'campaign': campaign})

def fundraiser_dashboard(request):
    fid = request.session.get('fundraiser_id')
    if not fid:
        messages.error(request, "Please login as a fundraiser.")
        return redirect('login')
    fundraiser = get_object_or_404(Fundraiser, id=fid)
    is_disabled = fundraiser.status !='Approved'
    pending_campaigns = Campaign.objects.filter(fundraiser_id=fid, is_approved=False)
    approved_campaigns = Campaign.objects.filter(fundraiser_id=fid, is_approved=True)

    return render(request, 'fundraiser_dashboard.html', {
        'pending_campaigns': pending_campaigns,
        'approved_campaigns': approved_campaigns,
        'fundraiser':fundraiser,
        'is_disabled':is_disabled,
    })

# views.py (Full login_view function)

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email').strip()
        password = request.POST.get('password').strip()

        # ---- ADMIN LOGIN ----
        if email == 'fundrise.donation.management1@gmail.com' and password == 'admin123':
            request.session['admin'] = True
            messages.success(request, "Welcome Admin!")
            return redirect('admin_page')

        # ---- NORMAL USER / FUNDRAISER LOGIN ----
        try:
            user = User.objects.get(email=email)

            # Check password
            if check_password(password, user.password):

                # ---- TRY LOGIN AS FUNDRAISER ----
                try:
                    fundraiser = Fundraiser.objects.get(user=user)

                    # Check fundraiser status
                    if fundraiser.status == 'Approved':
                        request.session['fundraiser_id'] = fundraiser.id
                        messages.success(request, f"Welcome, {fundraiser.group_name}!")
                        return redirect('home')

                    elif fundraiser.status == 'Pending':
                        messages.warning(
                            request,
                            "Your fundraiser account is currently under review by the admin."
                        )
                        return redirect('login')
                    
                    # NOTE: We keep 'Rejected' separate for initial application rejection.
                    elif fundraiser.status == 'Rejected':
                        messages.error(
                            request,
                            "Your fundraiser application was rejected. Please contact support." 
                        )
                        return redirect('login')

                    # ---- FUNDRAISER DISABLED (REPORTED/BLOCKED) ----
                    elif fundraiser.status == 'Disabled': # <-- New Status Check
                        # Log them in (set session) but show error and redirect to their dashboard/home
                        request.session['fundraiser_id'] = fundraiser.id
                        messages.error(
                            request,
                            "Your account has been **DISABLED** by the admin following a review. You can log in but cannot create new campaigns. Please contact support."
                        )
                        return redirect('fundraiser_dashboard') # Send them to the dashboard where they will see the status

                except Fundraiser.DoesNotExist:
                    # ---- LOGIN AS NORMAL USER ----
                    request.session['user_id'] = user.id
                    user.last_login = timezone.now()
                    user.save()
                    messages.success(request, f"Welcome, {user.name}!")
                    return redirect('home')

            else:
                messages.error(request, "Invalid email or password.")

        except User.DoesNotExist:
            messages.error(request, "User does not exist.")

    return render(request, 'login.html')


def admin_dashboard_campaign(request):
    if not request.session.get('admin'):
        messages.error(request, 'acces denied')
        return redirect('login')
    pending_campaigns = Campaign.objects.filter(is_approved=False)
    approved_campaigns = Campaign.objects.filter(is_approved = True) 
    return render(request , 'admin_campaign.html',{
        'pending_campaigns' : pending_campaigns,
        'approved_campaigns' : approved_campaigns ,
    } )

def approve_campaign(request, id):
    campaign = get_object_or_404(Campaign, id=id)
    if request.method == 'POST':
        
        campaign.is_approved = True
        campaign.save()

        # send_mail(
        #     subject='Campaign Approved!',
        #     message=f'Your campaign "{campaign.title}" has been approved and is now live on the platform.',
        #     from_email=settings.DEFAULT_FROM_EMAIL,
        #     recipient_list=[campaign.fundraiser.email],
        #     fail_silently=True,
        # )
        send_html_email_with_logo(
            to_email=campaign.fundraiser.email,
            subject='Campaign Approved!',
            logo_path='static/img/email_logo.png',
            message=f'Your campaign "{campaign.title}" has been approved and is now live on the platform.',
        )
        messages.success(request, f"Campaign '{campaign.title}' approved successfully.")
        return redirect('admin_dashboard_campaign')
    return render(request, 'approve_campaign.html', {'campaign': campaign})

def fundraiser_dashboard(request):
    fid = request.session.get('fundraiser_id')
    if not fid:
        messages.error(request, "Please login as a fundraiser to access the dashboard.")
        return redirect('login')
    pending_campaigns = Campaign.objects.filter(fundraiser__id=fid, is_approved=False)
    approved_campaigns = Campaign.objects.filter(fundraiser__id=fid, is_approved=True)
    return render(request, 'fundraiser_dashboard.html', {
        'pending_campaigns': pending_campaigns,
        'approved_campaigns': approved_campaigns,
    })

def edit_campaign_by_admin(request, id):
    """Admin can edit any fundraiser's campaign."""
    campaign = get_object_or_404(Campaign, id=id)

    if request.method == 'POST':
        form = CampaignForm(request.POST, request.FILES, instance=campaign)
        if form.is_valid():
            form.save()
            messages.success(request, f"Admin updated campaign '{campaign.title}' successfully.")
            return redirect('admin_dashboard_campaign')
    else:
        form = CampaignForm(instance=campaign)

    return render(request, 'edit_by_admin.html', {'form': form, 'campaign': campaign})


def delete_campaign_by_admin(request, id):
    """Admin can delete any fundraiser's campaign."""
    campaign = get_object_or_404(Campaign, id=id)

    if request.method == 'POST':
        campaign.delete()
        messages.success(request, f"Campaign '{campaign.title}' deleted by admin.")
        return redirect('admin_dashboard_campaign')

    return render(request, 'delete_by_admin.html', {'campaign': campaign})


def admin_page(request):
    if not request.session.get('admin'):
        messages.error(request, "ACCESS DENIED. ADMINS ONLY.")
        return redirect('login')


    ADMIN_EMAIL = 'fundrise.donation.management1@gmail.com'

    if request.method == 'POST':
        title = request.POST.get('title')
        image = request.FILES.get('image')
        if image:
            campaignImage.objects.create(title=title, image=image)
            messages.success(request, 'Image uploaded successfully!')
        else:
            messages.error(request, 'No image found in form.')
        return redirect('admin_page')
    users = User.objects.all() 
    images = campaignImage.objects.all().order_by('-uploaded_at')
    campaigns_list = Campaign.objects.all()


    fundraiser_user_ids = Fundraiser.objects.all().values_list('user_id', flat=True)

    fundraiser_data = (
        Fundraiser.objects.annotate(month=TruncMonth('date_registered'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    
    user_data = (
        User.objects.exclude(email=ADMIN_EMAIL) 
        .exclude(id__in=fundraiser_user_ids)    
        .annotate(month=TruncMonth('last_login')) 
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    
  
    campaign_data = (
        Campaign.objects.filter(is_approved=True)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )


    fundraiser_months = [d['month'] for d in fundraiser_data if d['month'] is not None]
    user_months = [d['month'] for d in user_data if d['month'] is not None]
    campaign_months = [d['month'] for d in campaign_data if d['month'] is not None]

    all_months = sorted(set(
        fundraiser_months + user_months + campaign_months
    ))

    if not all_months:
        now = timezone.now()
        all_months = [now - timedelta(days=30*i) for i in reversed(range(6))]

    labels = [m.strftime("%b %Y") for m in all_months]

    def get_counts(data_dict):
        data_map = {d['month']: d['count'] for d in data_dict}
        return [data_map.get(month, 0) for month in all_months]

    fundraiser_counts = get_counts(fundraiser_data)
    user_counts = get_counts(user_data)
    campaign_counts = get_counts(campaign_data)
    
    # --- 5. Total Counts for Summary Cards ---
    fundraiser_total = Fundraiser.objects.count()
    
    # Corrected User Total (Standard Users ONLY, excluding admin)
    user_total = (
        User.objects
        .exclude(email=ADMIN_EMAIL)         
        .exclude(id__in=fundraiser_user_ids)
        .count()
    )
    
    campaign_total = Campaign.objects.count()

    # --- 6. Final Context ---
    context = {
        'labels': json.dumps(labels),
        'fundraiser_counts': json.dumps(fundraiser_counts),
        'user_counts': json.dumps(user_counts),
        'campaign_counts': json.dumps(campaign_counts),
        
        'fundraiser_total': fundraiser_total,
        'user_total': user_total, 
        'campaign_total': campaign_total,

        'users': users, 
        'images': images, 
        'campaigns': campaigns_list
    }
    
    return render(request, 'admin.html', context)


def campaign_detail_view(request, id):
    campaign = get_object_or_404(Campaign, id=id, is_approved=True, fundraiser__status='Approved')
    comments = Comment.objects.filter(campaign=campaign).order_by('-created_at')

    user_id = request.session.get('user_id')
    fundraiser_id = request.session.get('fundraiser_id')

    if request.method == 'POST':
        if not user_id and not fundraiser_id:
            messages.error(request, "Please login to comment.")
            return redirect('login')

        if user_id:
            current_user = get_object_or_404(User, id=user_id)
        elif fundraiser_id:
            fundraiser = get_object_or_404(Fundraiser, id=fundraiser_id)
            current_user = fundraiser.user
        else:
            messages.error(request, "authentication error. please log in again") 
            return redirect('login')
        
        form = CommentForm(request.POST)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.campaign = campaign 
            new_comment.user = current_user
            new_comment.save()
            messages.success(request, "Comment added successfully.")
            return redirect('campaign_details', id=campaign.id)
        else:
            messages.error(request, "There was an error with your comment.")
    else:
        form = CommentForm()
    
    context = {
        'campaign': campaign,
        'comments': comments,
        'form': form,
        'can_comment': bool(user_id or fundraiser_id),
    }
    return render(request, 'add_comment.html', context)




def report_campaign(request, id):
    campaign = get_object_or_404(Campaign, id=id)
    fundraiser = campaign.fundraiser  

    user_id = request.session.get('user_id')
    fundraiser_id = request.session.get('fundraiser_id')

    if not user_id and not fundraiser_id:
        messages.error(request, "Please log in to submit a report.")
        return redirect('login')

    try:
        if user_id:
            reporting_user = User.objects.get(id=user_id)
        else:
            reporting_user = Fundraiser.objects.get(id=fundraiser_id).user
    except:
        messages.error(request, "Authentication error.")
        return redirect('login')

    if reporting_user == fundraiser.user:
        messages.warning(request, "You cannot report your own campaign.")
        return redirect('campaign_details', id=id)

    if request.method == 'POST':
        reason = request.POST.get('reason')

        if not reason:
            messages.error(request, "Please provide a reason.")
            return render(request, 'report_campaign.html', {'campaign': campaign})

        # ✔ Save only the report
        Report.objects.create(
            user=reporting_user,
            fundraiser=fundraiser,
            campaign=campaign,
            reason=reason,
            is_reviewed=False
        )


        # send_mail(
        #     subject=f"Campaign Report Received: {campaign.title}",
        #     message=f"The campaign '{campaign.title}' by {fundraiser.group_name} has been reported.\nReason: {reason}\n\nPlease review in admin panel.",
        #     from_email=settings.DEFAULT_FROM_EMAIL,
        #     recipient_list=['fundrise.donation.management1@gmail.com'],
        #     fail_silently=True,
        # )
        send_html_email_with_logo(
            to_email=campaign.fundraiser.email,
            subject=f"Campaign Report Received: {campaign.title}",
            logo_path='static/img/email_logo.png',
            message=f'Your campaign "{campaign.title}" by {fundraiser.group_name} has been reported.\nReason: {reason}\n\nPlease review in admin panel.',
        )

        messages.success(request, "Report submitted successfully.")
        return redirect('campaign_details', id=id)

    return render(request, 'report_campaign.html', {'campaign': campaign})



def admin_reports_view(request):
    """
    Displays all pending and reviewed reports for admin review.
    """
    if not request.session.get('admin'):
        messages.error(request, "ACCESS DENIED. ADMINS ONLY.")
        return redirect('login')

    pending_reports = Report.objects.filter(is_reviewed=False).order_by('created_at')
    reviewed_reports = Report.objects.filter(is_reviewed=True).order_by('-created_at')
    
    context = {
        'pending_reports': pending_reports,
        'reviewed_reports': reviewed_reports,
    }
    return render(request, 'admin_reports.html', context)
    


def mark_report_reviewed(request, id):
    """
    Admin action to mark a report as reviewed.
    """
    if not request.session.get('admin'):
        return redirect('login')
        
    report = get_object_or_404(Report, id=id)

    if request.method == 'POST':


        report.is_reviewed = True
        report.save()
        messages.success(request, f"Report for {report.fundraiser.group_name} marked as reviewed.")
        return redirect('admin_reports')
    
    return render(request, 'mark_reviewed_confirm.html', {'report': report})

def mark_report_reviewed_and_act(request, id):
    if not request.session.get('admin'):
        messages.error(request, "ACCESS DENIED. ADMINS ONLY.")
        return redirect('login')

    report = get_object_or_404(Report, id=id)
    fundraiser = report.fundraiser

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'reject':  
            fundraiser.status = 'Disabled'
            fundraiser.save()
            messages.success(request, f"{fundraiser.group_name} has been disabled.")

        elif action == 'approve':  
            fundraiser.status = 'Approved'
            fundraiser.save()
            messages.success(request, f"{fundraiser.group_name} has been re-approved.")

        report.is_reviewed = True
        report.save()

        return redirect('admin_reports_view')  

    return render(request, 'admin_review.html', {
        'report': report,
        'fundraiser': fundraiser,
    })

def update_user_profile(request , id):
    user = get_object_or_404(User, pk=id)

    if request.method == 'POST':
        user.name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.contact_number = request.POST.get('contact_number')
        user.city = request.POST.get('city')
        user.address = request.POST.get('address')
        
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        new_password = request.POST.get('password')
        if new_password:
            user.password = make_password(new_password)
        user.save()
        return redirect('profile')
    return render(request, 'update_profile_user.html', {'user': user})



def save_user_thought(request, pk):
    record_to_edit = get_object_or_404(User , pk=pk)
    if record_to_edit.pk !=pk :
        return redirect('profile')
    if request.method == 'POST':
        form = ThoughtForm(request.POST, instance=record_to_edit)
        if form.is_valid():
            form.save()
            return redirect('profile')
        else:
            return redirect('profile')
    return redirect('profile')


def fundraiser_profile_view(request):
    fundraiser_id = request.session.get('fundraiser_id')

    if not fundraiser_id:
        messages.error(request, "Please login as a fundraiser.")
        return redirect('login')

    fundraiser = get_object_or_404(Fundraiser, id=fundraiser_id)
    return render(request, 'fundraiser_profile.html', {'fundraiser': fundraiser})



def update_fundraiser_profile(request, fundraiser_id):
    fundraiser = get_object_or_404(Fundraiser, id=fundraiser_id)

    if request.method == 'POST':
        fundraiser.group_name = request.POST.get('group_name')
        fundraiser.contact_number = request.POST.get('contact_number')
        fundraiser.email = request.POST.get('email')
        fundraiser.city = request.POST.get('city')
        fundraiser.address = request.POST.get('address')
        fundraiser.bank_holder_name = request.POST.get('bank_holder_name')
        fundraiser.bank_name = request.POST.get('bank_name')
        fundraiser.account_number = request.POST.get('account_number')
        fundraiser.ifsc_code = request.POST.get('ifsc_code')
        fundraiser.branch_name = request.POST.get('branch_name')
        fundraiser.upi_id = request.POST.get('upi_id')

        
        if 'profile_picture' in request.FILES:
            fundraiser.profile_picture = request.FILES['profile_picture']

        
        new_password = request.POST.get('password')
        if new_password:
            fundraiser.user.password = make_password(new_password)
            fundraiser.user.save()

        fundraiser.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('fundraiser_profile')

    return render(request, 'update_profile_fundraiser.html', {'fundraiser': fundraiser})

def donate_view(request, id):
    campaign = get_object_or_404(Campaign, id=id, is_approved=True, fundraiser__status='Approved')

    user_id = request.session.get("user_id")
    fundraiser_id = request.session.get("fundraiser_id")

    # USER LOGIN CHECK
    if not user_id and not fundraiser_id:
        messages.error(request, "Please login to donate.")
        return redirect("login")

    # Identify donor
    if user_id:
        donor = get_object_or_404(User, id=user_id)
        # Block self-donation
        if campaign.fundraiser.user.id == donor.id:
            messages.error(request, "You cannot donate to your own campaign.")
            return redirect("campaign_details", id=id)
    else:
        fundraiser = get_object_or_404(Fundraiser, id=fundraiser_id)
        if campaign.fundraiser.id == fundraiser.id:
            messages.error(request, "You cannot donate to your own campaign.")
            return redirect("campaign_details", id=id)
        donor = fundraiser.user

    remaining = campaign.target_amount - campaign.raised_amount
    if remaining <= 0:
        messages.info(request, "This campaign has already reached its target.")
        return redirect("campaign_details", id=id)

    if request.method == 'POST' and 'checkout' in request.POST:
        # User clicked Donate Now and submitted amount -> create Razorpay order
        form = PaymentForm(request.POST)
        if not form.is_valid():
            messages.error(request, "Please enter a valid amount.")
            return redirect('donate', id=id)

        amount_decimal = form.cleaned_data['amount']
        if amount_decimal <= 0:
            messages.error(request, "Enter an amount greater than 0.")
            return redirect('donate', id=id)

        # Block over-donation
        if campaign.raised_amount + amount_decimal > campaign.target_amount:
            messages.error(request, f"Donation exceeds the target! Maximum allowed: ₹{remaining}")
            return redirect('donate', id=id)

        # Razorpay expects amount in paise (integer)
        amount_paise = int(amount_decimal * Decimal(100))

        # Create an order in Razorpay
        DATA = {
            "amount": amount_paise,
            "currency": settings.RAZORPAY_CURRENCY if hasattr(settings, 'RAZORPAY_CURRENCY') else "INR",
            "receipt": f"receipt_campaign_{campaign.id}_{int(timezone.now().timestamp())}",
            "notes": {
                "campaign_id": str(campaign.id),
                "fundraiser_id": str(campaign.fundraiser.id),
                "donor_id": str(donor.id),
            }
        }
        try:
            razorpay_order = razorpay_client.order.create(data=DATA)
        except Exception as e:
            messages.error(request, f"Payment gateway error: {e}")
            return redirect('donate', id=id)

        # Save a pending donation entry (optional) so you have an internal record before verification
        donation = Donation.objects.create(
            user=donor,
            campaign=campaign,
            amount=amount_decimal,
            razorpay_order_id=razorpay_order.get('id'),
            payment_status='pending'
        )

        # Render checkout page
        context = {
            'campaign': campaign,
            'donor': donor,
            'amount': amount_decimal,
            'razorpay_order_id': razorpay_order.get('id'),
            'razorpay_key_id': settings.RAZORPAY_KEY_ID,
            'razorpay_amount_paise': amount_paise,
            'donation_id': donation.id,
        }
        return render(request, 'payment.html', context)

    # GET: show donation form (amount input)
    else:
        form = PaymentForm(initial={'amount': 100})
        return render(request, 'payment.html', {
            'campaign': campaign,
            'remaining': remaining,
            'form': form,
            'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        })
@csrf_exempt
def payment_success(request):
    # Allow GET to show success page
    if request.method != 'POST':
        return render(request, "payment_success.html")

    payload = request.POST
    payment_id = payload.get('razorpay_payment_id')
    order_id = payload.get('razorpay_order_id')
    signature = payload.get('razorpay_signature')
    donation_id = payload.get('donation_id')

    # Verify transaction
    try:
        razorpay_client.utility.verify_payment_signature({
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        })
    except:
        return redirect('home')

    donation = Donation.objects.get(id=donation_id)
    donation.razorpay_payment_id = payment_id
    donation.razorpay_signature = signature
    donation.payment_status = 'success'
    donation.save()

    campaign = donation.campaign
    campaign.raised_amount += donation.amount
    campaign.save()

    return render(request, 'payment_success.html', {
        'amount': donation.amount,
        'payment_id': payment_id,
        'campaign_id': campaign.id
    })

@csrf_exempt
def razorpay_webhook(request):

    if request.method != "POST":
        return HttpResponseForbidden("Invalid method")

    # If you set a webhook signing secret, verify header 'X-Razorpay-Signature' here.
    # For now, we will just parse the JSON and handle payment.captured events minimally.
    import json as _json
    try:
        payload = _json.loads(request.body)
    except Exception:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)

    event = payload.get('event')
    data = payload.get('payload', {})

    if event == 'payment.captured':
        payment_entity = data.get('payment', {}).get('entity', {})
        razorpay_payment_id = payment_entity.get('id')
        razorpay_order_id = payment_entity.get('order_id')
        amount = payment_entity.get('amount')  # paise
        notes = payment_entity.get('notes', {})

        # Try to find Donation by order id
        try:
            donation = Donation.objects.get(razorpay_order_id=razorpay_order_id)
            donation.razorpay_payment_id = razorpay_payment_id
            donation.payment_status = 'success'
            donation.save()
            # Update campaign if not already updated:
            if donation.campaign.raised_amount < donation.campaign.target_amount:
                donation.campaign.raised_amount += donation.amount
                donation.campaign.save()
        except Donation.DoesNotExist:
            # optionally create a donation record
            pass

    # Accept all webhooks for now
    return JsonResponse({'status': 'ok'})

def my_donations(request):
    user_id = request.session.get("user_id")
    fundraiser_id = request.session.get("fundraiser_id")

    if not user_id and not fundraiser_id:
        messages.error(request, "Please login to view your donations.")
        return redirect("login")

    if user_id:
        donor = get_object_or_404(User, id=user_id)
    else:
        donor = get_object_or_404(Fundraiser, id=fundraiser_id).user

    donations = Donation.objects.filter(user=donor).order_by('-donated_at')

    return render(request, 'my_donations.html', {'donations': donations})

def fundraiser_donations(request):
    fid = request.session.get('fundraiser_id')
    if not fid:
        messages.error(request, "Please login as fundraiser.")
        return redirect('login')

    fundraiser = get_object_or_404(Fundraiser, id=fid)
    campaigns = Campaign.objects.filter(fundraiser=fundraiser)

    donations = Donation.objects.filter(campaign__in=campaigns).order_by('-donated_at')

    return render(request, 'fundraiser_donation.html', {
        'donations': donations,
        'fundraiser': fundraiser
    })

def request_reapproval(request):
    fundraiser_id = request.session.get('fundraiser_id')
    if not fundraiser_id:
        messages.error(request, "please login as a fundrasier.")
        return redirect('login')

    fundraiser = get_object_or_404(Fundraiser, id=fundraiser_id)
    if fundraiser.status == 'Approved':
        messages.info(request, "your accont is already approved.")
        return redirect('fundraiser_dashboard')
    if request.method == 'POST':
        # send_mail(
        #     subject=f'RE-APPROVAL REQUEST: {fundraiser.group_name}',
        #         message=f"Fundraiser {fundraiser.group_name} (ID: {fundraiser.id}) is requesting re-approval after being set to 'Pending' status. Please review the reports/account status. Current status: {fundraiser.status}.",
        #         from_email=settings.DEFAULT_FROM_EMAIL,
        #         recipient_list=['fundrise.donation.management1@gmail.com'],  
        #         fail_silently=True,
        #     )
        send_html_email_with_logo(
            to_email=fundraiser.email,
            subject=f"Re-Approval Request: {fundraiser.group_name}",
            logo_path='static/img/email_logo.png',
            message=f'Fundraiser {fundraiser.group_name} (ID: {fundraiser.id}) is requesting re-approval after being set to "Pending" status. Please review the reports/account status. Current status: {fundraiser.status}.',
        )
        messages.success(request, 'Re-approval request sent to admin successfully.')
        return redirect('fundraiser_dashboard')


    return render(request, 'fundraiser_reapproval.html', {'fundraiser': fundraiser})


def add_campaign(request):
    fid = request.session.get('fundraiser_id')
    if not fid:
        messages.error(request, "Please login as a fundraiser to add campaign.")
        return redirect('login')

    fundraiser = get_object_or_404(Fundraiser, id=fid)

    # 🚫 BLOCK IF DISABLED
    if fundraiser.status == 'Disabled':
        messages.error(request, "Your account is disabled. You cannot create campaigns.")
        return redirect('fundraiser_dashboard')

    # 🚫 BLOCK IF NOT APPROVED
    if fundraiser.status != 'Approved':
        messages.warning(request, "You cannot create campaigns until the admin re-approves your account.")
        return redirect('fundraiser_dashboard')


    bank_valid = (
        fundraiser.bank_holder_name and fundraiser.bank_holder_name.strip() != "" and
        fundraiser.bank_name and fundraiser.bank_name.strip() != "" and
        fundraiser.account_number and fundraiser.account_number.strip() != "" and
        fundraiser.ifsc_code and fundraiser.ifsc_code.strip() != ""
    )

    upi_valid = fundraiser.upi_id and fundraiser.upi_id.strip() != ""


    if not bank_valid and not upi_valid:
        messages.error(request, "Please update your bank details or UPI ID before creating a campaign.")
        return redirect('update_fundraiser_profile', fundraiser_id=fundraiser.id)


    if request.method == 'POST':
        form = CampaignForm(request.POST, request.FILES)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.fundraiser = fundraiser
            campaign.is_approved = False
            campaign.save()

            # Email admin
            send_mail(
                subject='New Campaign Awaiting Approval',
                message=f"A new campaign '{campaign.title}' was submitted by {fundraiser.group_name}.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=['fundrise.donation.management1@gmail.com'],
                fail_silently=True,
            )

            messages.success(request, "Campaign submitted successfully.")
            return redirect('fundraiser_dashboard')
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        form = CampaignForm()

    return render(request, 'add_campaign.html', {'form': form})

def admin_all_donations(request):
    if not request.session.get('admin'):
        messages.error(request, "ACCESS DENIED. ADMINS ONLY.")
        return redirect('login')


    all_donations = Donation.objects.select_related(
        'user', 
        'campaign__fundraiser' 
    ).order_by('-donated_at')
    
    
    total_donated = all_donations.aggregate(total=models.Sum('amount'))['total'] or 0

    context = {
        'all_donations': all_donations,
        'total_donated': total_donated
    }
    return render(request, 'admin_all_donations.html', context)




def admin_campaign_details_view(request, campaign_id): 
    if not request.session.get('admin'):
        messages.error(request, "ACCESS DENIED. ADMINS ONLY.")
        return redirect('login')


    campaign = get_object_or_404(
        Campaign.objects.select_related('fundraiser'), 
        id=campaign_id
    )

    
    campaign_reports = Report.objects.filter(campaign=campaign).order_by('-created_at')
    
    
    campaign_comments = Comment.objects.filter(campaign=campaign).order_by('-created_at')

    context = {
        'campaign': campaign,
        'fundraiser': campaign.fundraiser,
        'comments': campaign_comments,
        'reports': campaign_reports,
        'delete_campaign_url': reverse('delete_by_admin', kwargs={'id': campaign.id}),
        'edit_campaign_url': reverse('edit_by_admin', kwargs={'id': campaign.id}),
    }
    return render(request, 'view_admin_campaign.html', context)


def campaign_comments_api(request, id):
    comments = Comment.objects.filter(campaign_id=id).select_related("user")
    data = {
        "comments": [
            {
                "id": c.id,
                "user": c.user.name,
                "text": c.text,
                "date": c.created_at.strftime("%d %b %Y")
            }
            for c in comments
        ]
    }
    return JsonResponse(data)


def fundraiser_reports(request):
    fid = request.session.get('fundraiser_id')
    if not fid:
        messages.error(request, "Please login as fundraiser.")
        return redirect('login')

    fundraiser = get_object_or_404(Fundraiser, id=fid)

    
    reports = Report.objects.filter(fundraiser=fundraiser).order_by('-created_at')

    return render(request, 'fundraiser_reports.html', {
        'reports': reports,
        'fundraiser': fundraiser
    })



def request_reapproval(request):
    fundraiser_id = request.session.get('fundraiser_id')
    if not fundraiser_id:
        messages.error(request, "Please login as a fundraiser.")
        return redirect('login')

    fundraiser = get_object_or_404(Fundraiser, id=fundraiser_id)

    if fundraiser.status == 'Approved':
        messages.info(request, "Your account is already approved.")
        return redirect('fundraiser_dashboard')

    
    if ReapprovalRequest.objects.filter(fundraiser=fundraiser, is_resolved=False).exists():
        messages.info(request, "A re-approval request has already been submitted and is awaiting admin review.")
        return redirect('fundraiser_dashboard')
        
    if request.method == 'POST':
        
        ReapprovalRequest.objects.create(fundraiser=fundraiser)
        
        
        send_mail(
            subject=f'RE-APPROVAL REQUEST: {fundraiser.group_name} (NEW MODEL ENTRY)',
            message=f"Fundraiser {fundraiser.group_name} is requesting re-approval. Current status: {fundraiser.status}. A model entry has been created in the database for tracking.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['fundrise.donation.management1@gmail.com'],
            fail_silently=True,
        )

        messages.success(request, 'Re-approval request sent to admin successfully and recorded.')
        return redirect('fundraiser_dashboard')

    
    return render(request, 'fundraiser_reapproval.html', {'fundraiser': fundraiser})

def admin_reapproval_requests(request):
    """
    Displays all UNRESOLVED re-approval requests for admin review.
    """
    if not request.session.get('admin'):
        messages.error(request, "ACCESS DENIED. ADMINS ONLY.")
        return redirect('login')

    
    pending_requests = (
        ReapprovalRequest.objects
        .filter(is_resolved=False)
        .select_related('fundraiser') 
        .order_by('requested_at')
    )

    context = {
        'pending_requests': pending_requests, 
    }
    return render(request, 'admin_requests.html', context)


def resolve_reapproval_request(request, id):
    if not request.session.get('admin'):
        messages.error(request, "ACCESS DENIED. ADMINS ONLY.")
        return redirect('login')

    request_obj = get_object_or_404(ReapprovalRequest, id=id)
    fundraiser = request_obj.fundraiser

    if request.method == 'POST':
        action = request.POST.get('action') 

        if action == 'approve_fundraiser':
            fundraiser.status = 'Approved'
            fundraiser.save()
            messages.success(request, f"Fundraiser '{fundraiser.group_name}' re-approved and request marked resolved.")
            
        elif action == 'disable_fundraiser':
            fundraiser.status = 'Disabled'
            fundraiser.save()
            messages.warning(request, f"Fundraiser '{fundraiser.group_name}' disabled and request marked resolved.")
            
        request_obj.is_resolved = True
        request_obj.save()
        
        
        return redirect('admin_reapproval_requests')

   
    context = {
        'request_obj': request_obj,
        'fundraiser': fundraiser
    }
    return render(request, 'admin_resolve_reapproval.html', context)


def forgot_password(request):
    if request.method=='POST':
        email = request.POST.get('email')
        try:
            user=User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request,"email not found.")
            return redirect('forgot_password')
        otp = randint(1000, 9999)

        request.session['reset_email']=email
        request.session['reset_otp'] = otp

        # send_mail(
        #     subject= "password reset OTP",
        #     message=f"your OTP for password reset is: {otp}",
        #     from_email=settings.DEFAULT_FROM_EMAIL,
        #     recipient_list=[email], 
        #     fail_silently=True,
        # )
        send_html_email_with_logo(
            to_email=user.email,
            subject='otp verification',
            logo_path='static/img/email_logo.png',
            message=f"Your OTP for password reset is:  {otp}",
        )
        messages.success(request, "otp sent to your email.")
        return redirect('verify_otp')
    return render(request, 'forgot_password.html')



def verify_otp(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        saved_otp = str(request.session.get('reset_otp'))

        if entered_otp == saved_otp:
            request.session['otp_verified'] = True
            messages.success(request, "OTP verified. Set your new password.")
            return redirect('reset_password')
        else:
            messages.error(request, "Invalid OTP.")
            return redirect('verify_otp')

    return render(request, 'verify_otp.html')


def reset_password(request):
    if not request.session.get('otp_verified'):
        return redirect('forgot_password')

    if request.method == 'POST':
        new_password = request.POST.get('password')
        email = request.session.get('reset_email')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('forgot_password')

        user.password = make_password(new_password)
        user.save()

        # Clear sessions
        request.session.pop('reset_email', None)
        request.session.pop('reset_otp', None)
        request.session.pop('otp_verified', None)

        messages.success(request, "Password reset successful. Please log in.")
        return redirect('login')

    return render(request, 'reset_password.html')


def delete_comment_by_fundraiser(request, comment_id):
    fid = request.session.get('fundraiser_id')
    if not fid:
        messages.error(request, "Please login as fundraiser.")
        return redirect('login')

    comment = get_object_or_404(Comment, id=comment_id)
    if comment.campaign.fundraiser.id != fid:
        return HttpResponseForbidden("You are not allowed to delete this comment.")

    comment.delete()
    messages.success(request, "Comment deleted successfully.")
    return redirect('fundraiser_dashboard')
