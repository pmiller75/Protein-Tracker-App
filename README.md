HEAD
This app helps users track their daily protein intake.
Protein Tracker App – practice branch for README note
This line tests the full local branch workflow.
Added a note to document our Git feature-branch workflow.
 2c4a10762bf258367062a846eb3cdfaff7c740da
This note was added from a local feature branch to practice clean branching and commit messages.
Run with Docker Compose
Prerequisites

Before running ProteinTracker, make sure you have installed:

Docker Desktop
Docker Compose (included with modern Docker Desktop installations)
Git
Environment configuration

Copy the example environment file:

bash
cp .env.example .env


Open .env and replace the placeholder secrets with your own development values.

Do not commit .env to Git.

Start the application

From the project root directory, run:

bash
docker compose up --build


The application should be available at:

text
http://localhost:8000
Run database migrations

In a second terminal window, run:

bash
docker compose exec web flask db upgrade


This applies the database migrations to PostgreSQL.

Verify the API

Use curl, Postman, or another API testing tool.

1. Register a user

POST /api/register

json
{
  "email": "compose-test@example.com",
  "password": "TestPassword123!"
}


2. Log in and obtain a JWT

POST /api/login

json
{
  "email": "compose-test@example.com",
  "password": "TestPassword123!"
}


Copy the access_token returned in the response.

3. Test the profile endpoint

GET /users/me without an Authorization header.

Expected response: 401 Unauthorized.

Then repeat with:

text
Authorization: Bearer YOUR_JWT_TOKEN


Expected response: 200 OK.

4. Create a FoodEntry

POST /api/food-entries

Include your JWT in the Authorization header.

Example JSON:

json
{
  "name": "Compose-test-chicken",
  "protein_grams": 31.5,
  "quantity": 1,
  "serving_unit": "serving",
  "notes": "Docker Compose persistence test"
}


Expected response: 201 Created.

5. Verify database persistence

Stop the containers:

bash
docker compose down


Start them again:

bash
docker compose up --build


Run the migration command if needed:

bash
docker compose exec web flask db upgrade


Log in again if necessary to obtain a JWT, then retrieve your food entries:

GET /api/food-entries

Expected result: The previously created FoodEntry should still exist.

This verifies that PostgreSQL data persists across container shutdowns and restarts using the named Docker volume.

Stop the application

To stop and remove the containers and network:

bash
docker compose down


The named PostgreSQL volume is preserved. To permanently remove the database volume, a separate docker compose down -v command is required.
