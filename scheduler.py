import schedule
import time
from sms_scheduler import check_and_send

# Run every day at 9 AM
schedule.every().day.at("09:00").do(check_and_send)

print("📅 SMS Scheduler running 24/7...")
print("Will check and send SMS daily at 9 AM")

while True:
    schedule.run_pending()
    time.sleep(60)
