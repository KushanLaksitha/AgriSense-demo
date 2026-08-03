# AgriSense - Kivy Mobile App (Foundation)

AI-Driven Vegetable Production and Price Optimization System for Sri Lanka.
This is the **starting skeleton** built from the SRS (14 use cases) and SDS
(EER diagram, functional/non-functional requirements).

## Project Structure

```
agrisense_app/
├── main.py                    # App entry point
├── theme.py                   # Colors, districts, crops, constants
├── requirements.txt
├── config.py                   # MySQL connection settings (host/user/password/db)
├── database/
│   ├── models.py               # SQLAlchemy models (User, Crop, Prediction, ...)
│   └── db_manager.py           # MySQL engine/session + auto-create DB + seed crops
├── services/
│   └── auth_service.py         # Register / Login business logic
├── utils/
│   ├── validators.py           # FR1, FR6, FR12, FR37 input validation
│   └── security.py             # bcrypt password hashing (NFR12)
└── screens/
    ├── manager.py               # AgriSenseScreenManager (role-based routing)
    ├── login_screen.py
    ├── register_screen.py
    └── dashboard_screen.py      # Placeholder - customize per role next
```

## Setup

**1. Make sure MySQL server is running** (e.g. via XAMPP/WAMP, or MySQL
Community Server / Workbench installed directly). Default credentials
expected: `root` / `root` on `localhost:3306` — change these in `config.py`
if your setup is different, or set environment variables:
`AGRISENSE_DB_HOST`, `AGRISENSE_DB_PORT`, `AGRISENSE_DB_USER`,
`AGRISENSE_DB_PASSWORD`, `AGRISENSE_DB_NAME`.

**2. Install dependencies and run:**

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python main.py
```

On first run, `init_db()` (in `main.py`) will:
- Connect to MySQL and run `CREATE DATABASE IF NOT EXISTS agrisense`
- Create all tables (User, UserProfile, Region, Crop, ProductionRecord,
  MarketPrice, Prediction, Recommendation, Alert, Feedback)
- Seed the 5 supported vegetables (Okra, Cabbage, Beans, Carrots, Leeks)

You don't need to create the database manually — just make sure the MySQL
server itself is running and the `root` user/password in `config.py` matches
your local setup.

## What's already implemented

- Login screen + Register screen (KivyMD, matches the green AgriSense branding)
- Role selection (Farmer / Trader / Policymaker) + district dropdown (Matale, Kandy)
- Password hashing with bcrypt (12 rounds)
- Input validation rules from the SDS functional requirements table
- SQLAlchemy models mirroring the EER diagram exactly (User, UserProfile,
  Region, Crop, ProductionRecord, MarketPrice, Prediction, Recommendation,
  Alert, Feedback)
- Screen manager with `current_user` session state shared across screens

## Not implemented yet (next steps)

1. **Role-specific dashboards** — split `dashboard_screen.py` into
   Farmer / Trader / Policymaker views (use case 1.3.4–1.3.9).
2. **Price & Production forecast screens** — UI to pick vegetable + period,
   call the ML models, render charts (matplotlib or Kivy Garden graph).
3. **ML model integration** — after you train models in Jupyter, drop the
   `.pkl`/`.h5` files into a new `ml_models/` folder and load them in a
   `services/prediction_service.py`. Add a graceful fallback (demo/mock
   values) if the model files are missing, matching your usual pattern.
4. **Recommendation engine + Alerts** — `services/recommendation_service.py`
   and a background check (Clock.schedule_interval) for alert thresholds.
5. **Analytics dashboard & historical data screens** with charts.
6. **Feedback screen** wired to the `Feedback` model.
7. **Email verification flow** (FR4/FR5) — currently accounts are created as
   `active` immediately since there's no SMTP server configured. Add this
   back if you want the full inactive → email link → active flow.

## Suggested workflow

- Keep building the app screens/logic here.
- Train the LSTM/Random Forest price & production models separately in
  Google Colab / Jupyter Notebook using historical data.
- Export trained models (`.pkl` for scikit-learn/RandomForest,
  `.h5`/`.keras` for LSTM) and load them inside `services/prediction_service.py`
  with a try/except fallback to mock data, same pattern as your earlier
  IoT water management Flask app.
