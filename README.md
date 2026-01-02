# Learning Navigator Backend Engine

A backend navigation engine for a learning platform, designed like a GPS for education. Built with Flask and MySQL.

## Features

- **JWT Authentication**: Secure endpoints with role-based access (Learner/Teacher).
- **Knowledge Map**: Visual representation of learner's proficiency and learning paths.
- **Activity Tracking**: Aggregated metrics on different learning activities.
- **Intelligent Recommendations**: Suggests next topics based on prerequisite completion (70% threshold).
- **Activity Balance Analysis**: Identifies if a learner is spending too much time on one type of activity (80% threshold).

## Tech Stack

- **Framework**: Flask
- **Database**: MySQL (SQLAlchemy ORM)
- **Auth**: Flask-JWT-Extended
- **Environment Management**: python-dotenv

## Database Schema

- `users`: Stores user credentials and roles.
- `topics`: Core learning units.
- `learning_paths`: Defines prerequisite/successor relationships between topics.
- `learner_proficiency`: Tracks proficiency (0-1) for each user-topic pair.
- `activities`: Logs time spent on reading, coding, and quizzes.

## Getting Started

### Prerequisites

- Python 3.8+
- MySQL Server

### Installation

1. **Clone the repository** (or navigate to the project directory).
2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Setup Environment Variables**:
   Create a `.env` file in the root directory:
   ```env
   DATABASE_URL=mysql+mysqlconnector://<user>:<password>@<host>/gooru_navigator
   SECRET_KEY=your-secret-key
   JWT_SECRET_KEY=your-jwt-secret
   ```
5. **Initialize Database**:
   Ensure MySQL is running and the database `gooru_navigator` exists. Run the seed script to create tables and sample data:
   ```bash
   python seed.py
   ```

### Running the Project

#### Option 1: Standard Python
```bash
python run.py
```

#### Option 2: Docker
1. Build the image:
   ```bash
   docker build -t gooru-navigator .
   ```
2. Run the container:
   ```bash
   docker run -p 5000:5000 --env-file .env gooru-navigator
   ```

The server will start at `http://127.0.0.1:5000`.

## API Documentation

### Authentication
- `POST /auth/register`: Register a new user.
- `POST /auth/login`: Login and receive a JWT token.

### Learner Endpoints (JWT Required)
- `GET /learner/<id>/map`: Get the learner's knowledge map and proficiency.
- `GET /learner/<id>/activities`: Get aggregated activity time and balance assessment.
- `GET /learner/<id>/recommendations`: Get recommended next topics.

## Design Assumptions

- **Proficiency**: Measured on a scale of 0.0 to 1.0.
- **Thresholds**: 
    - A topic is considered "ready" for recommendation if all its prerequisites have a proficiency of at least **0.7**.
    - A topic is flagged as "Needs Attention" if its proficiency is below **0.3**.
- **Activity Diversity**: An activity set is flagged as "Low Diversity" if any single activity type accounts for more than **80%** of total activities.
- **Roles**: 
    - `Learner`: Accesses own data only.
    - `Teacher`: Can access data for multiple learners (implemented as unrestricted in this version).
    - `Admin`: Full system access.
- **Data Volume**: The system is designed for a small to medium dataset as specified in the assignment.

## Creative Thinking (Extra Things Improved):

Beyond the mandatory requirements, I have implemented several creative features to enhance the "Navigator" experience:

### 1. Route Planner (`POST /planner`)
Just like a GPS finds the best road, this endpoint finds the **shortest path of prerequisites** required to reach a target topic. It uses a Breadth-First Search (BFS) algorithm to ensure the most efficient learning journey.

### 2. Learning Velocity (`GET /learner/<id>/velocity`)
This metric calculates the "speed" of learning by measuring **Proficiency Points gained per Minute spent**. This helps learners understand their efficiency and helps teachers identify students who may need more time.

### 3. Teacher Insights (`GET /teacher/insights`)
An advanced analytics endpoint for Teachers/Admins that automatically identifies **"Struggling Topics"**—topics where the average proficiency across all learners is below 40%. It provides actionable recommendations for classroom review.

### 4. Role-Based Access (Admin)
While the PDF focused on Learners/Teachers, I've integrated a full **Admin** role capability into the schema and auth logic to support future system-wide management.

### 5. Dockerized Environment
To make the project "production-ready" and easy to test, I've included a **Dockerfile**. This ensures consistency across different environments and simplifies the deployment process for future developers.
