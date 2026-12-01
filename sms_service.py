import os
import requests


def send_sos_sms(phone, message):
    api_key = os.environ.get("FAST2SMS_API_KEY")

    if not api_key:
        return False, "Fast2SMS API key is not configured."

    url = "https://www.fast2sms.com/dev/bulkV2"

    headers = {
        "authorization": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    payload = {
        "route": "q",
        "message": message,
        "numbers": str(phone),
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=15,
        )

        try:
            result = response.json()
        except ValueError:
            result = {"message": response.text}

        if response.ok and result.get("return") is True:
            return True, result

        return False, result

    except requests.RequestException as error:
        return False, str(error)