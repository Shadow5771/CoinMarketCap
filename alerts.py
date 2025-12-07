import pandas as pd
import os
from datetime import datetime

# File paths
SNAPSHOT_FILE = "data/crypto_snapshot.csv"
ALERT_LOG = "logs/alerts.csv"

# Threshold for alert
ALERT_THRESHOLD = 5.0  # ±5%


# ---------------------------------------------------
# LOAD SNAPSHOT
# ---------------------------------------------------
def load_snapshot():
    if not os.path.exists(SNAPSHOT_FILE):
        print("❌ Snapshot file not found.")
        return pd.DataFrame()

    try:
        df = pd.read_csv(SNAPSHOT_FILE)

        # Convert numeric columns safely
        df["current_price"] = pd.to_numeric(df["current_price"], errors="coerce")
        df["price_change_24h"] = pd.to_numeric(df["price_change_24h"], errors="coerce")

        return df
    except Exception as e:
        print(f"❌ Error loading snapshot: {e}")
        return pd.DataFrame()


# ---------------------------------------------------
# GENERATE ALERTS
# ---------------------------------------------------
def generate_alerts():
    df = load_snapshot()
    if df.empty:
        print("⚠ No data available. Alerts skipped.")
        return pd.DataFrame()

    alerts = df[
        (df["price_change_24h"] >= ALERT_THRESHOLD) |
        (df["price_change_24h"] <= -ALERT_THRESHOLD)
    ]

    if alerts.empty:
        print("ℹ No alerts triggered today.")
        return pd.DataFrame()

    # Add timestamp column
    alerts["alert_time"] = datetime.now().isoformat()

    return alerts


# ---------------------------------------------------
# OPTIONAL EMAIL (DISABLED BY DEFAULT)
# ---------------------------------------------------
EMAIL_ENABLED = False   # Change to True if you configure Gmail

if EMAIL_ENABLED:
    import smtplib
    from email.mime.text import MIMEText

    EMAIL_SENDER = "yourmail@gmail.com"
    EMAIL_PASS = "APP_PASSWORD"
    EMAIL_RECEIVER = "yourmail@gmail.com"

    def send_email_alert(message):
        msg = MIMEText(message)
        msg["Subject"] = "🚨 Crypto Price Alerts"
        msg["From"] = EMAIL_SENDER
        msg["To"] = EMAIL_RECEIVER

        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(EMAIL_SENDER, EMAIL_PASS)
                server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
            print("📩 Email sent successfully!")
        except Exception as e:
            print("❌ Email Error:", e)


# ---------------------------------------------------
# OPTIONAL TELEGRAM (DISABLED BY DEFAULT)
# ---------------------------------------------------
TELEGRAM_ENABLED = False  # Change to True if configured

if TELEGRAM_ENABLED:
    import requests

    TELEGRAM_TOKEN = "BOT_TOKEN"
    CHAT_ID = "CHAT_ID"

    def send_telegram_alert(message):
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        data = {"chat_id": CHAT_ID, "text": message}

        try:
            requests.post(url, data=data)
            print("📨 Telegram alert sent!")
        except Exception as e:
            print("❌ Telegram Error:", e)


# ---------------------------------------------------
# SAVE & SEND ALERTS
# ---------------------------------------------------
def save_alerts(alerts_df):
    os.makedirs("logs", exist_ok=True)

    file_exists = os.path.exists(ALERT_LOG)

    if file_exists:
        alerts_df.to_csv(ALERT_LOG, mode="a", header=False, index=False)
    else:
        alerts_df.to_csv(ALERT_LOG, index=False)

    print(f"🚨 Alerts saved → {ALERT_LOG}")


# ---------------------------------------------------
# MAIN
# ---------------------------------------------------
if __name__ == "__main__":
    alerts = generate_alerts()

    if alerts.empty:
        print("✔ No alerts generated today.")
    else:
        save_alerts(alerts)

        # Format message
        msg = "\n".join([
            f"{row['name']} ({row['symbol']}): {row['price_change_24h']:.2f}%"
            for _, row in alerts.iterrows()
        ])

        # Optional sends
        if EMAIL_ENABLED:
            send_email_alert(msg)

        if TELEGRAM_ENABLED:
            send_telegram_alert(msg)

        print("✔ Alert process completed.")
