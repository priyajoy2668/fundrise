from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from email.mime.image import MIMEImage
from django.conf import settings

def send_html_email_with_logo(to_email, subject, message, logo_path):
    # Load template
    html_content = render_to_string('email/email.html', {'message': message})
    text_content = strip_tags(html_content)

    email = EmailMultiAlternatives(
        subject,
        text_content,
        settings.DEFAULT_FROM_EMAIL,
        [to_email],
    )

    email.attach_alternative(html_content, "text/html")

    # Attach inline image
    with open(logo_path, 'rb') as f:
        img = MIMEImage(f.read())
        img.add_header('Content-ID', '<logo_image>')
        img.add_header('Content-Disposition', 'inline', filename='email_logo.png')
        email.attach(img)

    email.send()
