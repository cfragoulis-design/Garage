# GarageLead Bot

A simple FastAPI lead capture MVP for garages, detailing shops, body shops, and car-related local businesses.

The app:

- shows a customer lead form
- collects name, phone, email, car model, service type, and message
- generates a Greek AI suggested reply
- emails the business owner with the lead details and suggested reply
- deploys easily on Railway

## Local setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

## Environment variables

Create these variables in Railway:

```env
OPENAI_API_KEY=your_openai_key
RESEND_API_KEY=your_resend_key
BUSINESS_NAME=GarageLead Demo
BUSINESS_EMAIL=your_email@example.com
FROM_EMAIL=GarageLead <onboarding@resend.dev>
```

For the first demo, you can use Resend's default onboarding sender. Later, add your own verified domain in Resend.

## Railway deploy

1. Push this repo to GitHub.
2. Create a new Railway project.
3. Choose Deploy from GitHub.
4. Add the environment variables above.
5. Deploy.

## Notes

This is an MVP. For production, add:

- database storage
- admin dashboard
- spam protection
- rate limiting
- proper privacy policy / GDPR text
- verified sender domain
- business-specific branding
