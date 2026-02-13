from flask import Flask, render_template, request, send_file
import os
import re
import zipfile
from mashup import generate_mashup
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)

OUTPUT_FOLDER = "outputs"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)


def send_email(receiver, zip_path):
    sender = os.environ.get("EMAIL_USER")
    password = os.environ.get("EMAIL_PASS")

    if not sender or not password:
        raise ValueError("Email credentials not found in environment variables")

    msg = EmailMessage()
    msg["Subject"] = "Your Mashup is Ready 🎶"
    msg["From"] = sender
    msg["To"] = receiver
    msg.set_content("Your mashup is attached.")

    with open(zip_path, "rb") as f:
        msg.add_attachment(f.read(), maintype="application", subtype="zip", filename="mashup.zip")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":

        singer = request.form["singer"]
        count = int(request.form["count"])
        duration = int(request.form["duration"])
        email = request.form["email"]

        if not is_valid_email(email):
            return "Invalid Email"

        output_mp3 = os.path.join(OUTPUT_FOLDER, "mashup.mp3")

        generate_mashup(singer, count, duration, output_mp3)

        zip_path = os.path.join(OUTPUT_FOLDER, "mashup.zip")

        with zipfile.ZipFile(zip_path, "w") as zipf:
            zipf.write(output_mp3, arcname="mashup.mp3")

        send_email(email, zip_path)

        return "Mashup sent to your email!"

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
