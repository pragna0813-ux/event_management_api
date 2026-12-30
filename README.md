# Event Management System API

A Flask backend API built for the QSkill Internship (Slab 2).

## Features
- View and filter events by date or location (`GET /events?date=...&location=...`)
- View a single event (`GET /events/<id>`)
- Create, update, and delete events with admin authentication (`POST /events`, `PUT /events/<id>`, `DELETE /events/<id>`)
- Register for an event with capacity checks (`POST /events/<id>/register`)
- Cancel event registration (`DELETE /events/<id>/register`)

## How to Run
1. Open the `event_management_api` folder in VS Code.
2. Install dependencies:
   ```bash
   .\venv\Scripts\python.exe -m pip install -r requirements.txt