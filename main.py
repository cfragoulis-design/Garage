import os
from datetime import datetime
from html import escape
from typing import Optional

import resend
from dotenv import load_dotenv
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader, select_autoescape
from openai import OpenAI

load_dotenv()

app = FastAPI(title="GarageLead Bot")

templates = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(["html", "xml"]),
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "GarageLead Demo")
BUSINESS_EMAIL = os.getenv("BUSINESS_EMAIL", "owner@example.com")
FROM_EMAIL = os.getenv("FROM_EMAIL", "GarageLead <onboarding@resend.dev>")

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
resend.api_key = RESEND_API_KEY


def generate_ai_reply(
    name: str,
    phone: str,
    car_model: str,
    service_type: str,
    message: str,
) -> str:
    """Generate a short Greek reply suggestion for the business owner."""
    if not client:
        return (
            f"Καλησπέρα {name}, ευχαριστούμε για το μήνυμά σας. "
            f"Λάβαμε το αίτημά σας για {service_type} στο {car_model}. "
            "Θα επικοινωνήσουμε μαζί σας σύντομα για περισσότερες λεπτομέρειες."
        )

    prompt = f"""
You are helping a Greek car workshop reply to a new customer lead.

Business: {BUSINESS_NAME}

Customer details:
Name: {name}
Phone: {phone}
Car model: {car_model}
Requested service: {service_type}
Message: {message}

Write a short, professional reply in Greek.
The reply should:
- thank the customer
- mention their car and requested service
- ask for one or two useful follow-up details if needed
- suggest that the business will contact them soon
- sound natural, not robotic
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You write helpful Greek business replies."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.4,
    )

    return response.choices[0].message.content.strip()


def send_owner_email(
    name: str,
    phone: str,
    email: Optional[str],
    car_model: str,
    service_type: str,
    message: str,
    ai_reply: str,
) -> None:
    """Send the lead details to the business owner via Resend."""
    if not RESEND_API_KEY:
        print("RESEND_API_KEY missing. Email not sent.")
        print({
            "name": name,
            "phone": phone,
            "email": email,
            "car_model": car_model,
            "service_type": service_type,
            "message": message,
            "ai_reply": ai_reply,
        })
        return

    subject = f"New lead for {BUSINESS_NAME}: {service_type}"

    safe_name = escape(name)
    safe_phone = escape(phone)
    safe_email = escape(email or "-")
    safe_car_model = escape(car_model)
    safe_service_type = escape(service_type)
    safe_message = escape(message).replace("\n", "<br>")
    safe_ai_reply = escape(ai_reply).replace("\n", "<br>")

    html = f"""
    <h2>New customer lead</h2>

    <p><strong>Name:</strong> {safe_name}</p>
    <p><strong>Phone:</strong> {safe_phone}</p>
    <p><strong>Email:</strong> {safe_email}</p>
    <p><strong>Car:</strong> {safe_car_model}</p>
    <p><strong>Service:</strong> {safe_service_type}</p>
    <p><strong>Message:</strong><br>{safe_message}</p>

    <hr>

    <h3>Suggested reply</h3>
    <p>{safe_ai_reply}</p>

    <hr>

    <p><small>Received at {datetime.now().strftime("%Y-%m-%d %H:%M")}</small></p>
    """

    resend.Emails.send({
        "from": FROM_EMAIL,
        "to": [BUSINESS_EMAIL],
        "subject": subject,
        "html": html,
    })


@app.get("/", response_class=HTMLResponse)
def lead_form(request: Request):
    template = templates.get_template("form.html")
    return template.render(business_name=BUSINESS_NAME)


@app.post("/lead", response_class=HTMLResponse)
def submit_lead(
    request: Request,
    name: str = Form(...),
    phone: str = Form(...),
    email: Optional[str] = Form(None),
    car_model: str = Form(...),
    service_type: str = Form(...),
    message: str = Form(...),
):
    ai_reply = generate_ai_reply(
        name=name,
        phone=phone,
        car_model=car_model,
        service_type=service_type,
        message=message,
    )

    send_owner_email(
        name=name,
        phone=phone,
        email=email,
        car_model=car_model,
        service_type=service_type,
        message=message,
        ai_reply=ai_reply,
    )

    template = templates.get_template("success.html")
    return template.render(business_name=BUSINESS_NAME)
