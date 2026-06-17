import requests
import json
import os
from datetime import datetime, timedelta

FAST2SMS_KEY = os.environ.get("FAST2SMS_KEY")
DATA_FILE = os.path.expanduser("~/sms_scheduler/customers.json")

def load_customers():
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except:
        return []

def send_sms(phone, message):
    try:
        response = requests.post(
            "https://www.fast2sms.com/dev/bulkV2",
            headers={"authorization": FAST2SMS_KEY},
            data={
                "message": message,
                "language": "english",
                "route": "q",
                "numbers": phone
            }
        )
        result = response.json()
        print(f"SMS sent to {phone}: {result}")
        return result
    except Exception as e:
        print(f"SMS error: {e}")
        return None

def check_and_send():
    customers = load_customers()
    today = datetime.now()
    sent_count = 0

    for customer in customers:
        if sent_count >= 25:
            print("Daily SMS limit reached!")
            break

        phone = customer.get('phone', '')
        if not phone or len(phone) < 10:
            continue

        start_date = datetime.strptime(customer['startDate'], '%Y-%m-%d')
        
        # Calculate next payment date
        next_payment = start_date.replace(
            year=today.year,
            month=today.month
        )
        
        # If this month's date already passed, move to next month
        if next_payment.day < today.day:
            if today.month == 12:
                next_payment = next_payment.replace(year=today.year+1, month=1)
            else:
                next_payment = next_payment.replace(month=today.month+1)

        days_until = (next_payment - today).days

        # Send SMS if 4, 3, 2, 1 days before OR on payment day
        if days_until in [0, 1, 2, 3, 4]:
            name = customer['name']
            bike_no = customer['bikeNo']
            amount = customer['charge']
            customer_id = customer['id']
            upi = customer.get('upi', 'owner@upi')
            payment_date = next_payment.strftime('%d %B %Y')

            if days_until == 0:
                urgency_en = "TODAY is your payment day!"
                urgency_hi = "आज आपका भुगतान दिन है!"
            else:
                urgency_en = f"only {days_until} day{'s' if days_until > 1 else ''} left!"
                urgency_hi = f"सिर्फ {days_until} दिन बचे हैं!"

            upi_link = f"upi://pay?pa={upi}&am={amount}&tn=Parking-{customer_id}&cu=INR"

            english_msg = (
                f"Dear {name}, "
                f"Your parking fare of Rs.{amount} is due on {payment_date} - {urgency_en} "
                f"Bike: {bike_no} | ID: {customer_id} "
                f"Pay now: {upi_link} "
                f"- ParkPro Parking"
            )

            hindi_msg = (
                f"प्रिय {name} जी, "
                f"आपकी पार्किंग फीस Rs.{amount} दिनांक {payment_date} को देय है - {urgency_hi} "
                f"बाइक: {bike_no} | ID: {customer_id} "
                f"भुगतान करें: {upi_link}"
            )

            # Send English SMS
            result = send_sms(phone, english_msg)
            if result and result.get('return'):
                sent_count += 1
                print(f"✅ Sent to {name} ({phone}) - {days_until} days before")
            
            # Save log
            log_entry = {
                "date": today.strftime('%Y-%m-%d %H:%M'),
                "customer": name,
                "phone": phone,
                "days_before": days_until,
                "amount": amount
            }
            save_log(log_entry)

    print(f"\n✅ Done! Sent {sent_count} SMS today")

def save_log(entry):
    log_file = os.path.expanduser("~/sms_scheduler/sms_log.json")
    try:
        with open(log_file, 'r') as f:
            logs = json.load(f)
    except:
        logs = []
    logs.append(entry)
    with open(log_file, 'w') as f:
        json.dump(logs, f, indent=2)

if __name__ == "__main__":
    print(f"🕐 Running SMS check: {datetime.now()}")
    check_and_send()
