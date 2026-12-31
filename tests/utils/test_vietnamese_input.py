"""Vietnamese input is read by the same rules that read Chinese and English."""

from __future__ import annotations

import unicodedata

import pytest

from deeptutor.capabilities.partner_authoring.binding import partner_authoring_trigger
from deeptutor.capabilities.setup.binding import message_signals_setup
from deeptutor.core.context import UnifiedContext
from deeptutor.learning.pending import is_readable_choice_answer, resolve_choice_submission
from deeptutor.runtime.capability_routing import route_explicit_quiz_request
from deeptutor.services.practice.answers import check_answer
from deeptutor.services.practice.importing import normalize_question, preview
from deeptutor.tools.ask_user import build_ask_user_payload
from deeptutor.tools.research_tools import scientific_context
from deeptutor.utils.vietnamese import unaccented


def _spellings(text: str) -> list[str]:
    return [text, unicodedata.normalize("NFD", text), unaccented(text), text.upper()]


def _quiz(text: str) -> bool:
    return route_explicit_quiz_request(text, "chat", enabled=True) is not None


def _partner(text: str) -> bool:
    return partner_authoring_trigger(UnifiedContext(user_message=text)) is not None


@pytest.mark.parametrize(
    "matcher, text",
    [
        (_quiz, "Tạo 5 câu hỏi trắc nghiệm về quang hợp"),
        (_quiz, "Soạn giúp tôi đề kiểm tra chương 2"),
        (_quiz, "Ra đề thi toán lớp 10"),
        (_partner, "Tạo cho tôi một gia sư toán"),
        (_partner, "Mình muốn một bạn đồng hành"),
        (_partner, "Thiết kế một người hướng dẫn mới"),
        (message_signals_setup, "Đổi giao diện sang tối"),
        (message_signals_setup, "Chuyển mô hình chat khác"),
        (message_signals_setup, "Giúp tôi cấu hình"),
        (scientific_context, "Viết tổng quan tài liệu về RAG"),
        (scientific_context, "Tìm bài báo khoa học về LLM"),
    ],
)
def test_requests_are_recognised_however_they_are_typed(matcher, text):
    for spelling in _spellings(text):
        assert matcher(spelling), spelling


@pytest.mark.parametrize(
    "matcher, text",
    [
        (_quiz, "Đề thi này khó quá"),
        (_quiz, "Ngoài ra đề thi năm ngoái thế nào?"),
        (_quiz, "Ôn tập giúp mình trước kỳ kiểm tra"),
        (_partner, "Đừng tạo một gia sư"),
        (_partner, "Tôi không muốn một trợ giảng"),
        (_partner, "Làm sao để tạo một gia sư?"),
        (_partner, "Tạo báo cáo về gia sư"),
        (_partner, "Can 1 tutor handle two students?"),
        (_partner, "Help them tutors"),
        (message_signals_setup, "Đổi chủ đề đi"),
        (message_signals_setup, "Cài đặt ngôn ngữ lập trình Python"),
        (message_signals_setup, "Find the DOI for this language paper"),
        (message_signals_setup, "The bat changed its language"),
        (scientific_context, "Đọc bài báo sáng nay"),
    ],
)
def test_lookalikes_are_left_alone(matcher, text):
    assert not matcher(text)


@pytest.mark.parametrize("answer, expected", [("Đúng", True), ("sai", False)])
def test_true_false_answers(answer, expected):
    entry = {"question_type": "true_false", "correct_answer": "true"}
    for spelling in (answer, unicodedata.normalize("NFD", answer)):
        assert check_answer(entry, spelling) is expected


def test_unaccented_true_false_answers_are_not_guessed():
    entry = {"question_type": "true_false", "correct_answer": "true"}
    assert check_answer(entry, "dung") is not True


OPTIONS = {"A": "Hà Nội", "B": "Huế", "C": "Đà Nẵng", "D": "Cần Thơ"}


@pytest.mark.parametrize(
    "answer",
    ["chọn C", "Đáp án là C", "mình chọn C nha bạn", "chon C", "tôi nghĩ là C", "đà nẵng"],
)
def test_choice_answers(answer):
    assert resolve_choice_submission(answer, OPTIONS) == "C"
    assert is_readable_choice_answer(answer, OPTIONS)


@pytest.mark.parametrize(
    "answer", ["Tại sao chọn B vậy", "Giải thích đáp án B", "chọn B được không"]
)
def test_questions_about_an_option_are_not_answers(answer):
    assert not is_readable_choice_answer(answer, OPTIONS)


def test_spreadsheet_with_vietnamese_headings():
    data = (
        "Câu hỏi,Loại câu hỏi,Lựa chọn A,Lựa chọn B,Đáp án,Giải thích,Độ khó\n"
        "1+1=?,Trắc nghiệm,1,2,B,Cộng,Dễ\n"
        "Trái đất tròn,Đúng sai,,,Đúng,,\n"
    )
    for encoded in (data, unicodedata.normalize("NFD", data)):
        result = preview(encoded.encode("utf-8"), "quiz.csv")
        assert not result["errors"]
        assert [q["correct_answer"] for q in result["questions"]] == ["B", "T"]


def test_false_answer_on_import():
    row = {"question": "q", "question_type": "đúng/sai", "đáp án đúng": "Sai"}
    row["correct_answer"] = row.pop("đáp án đúng")
    assert normalize_question(row)["correct_answer"] == "F"


def test_model_supplied_other_option_is_dropped():
    payload, error = build_ask_user_payload(question="Chọn", options=["Toán", "Khác"])
    assert error is None
    assert [o.label for o in payload.questions[0].options] == ["Toán"]
