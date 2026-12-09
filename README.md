Protein Tracker for Weight Loss Surgery Patients

This application helps weight loss surgery patients monitor their daily protein intake and stay on track toward their personal protein goals. Patients can log the foods they eat along with the amount of protein each food contains, view, edit, and delete their entries, ensuring an accurate daily record.

Features (Version 1)
Patient registration and login with secure authentication.
View and update patient profile.
Create, view, update, and delete personal food entries with protein information.
All data operations require the patient to be authenticated.
Each patient can only access their own entries and profile information.
API Endpoints
Authentication
POST /register - Create a new patient account.
POST /login - Authenticate and receive an access token.
Profile
GET /profile - View logged-in patient's profile.
PUT /profile - Update logged-in patient's profile.
Food Entries
GET /food-entries - Retrieve all food entries of the logged-in patient.
POST /food-entries - Add a new food entry.
GET /food-entries/{id} - View a specific food entry by ID.
PUT /food-entries/{id} - Update a specific food entry.
DELETE /food-entries/{id} - Delete a specific food entry.

All endpoints related to food entries and profile require authentication.

Installation and Setup

Follow these steps to set up and run the application locally.

1. Clone the repository
bash
git clone <repository-url>
cd <repository-folder>
2. Create a virtual environment
bash
python3 -m venv .venv
3. Activate the virtual environment
bash
source .venv/bin/activate
4. Install dependencies
bash
pip install -r requirements.txt
5. Configure environment variables

Create a .env file using .env.example as a guide.

6. Run the Flask application
bash
flask --app 'proteintracker:create_app()' run
7. Open the application

Visit http://127.0.0.1:5000 in your browser.

Environment Variables

The application uses the following environment variables, which should be configured in a .env file in the project root directory.

Variable	Description	Example
SECRET_KEY	Secret key used by Flask for session security.	your-secret-key
JWT_SECRET	Secret key used to sign authentication tokens.	your-jwt-secret
DATABASE_URL	Database connection URL. Defaults to SQLite in development if not provided.	sqlite:///dev.db
Example .env file
env
SECRET_KEY=your-secret-key
JWT_SECRET=your-jwt-secret
DATABASE_URL=sqlite:///dev.db


Notes:

SECRET_KEY and JWT_SECRET should be replaced with secure, randomly generated values.
In development, the application defaults to sqlite:///dev.db if DATABASE_URL is not provided.
In production, DATABASE_URL must be configured.
Testing uses an in-memory SQLite database and does not require DATABASE_URL.
Never commit your .env file or real secret keys to GitHub.0

Migrations

This project uses Flask-Migrate and Alembic to manage database schema changes.

After cloning the repository, creating your virtual environment, installing dependencies, and configuring your .env file, run the following command to apply database migrations:

bash
flask --app 'proteintracker:create_app()' db upgrade


Run this command whenever new database migrations have been created, such as after adding or modifying database models, to update the database schema.
