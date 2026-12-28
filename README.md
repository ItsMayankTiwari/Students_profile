# Student Directory

A lightweight, minimalist web app built while learning **FastAPI** to store and browse college friends' profiles as colourful cards.

## Features

- **View Students:** Browse everyone's profile cards with instant search across name, roll number, branch, city, hostel, and fun facts.
- **By Branch:** Filter and group students branch-wise.
- **Sort:** Order cards by Roll Number, Name, Age, or CGPA (ascending or descending).
- **Add, Edit & Delete:** Full CRUD support with toast notifications on save.
- **Interactive API Docs:** Built-in FastAPI Swagger UI available at `/docs`.

## Tech Stack

- **Backend:** FastAPI, Pydantic
- **Frontend:** Vanilla HTML, CSS, JavaScript (single-page minimalist UI)
- **Storage:** Upstash Redis on Vercel (falls back to a local `students.json` file during local development)
- **Hosting:** Vercel

## Project Structure

```text
Students_profile/
├── api/
│   ├── index.py         # FastAPI backend & routes
│   └── _index.html      # Minimalist card-based frontend
├── requirements.txt
├── vercel.json
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/view` | Get all students |
| `GET` | `/student/{student_id}` | Get a single student by roll number |
| `GET` | `/branches` | Get students grouped by branch |
| `GET` | `/sort?sort_by=...&order=...` | Sort by `roll_number`, `name`, `age`, or `cgpa` |
| `POST` | `/create` | Add a new student |
| `PUT` | `/edit/{student_id}` | Update an existing student's details |
| `DELETE` | `/delete/{student_id}` | Delete a student |
| `GET` | `/about` | Project info message |
| `GET` | `/docs` | FastAPI Swagger UI |

## Run Locally

1. Clone the repository:
   ```bash
   git clone [https://github.com/ItsMayankTiwari/Students_profile.git](https://github.com/ItsMayankTiwari/Students_profile.git)
   cd Students_profile
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the server:
   ```bash
   uvicorn api.index:app --reload
   ```
4. Open `http://127.0.0.1:8000` in your browser (or `http://127.0.0.1:8000/docs` for Swagger UI).
