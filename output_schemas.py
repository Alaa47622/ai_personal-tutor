"""
Pydantic schemas used to force structured (parseable) output from the LLM.
These map directly to the "Output Parser" layer of the AI Personal Tutor project.
"""

from typing import List
from pydantic import BaseModel, Field


class QuizQuestion(BaseModel):
    question: str = Field(description="The quiz question text")
    options: List[str] = Field(
        default_factory=list,
        description="Multiple choice options, if applicable. Empty for open-ended questions.",
    )
    correct_answer: str = Field(description="The correct answer to the question")


class TopicExplanation(BaseModel):
    topic: str = Field(description="The topic being explained")
    explanation: str = Field(description="A clear, student-friendly explanation of the topic")
    example: str = Field(description="A concrete example illustrating the topic")
    quiz: List[QuizQuestion] = Field(description="2-3 quiz questions to test understanding")


class AnswerEvaluation(BaseModel):
    question: str = Field(description="The question that was asked")
    student_answer: str = Field(description="The answer the student gave")
    is_correct: bool = Field(description="Whether the answer is substantially correct")
    score: int = Field(description="Score from 0 (wrong) to 10 (perfect)", ge=0, le=10)
    feedback: str = Field(description="Constructive, encouraging feedback for the student")
    missing_points: List[str] = Field(
        default_factory=list,
        description="Key points the student's answer missed, if any",
    )