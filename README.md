from flask import Flask
from proteintracker.extensions import db, migrate
from proteintracker.routes import bp
from config import config_map
from flask_sqlalchemy import SQLAlchemy

### Authentication

- `POST /register` - Create a new patient account.  
- `POST /login` - Authenticate and receive an access token.

### Profile

- `GET /profile` - View logged-in patient's profile.
- `PUT /profile` - Update logged-in patient's profile.

### Food Entries

- `GET /food-entries` - Retrieve all food entries of the logged-in patient.
- `POST /food-entries` - Add a new food entry.
- `GET /food-entries/{id}` - View a specific food entry by ID.
- `PUT /food-entries/{id}` - Update a specific food entry.
- `DELETE /food-entries/{id}` - Delete a specific food entry.


   git clone <repository-url>
   cd <repository-folder>
