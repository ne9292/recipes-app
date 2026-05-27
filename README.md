# 🍽️ Recipes App

A full-stack recipe management application built with **Angular 21** (frontend) and **Flask** (backend).

---

## Features

- **Authentication** — Register, login, JWT-based sessions
- **Role-based access**
  - `reader` — Browse and search recipes
  - `uploader` — Add new recipes (requires admin approval)
  - `admin` — Full access: add, delete recipes, manage users
- **Recipe management** — Add with image upload, view details, delete
- **Image processing** — Auto-generates 3 image variants per recipe (B&W, rotated, flipped)
- **Ingredient search** — Search recipes by available ingredients with match scoring
- **Sort** — Sort recipes by preparation time
- **Promotion requests** — Readers can request uploader permissions; admins approve via dashboard

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Angular 21, TypeScript |
| Backend | Python 3.13, Flask |
| Database | SQLite (via SQLAlchemy) |
| Auth | JWT (itsdangerous) |
| Image processing | Pillow |

---

## Project Structure

recipes-project/
├── recipes-client/        # Angular frontend
│   ├── src/app/
│   │   ├── components/    # login, register, recipe-list, add-recipe, admin
│   │   ├── services/      # auth.service, recipe.service
│   │   ├── guards/        # auth.guard
│   │   ├── interceptors/  # auth.interceptor (JWT header)
│   │   └── models/        # recipe.model
│   └── proxy.conf.json    # Dev proxy → Flask :5000
│
└── recipes-server/        # Flask backend
├── app.py
├── src/
│   ├── DAL/           # User, Recipe, IngredientEntry models
│   ├── BLL/           # Auth, token, image processing, search logic
│   └── routes/        # user_routes, recipe_routes
└── show_recipes.py    # DB initialization script



---

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.13+

### Backend

```bash
cd recipes-server
python -m venv venv
venv\Scripts\activate        # Windows
pip install flask flask-sqlalchemy itsdangerous pillow werkzeug

# Initialize database with sample data
python show_recipes.py

# Run server (port 5000)
python app.py
Frontend

cd recipes-client
npm install
npm start                    # Runs on http://localhost:4200
API Endpoints
Method	Endpoint	Auth	Description
POST	/user/register	—	Register new user
POST	/user/login	—	Login, returns JWT token
POST	/user/request_for_promotion	reader	Request uploader role
POST	/user/approve_uploader	admin	Approve a user as uploader
GET	/user/all_users	admin	List all users
GET	/recipes	—	Get all recipes (supports ?sort=time, ?ingredients=a,b)
POST	/recipes/add	uploader/admin	Add recipe with image
DELETE	/recipes/delete?id=	admin	Delete recipe and its images
Default Users (after running show_recipes.py)
Email	Password	Role
admin@app.com	(set in .env)	Admin
uploader@app.com	123	Uploader
reader@app.com	123	Reader
