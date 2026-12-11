
import os
from twilio.rest import Client


def send_sms(to_number, text):

    account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
    auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
    from_number = os.environ.get('TWILIO_FROM')

    if account_sid and auth_token and from_number:

        client = Client(account_sid, auth_token)

        client.messages.create(
            to=to_number,
            from_=from_number,
            body=text
        )

    else:
        print("SMS to", to_number, ":", text)
