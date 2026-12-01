from sms_service import send_sos_sms

phone = input("Enter your own 10-digit mobile number: ").strip()

if not phone.isdigit() or len(phone) != 10:
    print("Enter a valid 10-digit mobile number.")
else:
    message = (
        "WomenGuard test message. "
        "This is an API test, not a real emergency."
    )

    success, result = send_sos_sms(phone, message)

    print("Success:", success)
    print("Response:", result)