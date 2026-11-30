# 🍽️ FLAVOR — Family Recipe Book

A full-stack, Hebrew (RTL) family recipe book built with **Angular 21** and **Flask**.

## Features

- **Sign in** with email/password or **Google**
- **Roles**
  - `reader` — browse, like, save favorites, comment
  - `uploader` — share recipes (after admin approval)
  - `admin` — manage users, categories and all recipes
- **Recipes** — image upload (3 auto-generated variants), ingredients, prep time, dairy / meat / parve
- **Edit & delete** — by the recipe owner or an admin
- **Categories** — managed by admins; "add a recipe to this category" pins the category in the form
- **Search** — by ingredients (partial match), filter by category and dairy/meat/parve, sort by newest / likes / views / prep time
- **Likes, favorites ("My favorites" page) and comments** — the recipe owner can reply to comments
- Responsive design with a single design system (`src/styles.css`)

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Angular 21 (standalone components, signals, zoneless) |
| Backend | Python 3.13, Flask, SQLAlchemy |
| Database | SQLite |
| Auth | Signed tokens (itsdangerous), Google Identity Services |
| Images | Pillow |

## Project Structure

```
recipes-project/
├── recipes-client/           # Angular frontend
│   └── src/
│       ├── styles.css        # design system (colors, buttons, forms, cards)
│       └── app/
│           ├── components/   # pages
│           ├── services/     # API calls
│           ├── guards/       # route permissions
│           └── shared/       # helpers
└── recipes-server/           # Flask backend
    ├── app.py                # app factory
    ├── .env.example          # configuration template
    └── src/
        ├── DAL/              # models + schema upgrades
        ├── BLL/              # business logic (services, auth, files)
        └── routes/           # thin HTTP layer
```

## Getting Started

### Prerequisites
- Node.js 20+
- Python 3.13+

### Backend

```bash
cd recipes-server
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

copy .env.example .env         # then fill in SECRET_KEY, ADMIN_EMAILS, GOOGLE_CLIENT_ID
python app.py                  # http://127.0.0.1:5000
```

Admins are defined only by `ADMIN_EMAILS` in `.env` — sign in with that email (or Google) and you are an admin.

### Frontend

```bash
cd recipes-client
npm install
npm start                      # http://localhost:4200
```

### Google sign-in (optional)

Create an OAuth Client ID (type *Web application*) in Google Cloud Console, add
`http://localhost:4200` to *Authorized JavaScript origins*, and put the ID in
`GOOGLE_CLIENT_ID` in `recipes-server/.env`.

## Notes

- `.env`, the database and uploaded images are **not** committed (see `.gitignore`).
