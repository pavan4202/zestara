# Zestara - Video on Demand Platform

Zestara is a feature-rich video on-demand platform built with Django. It allows users to browse, watch, and interact with a collection of videos, while providing a comprehensive admin interface for managing content and users.

## Features

*   **User Management:**
    *   User registration, login, and logout functionality.
    *   Profile management, including nickname, avatar, and email updates.
    *   Password change and subscription management.
*   **Video Playback:**
    *   Browse videos by classification.
    *   Search for videos by title.
    *   Like and collect favorite videos.
    *   View video details, including description and view count.
*   **Commenting System:**
    *   Post comments on videos.
    *   View comments from other users.
*   **Admin Interface:**
    *   Dashboard with website statistics.
    *   Manage videos, classifications, comments, and users.
    *   Publish, edit, and delete videos.
    *   Send email notifications to subscribed users.
    *   Review and manage user feedback.

## Setup

To set up the project for local development, follow these steps:

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/zestara.git
    cd zestara
    ```

2.  **Create a virtual environment and activate it:**

    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Apply the database migrations:**

    ```bash
    python manage.py migrate
    ```

5.  **Create a superuser account:**

    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the development server:**

    ```bash
    python manage.py runserver
    ```

The application will be available at `http://127.0.0.1:8000/`.

## Usage

*   **User Area:**
    *   Access the main site at `http://127.0.0.1:8000/`.
    *   Register for a new account or log in with an existing one.
    *   Browse and watch videos, leave comments, and manage your profile.
*   **Admin Area:**
    *   Access the admin interface at `http://127.0.0.1:8000/myadmin/`.
    *   Log in with the superuser account created during setup.
    *   Manage the website's content and users.