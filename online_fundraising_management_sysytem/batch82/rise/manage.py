#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rise.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()


from fundrise.models import Fundraiser

for f in Fundraiser.objects.all():
    for field in ['bank_holder_name', 'bank_name', 'account_number', 'ifsc_code', 'branch_name', 'upi_id']:
        value = getattr(f, field)
        if value is not None and value.strip().lower() == "none":
            setattr(f, field, None)
    f.save()
