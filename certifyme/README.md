# CertifyMe Admin Portal

Flask backend for the Sky Foundation / CertifyMe Admin UI.

## Setup & Run

```bash
cd certifyme
pip install -r requirements.txt
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

## Project Structure

```
certifyme/
├── app.py                  # Flask app entry point
├── models.py               # SQLAlchemy models
├── auth.py                 # Auth blueprint (login, signup, forgot password)
├── opportunities.py        # Opportunities blueprint
├── requirements.txt
├── static/
│   ├── admin.css
│   └── admin.js
└── templates/
    └── admin.html
```

## API Endpoints

### Auth (`/api/auth`)
- `POST /signup` — Create admin account
- `POST /login` — Log in
- `POST /logout` — Log out (requires auth)
- `POST /forgot-password` — Request password reset
- `GET  /reset-password/<token>` — Validate reset token
- `POST /reset-password/<token>` — Set new password
- `GET  /me` — Get current session info

### Opportunities (`/api/opportunities`) — all require auth
- `GET    /` — List admin's opportunities
- `POST   /` — Create opportunity
- `GET    /<id>` — Get single opportunity
- `PUT    /<id>` — Update opportunity
- `DELETE /<id>` — Delete opportunity
