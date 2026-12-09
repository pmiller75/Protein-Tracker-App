# Protein Tracker for Weight Loss Surgery Patients

This application helps weight loss surgery patients monitor their daily protein intake and stay on track toward their personal protein goals. Patients can log the foods they eat along with the amount of protein each food contains, view, edit, and delete their entries, ensuring an accurate daily record.

---

## Features (Version 1)

- Patient registration and login with secure authentication.
- View and update patient profile.
- Create, view, update, and delete personal food entries with protein information.
- All data operations require the patient to be authenticated.
- Each patient can only access their own entries and profile information.

---

## API Endpoints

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

All endpoints related to food entries and profile require authentication.

---

## Installation and Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-folder>
