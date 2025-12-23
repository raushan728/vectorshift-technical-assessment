# VectorShift Integrations Technical Assessment

This repository contains the solution for the VectorShift Technical Assessment. The objective of this project was to extend the existing full-stack application architecture by implementing a HubSpot integration using OAuth 2.0.

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Implementation Details](#implementation-details)
3. [Technology Stack](#technology-stack)
4. [Prerequisites](#prerequisites)
5. [Installation and Configuration](#installation-and-configuration)
6. [Execution Instructions](#execution-instructions)
7. [System Architecture](#system-architecture)

---

## Project Overview
The application is a full-stack integration platform designed to connect with third-party SaaS tools. This submission specifically implements the **HubSpot** module, enabling the following core functionalities:
*   Secure user authentication via HubSpot OAuth 2.0.
*   Token exchange and management using Redis for state persistence.
*   Retrieval of CRM contact data from the HubSpot API.

---

## Implementation Details

### Backend Development
The backend logic is implemented in Python using the FastAPI framework. The primary modifications were made in `backend/integrations/hubspot.py`.

*   **Authorization (`authorize_hubspot`):** Constructs the OAuth 2.0 authorization URL with a secure state parameter (stored in Redis) and requests the `crm.objects.contacts.read` scope.
*   **Callback Handling (`oauth2callback_hubspot`):** Processes the redirect from HubSpot. It validates the state parameter to prevent CSRF attacks, exchanges the authorization code for an access token, and securely stores the token in Redis.
*   **Connection Verification (`get_hubspot_credentials`):** Checks Redis for valid tokens to confirm the connection status to the frontend.
*   **Data Retrieval (`get_items_hubspot`):** Utilizes the stored access token to query the HubSpot CRM Contacts API and formats the response into the standardized `IntegrationItem` object structure.
*   **Security:** Sensitive credentials (Client ID and Client Secret) are managed via Environment Variables (`.env`) instead of hardcoding.

### Frontend Development
The frontend is built with React.js.

*   **HubSpot Component (`src/integrations/hubspot.js`):** A new component created to handle the OAuth popup window, manage polling for window closure, and communicate with the backend APIs.
*   **Integration Mapping:** Updated `integration-form.js` and `data-form.js` to include HubSpot in the supported integrations list and handle the data display logic.

---

## Technology Stack
*   **Frontend:** React.js, Material UI, Axios
*   **Backend:** Python 3.10, FastAPI, Uvicorn, httpx
*   **Database:** Redis (Key-Value store for token management)
*   **External API:** HubSpot CRM API (v3)

---

## Prerequisites
Ensure the following are installed in the environment:
*   Python 3.10 or higher
*   Node.js and npm
*   Redis Server

---

## Installation and Configuration

### 1. Clone the Repository
Open your terminal and run the following commands to clone the project:

```bash
git clone https://github.com/raushan728/vectorshift-technical-assessment.git
cd vectorshift-technical-assessment
```

### 2. Backend Setup
Navigate to the backend directory and set up the Python environment.

```bash
cd backend
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Configuration:**
Create a `.env` file in the `backend/` directory and add your HubSpot App credentials:

```env
HUBSPOT_CLIENT_ID=your_client_id_here
HUBSPOT_CLIENT_SECRET=your_client_secret_here
```

### 3. Frontend Setup
Navigate to the frontend directory and install dependencies.

```bash
cd ../frontend
npm install
```

### 4. Database Setup
Ensure the Redis server is running.

```bash
# Command for Ubuntu/WSL
sudo service redis-server start
```

---

## Execution Instructions
To run the application, open three separate terminal windows:

**Terminal 1: Redis**
```bash
redis-server
```

**Terminal 2: Backend API**
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload
```
*The backend will start at http://localhost:8000*

**Terminal 3: Frontend Client**
```bash
cd frontend
npm run start
```
*The frontend will start at http://localhost:3000*

---

## System Architecture

The integration follows a standard OAuth 2.0 flow:

1.  **User Action:** User selects "HubSpot" and clicks "Connect" on the React frontend.
2.  **Authorization Request:** The frontend calls the backend `/authorize` endpoint.
3.  **Redirect:** The user is redirected to the HubSpot login page to approve permissions.
4.  **Token Exchange:** Upon approval, HubSpot redirects to the backend `/oauth2callback` endpoint. The backend swaps the authorization code for an Access Token and stores it in Redis.
5.  **Data Sync:** When "Load Data" is triggered, the backend retrieves the token from Redis, authenticates with HubSpot API, fetches the contact list, and returns the formatted JSON to the frontend.
