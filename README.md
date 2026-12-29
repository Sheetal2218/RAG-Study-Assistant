# RAG Study Assistant

A Django web app that answers questions from your PDF notes.

## Features
- Signup, login and logout
- PDF upload for each user
- Question answering using RAG
- Summary of notes
- Quiz with score

## Tech Stack
Python, Django, SQLite, Bootstrap, JavaScript, pypdf, Groq API

## How it works
PDF → text chunks → TF-IDF retrieval → LLM → answer

## Run locally
1. `python -m venv venv`
2. `venv\Scripts\activate`
3. `pip install django pypdf`
4. Create a `.env` file with `SECRET_KEY=...` and `GROQ_API_KEY=...`
5. `python manage.py migrate`
6. `python manage.py runserver`
