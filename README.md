# 🚀 Tips Hindawi Challenge (June–July) 2026

> 🏆 This repository is my official submission for the **Tips Hindawi Challenge (June–July 2026)**.

---

# 👤 Participant

| Field                | Value                                |
| -------------------- | ------------------------------------ |
| **Full Name**        | *Alaa Abdelhalim Khamis*                          |
| **Project Name**     | AI Personal Tutor                    |
| **GitHub Username**  | *Alaa47622*               |
| **Challenge Batch**  | June–July 2026                       |
| **Training Program** | Large Language Models (LLMs) Program |
| **Organization**     | Edrak for AI                         |

---

# 📖 Project Overview

**AI Personal Tutor** is an intelligent tutoring application that helps students learn from their own study materials.

Users can upload lecture notes or textbooks (PDF or TXT), ask for explanations about any topic, and receive AI-generated quizzes to test their understanding. The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from the uploaded document before generating responses, ensuring explanations are grounded in the student's learning material whenever possible.

The project combines modern LLM techniques with an intuitive Streamlit interface to provide a personalized learning experience.

---

# ✨ Features

* 📄 Upload PDF and TXT study materials.
* 🔍 Retrieve relevant content using Retrieval-Augmented Generation (RAG).
* 💡 Generate clear, student-friendly explanations.
* 📝 Automatically create quizzes for each explained topic.
* ✅ Support both multiple-choice and open-ended questions.
* 🎯 Evaluate student answers with scores from 0–10.
* 📊 Provide personalized feedback and highlight missing concepts.
* 📈 Track average quiz scores across the learning session.
* 📚 Keep track of covered topics.
* 💬 Maintain conversation history for contextual tutoring.
* 🎨 Modern, responsive Streamlit user interface.

---

# 🏗️ System Architecture

The project consists of three main components:

### Frontend

* Built with **Streamlit**
* Modern glassmorphism UI
* Document upload
* Topic selection
* Quiz interface
* Progress dashboard

### Backend

* Document ingestion
* Text chunking
* Embedding generation
* Vector database management
* LLM interaction
* Quiz generation
* Answer evaluation

### AI Pipeline

1. Upload PDF/TXT document
2. Extract text
3. Split into chunks
4. Generate embeddings using HuggingFace
5. Store embeddings in Chroma Vector Database
6. Retrieve relevant context
7. Send retrieved context to Groq LLM
8. Generate:

   * Explanation
   * Example
   * Quiz questions
9. Evaluate user answers
10. Return score and constructive feedback

---

# 🛠️ Technologies Used

### Programming Language

* Python 3

### Frontend

* Streamlit

### AI & LLM

* LangChain
* Groq API
* Llama 3.1 / Llama 3.3
* Gemma 2

### Retrieval-Augmented Generation (RAG)

* Chroma Vector Database
* HuggingFace Embeddings
* sentence-transformers/all-MiniLM-L6-v2

### Document Processing

* PyPDFLoader
* TextLoader
* RecursiveCharacterTextSplitter

### Data Validation

* Pydantic

### Other Libraries

* tempfile
* os

---

# ⚙️ Installation

## 1. Clone the repository

```bash
git clone https://github.com/yourusername/AI-Personal-Tutor.git

cd AI-Personal-Tutor
```

## 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Obtain a Groq API Key

Create a free API key from:

https://console.groq.com/keys

---

## 5. Run the application

```bash
streamlit run app.py
```

---

# 🚀 Usage

1. Launch the Streamlit application.
2. Enter your Groq API Key.
3. Choose the desired LLM model.
4. Upload a PDF or TXT study document.
5. Select one of the available modes:

   * Explain a Topic
   * Quiz Me
6. Enter the topic you want to study.
7. Review the AI-generated explanation.
8. Answer the generated quiz questions.
9. Receive:

   * Score
   * Feedback
   * Missing concepts
10. Continue learning while tracking your overall progress.

---

# 🧠 AI Features

### Retrieval-Augmented Generation (RAG)

The tutor retrieves the most relevant sections from uploaded documents before generating explanations, reducing hallucinations and grounding responses in the student's own material.

### Structured Output

Pydantic schemas enforce consistent JSON outputs for:

* Topic explanations
* Quiz questions
* Answer evaluations

### Personalized Learning

The tutor remembers:

* Previously covered topics
* Conversation history
* Quiz scores

This enables a more continuous and personalized learning experience.

---

# 📈 Results

The project successfully demonstrates:

* AI-powered personalized tutoring
* Document-based question answering
* Retrieval-Augmented Generation (RAG)
* Automatic quiz generation
* Intelligent answer grading
* Structured LLM outputs
* Interactive educational interface
* Progress tracking for learners

---

# 🔮 Future Improvements

* Support additional document formats such as DOCX and PPTX.
* Add user authentication and persistent learning history.
* Save progress in a database.
* Generate flashcards automatically.
* Support multilingual tutoring.
* Add spaced repetition for revision.
* Enable voice interaction.
* Export quizzes as PDF.
* Add analytics dashboard for learning performance.
* Improve retrieval with hybrid search techniques.

---

# 📂 Project Structure

```text
.
├── app.py                 # Streamlit frontend
├── tutor_backend.py       # AI tutor backend
├── output_schemas.py      # Pydantic output models
├── README.md
└── requirements.txt
```

---

# 📚 About the Challenge

This project was developed as part of the **Tips Hindawi Challenge (June–July 2026)** organized by **Edrak for AI**.

The challenge encourages participants to build practical AI applications using modern Large Language Model (LLM) technologies and publish them as professional GitHub portfolio projects.

Learn more:

* https://www.tipshindawi.com/
* https://edrak4ai.com/

---

# 📄 License

This project is shared for educational and portfolio purposes.
