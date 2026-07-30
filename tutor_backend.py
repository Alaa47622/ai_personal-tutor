"""
AI Personal Tutor - Backend
100% free & local: Ollama (LLM) + HuggingFace sentence-transformers (embeddings) + Chroma (vector store)
RAG (Chroma vectorstore) + Memory (conversation buffer) + Output Parser (Pydantic)

Core class: PersonalTutor
- load_document(): ingest a book/chapter (PDF or TXT) into a vector store
- explain_topic(): retrieve relevant context, ask the LLM to explain + quiz, in structured form
- evaluate_answer(): grade a student's answer to a quiz question, in structured form
- memory: keeps track of the conversation and running quiz scores

Requires Ollama running locally (https://ollama.com) with a tool-calling-capable
model pulled, e.g.:
    ollama pull llama3.1
"""

import os
import tempfile

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate

from output_schemas import TopicExplanation, AnswerEvaluation


def _invoke_with_retry(chain, inputs, attempts=2):
    last_err = None
    for _ in range(attempts):
        try:
            return chain.invoke(inputs)
        except Exception as e:
            last_err = e
    raise last_err


class PersonalTutor:
    def __init__(self, model: str = "llama-3.1-8b-instant", api_key: str = None):
        self.llm = ChatGroq(model=model, temperature=0.3, api_key=api_key)

        # Local, free embedding model (downloads once, then cached on disk)
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

        self.vectorstore = None

        # Memory: keeps chat history so the tutor has context across turns
        self.chat_history: list[str] = []

        # Simple in-memory tracking of quiz performance
        self.student_scores: list[int] = []
        self.topics_covered: list[str] = []

    # ------------------------------------------------------------------ #
    # RAG: ingestion
    # ------------------------------------------------------------------ #
    def load_document(self, uploaded_file) -> int:
        """
        Accepts a Streamlit UploadedFile, writes it to a temp path, loads it,
        chunks it, and builds/refreshes the vector store.
        Returns the number of chunks indexed.
        """
        suffix = ".pdf" if uploaded_file.name.lower().endswith(".pdf") else ".txt"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name

        try:
            if suffix == ".pdf":
                loader = PyPDFLoader(tmp_path)
            else:
                loader = TextLoader(tmp_path, encoding="utf-8")
            docs = loader.load()
        finally:
            os.unlink(tmp_path)

        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=80)
        chunks = splitter.split_documents(docs)

        # Fresh collection per upload so old material doesn't bleed in
        self.vectorstore = Chroma.from_documents(chunks, self.embeddings)
        return len(chunks)

    def _retrieve_context(self, query: str, k: int = 2) -> str:
        if not self.vectorstore:
            return ""
        docs = self.vectorstore.similarity_search(query, k=k)
        return "\n\n".join(d.page_content for d in docs)

    # ------------------------------------------------------------------ #
    # Chain 1: Explain a topic + generate a quiz
    # ------------------------------------------------------------------ #
    def explain_topic(self, topic: str) -> TopicExplanation:
        context = self._retrieve_context(topic)

        structured_llm = self.llm.with_structured_output(TopicExplanation, method="json_mode")
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a friendly, patient personal tutor. Use ONLY the provided "
                    "context from the student's book/notes to explain the topic. If the "
                    "context is empty or irrelevant, explain using general knowledge but "
                    "say so. Always produce: a clear explanation, one concrete example, "
                    "and 2-3 quiz questions (mix of multiple choice and open-ended) to "
                    "test understanding.\n\n"
                    "Respond with ONLY a JSON object with these exact fields: topic (string), "
                    "explanation (string), example (string), quiz (array of objects, each "
                    "with question (string), options (array of strings, [] if open-ended), "
                    "correct_answer (string)).",
                ),
                (
                    "human",
                    "Context from the material:\n{context}\n\n"
                    "Topic to explain: {topic}\n\n"
                    "Prior conversation (for continuity, ignore if empty):\n{history}",
                ),
            ]
        )

        history = self.chat_history[-6:]  # last few turns for context
        chain = prompt | structured_llm
        result: TopicExplanation = _invoke_with_retry(
            chain, {"context": context, "topic": topic, "history": "\n".join(history)}
        )

        self.chat_history.append(f"Explained '{topic}': {result.explanation[:200]}...")
        self.topics_covered.append(topic)
        return result

    # ------------------------------------------------------------------ #
    # Chain 2: Evaluate a student's answer
    # ------------------------------------------------------------------ #
    def evaluate_answer(
        self, question: str, correct_answer: str, student_answer: str, topic: str = ""
    ) -> AnswerEvaluation:
        context = self._retrieve_context(topic or question)

        structured_llm = self.llm.with_structured_output(AnswerEvaluation, method="json_mode")
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are grading a student's quiz answer. Be fair, specific, and "
                    "encouraging. Score from 0 (wrong/blank) to 10 (perfect). List any "
                    "key points the answer missed as a JSON array of strings (empty array "
                    "if none). Judge correctness against the reference answer and "
                    "supporting context, not just exact wording.\n\n"
                    "Respond with ONLY a JSON object with these exact fields: "
                    "question (string), student_answer (string), is_correct (true or false, "
                    "boolean not string), score (integer 0-10), feedback (string), "
                    "missing_points (array of strings, use [] if none).",
                ),
                (
                    "human",
                    "Question: {question}\n"
                    "Reference/expected answer: {correct_answer}\n"
                    "Supporting context: {context}\n"
                    "Student's answer: {student_answer}",
                ),
            ]
        )

        chain = prompt | structured_llm
        result: AnswerEvaluation = _invoke_with_retry(
            chain,
            {
                "question": question,
                "correct_answer": correct_answer,
                "context": context,
                "student_answer": student_answer,
            },
        )

        self.student_scores.append(result.score)
        self.chat_history.append(f"Answered: {question} -> {student_answer} | Score {result.score}/10")
        return result

    # ------------------------------------------------------------------ #
    # Stats
    # ------------------------------------------------------------------ #
    @property
    def average_score(self) -> float:
        if not self.student_scores:
            return 0.0
        return round(sum(self.student_scores) / len(self.student_scores), 1)