import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from chama_faq_bot import (
    build_system_prompt,
    load_knowledge,
    offline_reply,
    openai_reply,
    trim_history,
)


@pytest.fixture
def knowledge():
    return load_knowledge()


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("When is the meeting?", "last saturday"),
        ("How much is my monthly contribution?", "kes 2,000"),
        ("What fine applies if I am late?", "kes 200"),
        ("Can I get a loan?", "six months"),
        ("How do I join the chama?", "kes 500"),
        ("What is my savings balance?", "treasurer"),
        ("Who keeps the minutes?", "treasurer"),
        ("What is on the meeting agenda?", "attendance"),
    ],
)
def test_eight_question_types(knowledge, question, expected):
    answer = offline_reply(question, knowledge).lower()
    assert expected in answer


def test_unknown_question_is_escalated(knowledge):
    assert "secretary" in offline_reply("What is our investment policy?", knowledge).lower()


def test_legal_question_is_not_answered_as_legal_advice(knowledge):
    assert "legal" in offline_reply("What does the law say about this dispute?", knowledge).lower()


def test_trim_history_keeps_latest_ten_messages():
    messages = [{"role": "user", "content": str(index)} for index in range(13)]
    trim_history(messages)
    assert len(messages) == 10
    assert messages[0]["content"] == "3"


def test_openai_reply_sends_system_prompt_and_history(knowledge):
    conversation = [{"role": "user", "content": "When is the meeting?"}]
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="The meeting is on the last Saturday."))]
    )
    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=MagicMock())))
    client.chat.completions.create.return_value = response

    with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}), patch(
        "openai.OpenAI", return_value=client
    ) as openai_client, patch("dotenv.load_dotenv"):
        reply = openai_reply(conversation, knowledge)

    assert reply == "The meeting is on the last Saturday."
    openai_client.assert_called_once_with(api_key="test-key")
    client.chat.completions.create.assert_called_once_with(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": build_system_prompt(knowledge)}, *conversation],
        timeout=30,
    )


def test_missing_api_key_returns_actionable_error(knowledge):
    with patch.dict("os.environ", {}, clear=True), patch("dotenv.load_dotenv"):
        with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
            openai_reply([{"role": "user", "content": "Hello"}], knowledge)


def test_knowledge_file_is_valid_json():
    path = Path(__file__).with_name("knowledge_base.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["chama_name"]
