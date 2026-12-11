
from django.core.mail import get_connection, EmailMultiAlternatives
from django.conf import settings
from django.utils.html import escape

from listings.models import PG


def send_digest(recipients):

    pgs = PG.objects.order_by('-id')[:3]

    html_content = "<h2>Latest PG Listings</h2><ul>"

    for pg in pgs:
        html_content += (
            f"<li><b>{escape(pg.name)}</b> - "
            f"Rent: Rs. {pg.monthly_rent} - "
            f"Beds: {pg.available_beds}</li>"
        )

    html_content += "</ul>"

    text_content = "Latest PG Listings"

    connection = get_connection()
    connection.open()

    try:
        for recipient in recipients:

            email = EmailMultiAlternatives(
                subject="StayFinder - Latest PG Listings",
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[recipient],
                connection=connection
            )

            email.attach_alternative(html_content, "text/html")
            email.send()

    finally:
        connection.close()
