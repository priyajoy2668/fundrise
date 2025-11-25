"""
URL configuration for rise project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from fundrise.views import *
from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('upload/', upload_image, name='upload_image'),
    path('admin_login_admin/', admin_page , name='admin_page'),

    path('signup/' , signup_view, name='signup'),
    path('login/', login_view, name='login'),
    path('profile/', profile_view , name='profile'),
    path('logout/', logout_view, name='logout'),


    # path('upload/', upload_image, name='upload_image'),
    path('upload/',upload_image, name='upload_image'),
    path('edit/<int:id>/',edit_image, name='edit_image'),
    path('delete/<int:id>/', delete_image, name='delete_image'),
    path('caroussal/',carousal_page , name = 'carousal_page'),

    path('admin_panel/', admin_dashboard, name='admin_dashboard'),
    path('userlist/', userlist , name= 'userlist'),
 
    path('edit_campaign/<int:id>/', edit_campaign, name='edit_campaign'),
    path('delete_campaign/<int:id>/', delete_campaign, name='delete_campaign'),
    
    path('approve_campaign/<int:id>/', approve_campaign, name='approve_campaign'),
    path('banner_image/', banner_image , name='banner_image'),

    path('admin_dashboard_campaign/', admin_dashboard_campaign, name='admin_dashboard_campaign'),
    path('edit_by_admin/<int:id>/', edit_campaign_by_admin, name='edit_by_admin'),
    path('delete_by_admin/<int:id>/', delete_campaign_by_admin, name='delete_by_admin'),
    

    path('campaign_details/<int:id>/', campaign_detail_view, name='campaign_details'),

    path('report_campaign/<int:id>/', report_campaign, name='report_campaign'),
    # In your app's urls.py, add this line:
    # In your app's urls.py
    path('admin_campaign_details_view/<int:campaign_id>/', admin_campaign_details_view, name='admin_campaign_details_view'),

    path('admin_reports_view' , admin_reports_view , name='admin_reports_view'),   
    # path('admin_review/', mark_report_reviewed, name='admin_review'),
    # path('admin_review/<int:id>/', mark_report_reviewed_and_act, name='admin_review_action'),
    # In urls.py
    path('save_user_thought/<int:pk>/', save_user_thought, name='save_user_thought'),
    path('update_user_profile/<int:id>/', update_user_profile, name='update_user_profile'),
    path('fundraiser/profile/', fundraiser_profile_view, name='fundraiser_profile'),
    path('fundraiser/profile/update/<int:fundraiser_id>/', update_fundraiser_profile, name='update_fundraiser_profile'),
    path("mark_report_review/<int:id>/", mark_report_reviewed_and_act, name="admin_review_action"),


    path('update_fundraiser_profile/<int:fundraiser_id>/', update_fundraiser_profile, name='update_fundraiser_profile'),
    path('admin_login_admin/',admin_view , name='admin_view'),
    path('admin_all_donations/', admin_all_donations, name='admin_all_donations'),

    path('fundraiser_signup/', fundraiser_signup, name='fundraiser_signup'),
    # path('fundraiser_login/', fundraiser_login, name='fundraiser_login'),
    path('fundraiser_dashboard/', fundraiser_dashboard, name='fundraiser_dashboard'),
    path('add_campaign/', add_campaign, name='add_campaign'),
    path('approve_fundraiser/<int:id>/', approve_fundraiser, name='approve_fundraiser'),
    path('reject_fundraiser/<int:id>/', reject_fundraiser, name='reject_fundraiser'),


    path("donate/<int:id>/", donate_view, name="donate"),
    path("my-donations/", my_donations, name="my_donations"),
    path("fundraiser-donations/", fundraiser_donations, name="fundraiser_donations"),

    path('campaign-comments/<int:id>/', campaign_comments_api, name='campaign_comments_api'),
    path('fundraiser-reports/' , fundraiser_reports , name='fundraiser_reports'),
    path('request_reapproval/' ,request_reapproval, name='request_reapproval' ),
    path('admin_reapproval_requests/', admin_reapproval_requests , name='admin_reapproval_requests'),

    path('admin/reapproval-requests/<int:id>/resolve/', resolve_reapproval_request, name='resolve_reapproval_request'),

    path('donate/<int:id>/', donate_view, name='donate'),
    path('payment/success/', payment_success, name='payment_success'),
    path('webhook/razorpay/', razorpay_webhook, name='razorpay_webhook'),
    path('remove-thought/<int:id>/', remove_user_thought, name='remove_thought'),

    path('forgot-password/', forgot_password, name='forgot_password'),
    path('verify-otp/', verify_otp, name='verify_otp'),
    path('reset-password/', reset_password, name='reset_password'),

    path('delete-comment/<int:comment_id>/', delete_comment_by_fundraiser, name='delete_comment_by_fundraiser'),


] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
