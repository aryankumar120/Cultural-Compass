# Cultural Compass: AI Taste Navigator 🧭

## Table of Contents

* [Introduction](#introduction)
* [Problem Solved](#problem-solved)
* [Features](#features)
* [How It Works](#how-it-works)
* [Technologies Used](#technologies-used)
* [Setup & Installation](#setup--installation)
* [Running the Application](#running-the-application)
* [Usage](#usage)
* [Project Structure](#project-structure)
* [Challenges & Learnings](#challenges--learnings)
* [Future Enhancements](#future-enhancements)
* [Contributing](#contributing)
* [License](#license)

---

## Introduction ✨

Welcome to the **Cultural Compass: AI Taste Navigator**! This innovative project is an AI-powered lifestyle guide designed to bring you deeply personalized and culturally intelligent recommendations. Tired of generic suggestions? Our Compass dives deep to connect your diverse passions and provide insights that truly resonate, all while respecting your privacy. 🕵️‍♀️

---

## Problem Solved 🧩

Traditional recommendation systems often fall short. They are usually siloed (only movies, or just music), lack true cultural depth, and frequently demand extensive personal data. This leaves users with superficial suggestions that don't capture their unique tastes or how their varied interests intertwine. The Cultural Compass addresses this by offering nuanced, cross-domain insights without intrusive data collection. 🔒

---

## Features 🚀

* **Intelligent LLM Integration:** Leverages Google Gemini for natural language understanding, entity extraction, and insightful synthesis of recommendations. 🧠
* **Deep, Privacy-First Cultural Intelligence:** Integrates with Qloo’s Taste AI™ API, a powerful knowledge graph of cultural preferences. It finds unique cross-domain affinities (e.g., connecting music tastes to travel destinations ✈️ or dining experiences 🍽️) without using Personally Identifiable Information (PII).
* **Explained Recommendations:** Provides not just suggestions, but clear explanations of *why* a recommendation is a good fit, fostering deeper understanding and trust. 💡
* **Cross-Domain Discovery:** Uncovers unexpected connections across various cultural domains like music 🎶, film 🎬, dining 🍽️, travel 🌍, fashion 👗, and art 🎨.
* **Robust & Resilient:** Designed with intelligent LLM-driven fallbacks, ensuring the application always delivers a meaningful recommendation, even for niche inputs or when external APIs face limitations. 💪
* **Intuitive User Interface:** A clean, user-friendly chat-like interface built with Streamlit for seamless interaction. 💬

---

## How It Works ⚙️

The Cultural Compass operates through a sophisticated, multi-stage pipeline:

1.  **Natural Language Input:** You express your cultural interests (e.g., "I love classical music and appreciate abstract art"). ✍️
2.  **LLM Entity Extraction:** Google Gemini interprets your input, identifies key cultural entities (like "classical music" or "abstract art"), and their domains. 🎯
3.  **Qloo Item Search & Categorization:** The system queries Qloo's `/search` and `/v2/tags/search` endpoints to find precise `urn:entity` IDs (for specific items like artists, movies) or `urn:tag` IDs (for genres or concepts). 🆔
4.  **Qloo Tag Generation:** Identified Qloo IDs are used with Qloo's `/v2/insights` API to generate a comprehensive set of relevant cultural tags that define your composite taste profile. If Qloo cannot provide tags, a fallback LLM call generates generic tags. 🏷️
5.  **Qloo Recommendation Search:** Using these tags, the system queries Qloo's `/v2/insights` API again to find recommendations in diverse target domains (travel, dining, fashion, etc.) that align with your taste. 🌐
6.  **LLM Recommendation Synthesis:** Finally, Gemini takes all the retrieved Qloo data (or a general LLM-generated recommendation if Qloo found no specific matches) and synthesizes it into a personalized, engaging, and *explained* natural language response. ✨

---

## Technologies Used 🛠️

* **Language:** Python
* **Backend Framework:** [FastAPI](https://fastapi.tiangolo.com/)
* **Frontend Framework:** [Streamlit](https://streamlit.io/)
* **Large Language Model:** [Google Gemini API](https://ai.google.dev/)
* **Cultural Intelligence API:** [Qloo Taste AI™ API](https://www.qloo.com/products/api)
* **HTTP Requests:** `requests` library
* **Environment Variables:** `python-dotenv`

---

## Setup & Installation 🚀

Follow these steps to get your Cultural Compass running locally:

1.  **Clone the Repository:**
    ```bash
    git clone [https://github.com/your-username/cultural-compass.git](https://github.com/your-username/cultural-compass.git)
    cd cultural_compass
    ```
    (Remember to replace `your-username/cultural-compass.git` with the actual URL of your GitHub repository).

2.  **Create and Activate Virtual Environment:**
    It's highly recommended to use a virtual environment to manage dependencies.
    ```bash
    python -m venv venv
    ```
    * **On macOS/Linux:**
        ```bash
        source venv/bin/activate
        ```
    * **On Windows (Command Prompt):**
        ```bash
        venv\Scripts\activate
        ```
    * **On Windows (PowerShell):**
        ```bash
        .\venv\Scripts\Activate.ps1
        ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    (If you don't have `requirements.txt` yet, you can create it after installing necessary packages:
    `pip install fastapi uvicorn requests python-dotenv google-generativeai streamlit`
    Then: `pip freeze > requirements.txt`)

4.  **Get Your API Keys:**
    * **Google Gemini API Key:** Head over to [Google AI Studio](https://aistudio.google.dev/) and generate a new API key.
    * **Qloo Taste AI™ API Key:** Contact Qloo through their website ([qloo.com](https://www.qloo.com/)) or the hackathon organizers to request your specific hackathon API key. The API server URL for the hackathon is `https://hackathon.api.qloo.com`.

5.  **Configure Environment Variables:**
    * Create a file named `.env` in the root of your project directory (`cultural_compass/`).
    * Add your API keys to this file:
        ```env
        GEMINI_API_KEY="YOUR_GOOGLE_GEMINI_API_KEY_HERE"
        QLOO_API_KEY="YOUR_QLOO_API_KEY_HERE"
        ```
    * **Crucial:** Make sure you **do NOT** commit your `.env` file to Git! Add `.env` to your `.gitignore` file.

---

## Running the Application ▶️

The application consists of two main components: a FastAPI backend API and a Streamlit frontend UI. Both need to be running concurrently.

1.  **Start the FastAPI Backend:**
    Open your first terminal window, ensure your virtual environment is active, navigate to the project root, and run:
    ```bash
    uvicorn main:app --reload
    ```
    The `--reload` flag will automatically restart the server whenever you save changes to your backend code.

2.  **Start the Streamlit Frontend:**
    Open a *second* terminal window, activate your virtual environment, navigate to the project root, and run:
    ```bash
    streamlit run frontend_app.py
    ```
    This will automatically open the application in your default web browser (typically at `http://localhost:8501`).

---

## Usage 💬

Once both the backend and frontend are running, navigate to `http://localhost:8501/` in your web browser:

* **Enter Your Tastes:** Type your cultural interests into the chat input box at the bottom of the page (e.g., "I love sci-fi movies and Japanese food" or "Suggest a restaurant for someone who likes classical music and art museums.").
* **Automatic Sending:** Simply press `Enter` to send your message. The system is designed to process your request automatically.
* **Explore Examples:** Click on the suggested example prompts to quickly see the system in action and get diverse recommendations.

---

## Project Output 📁🔥
<img width="1414" height="791" alt="Screenshot 2025-08-01 at 1 32 13 PM" src="https://github.com/user-attachments/assets/7214c1b3-ba76-4e9c-be70-013e5eadac35" />
