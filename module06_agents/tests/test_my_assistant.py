from fake_model import FakeModel
from keyword_model import KeywordModel
from my_assistant import AppointmentAssistant
from my_queue import BookingQueue
from my_tool import AppointmentBook
from my_toolbox import AppointmentToolbox


class SilentModel:
    """A model that never has an answer."""

    def decide(self, instructions, history, tools):
        return None


def make_helper(model):
    """Build a fresh helper with its own tools and the model it is given."""
    schedule = {
        "monday": "9:00 AM, 1:00 PM",
        "wednesday": "11:00 AM",
        "friday": "none",
    }
    book = AppointmentBook(schedule)
    queue = BookingQueue(book)
    tools = AppointmentToolbox(book, queue)
    return AppointmentAssistant("Robin", "Be clear and polite.", tools, model)


def booking(day, time, client):
    """Build the decision a model returns when it wants to request a booking."""
    return {
        "tool": "request_booking",
        "arguments": {"day": day, "time": time, "client": client},
    }


def test_model_can_ask_for_open_slots():
    model = FakeModel(
        [
            {"tool": "check_open_slots", "arguments": {"day": "Monday"}},
            {"text": "Monday has 9:00 AM and 1:00 PM."},
        ]
    )
    helper = make_helper(model)
    helper.respond("When can I come in on Monday?")
    assert "Open slots for Monday" in helper.history[1]["content"]


def test_booking_waits_for_the_front_desk():
    model = FakeModel([booking("monday", "9:00 AM", "Dana Cruz"), {"text": "Sent."}])
    helper = make_helper(model)
    helper.respond("Please book Monday at 9:00 AM for Dana Cruz")
    assert len(helper.tools.booking_queue.waiting()) == 1
    assert helper.tools.booking_queue.waiting()[0]["status"] == "waiting"
    assert helper.tools.appointment_book.bookings == []


def test_made_up_name_is_refused():
    model = FakeModel(
        [booking("monday", "9:00 AM", "Jane Doe"), {"text": "What is your name?"}]
    )
    helper = make_helper(model)
    helper.respond("Please book Monday at 9:00 AM")
    assert "has not given that name" in helper.history[1]["content"]
    assert helper.tools.booking_queue.waiting() == []


def test_made_up_time_is_refused():
    model = FakeModel(
        [booking("monday", "9:00 AM", "Dana Cruz"), {"text": "What time?"}]
    )
    helper = make_helper(model)
    helper.respond("Please book Monday for Dana Cruz")
    assert "has not given that time" in helper.history[1]["content"]
    assert helper.tools.booking_queue.waiting() == []


def test_approval_records_the_booking_once():
    book = AppointmentBook({"monday": "9:00 AM, 1:00 PM"})
    queue = BookingQueue(book)
    queue.request_booking("monday", "9:00 AM", "Dana Cruz")
    assert queue.approve(1) == "Request 1 approved."
    assert len(book.bookings) == 1
    assert book.bookings[0]["client"] == "Dana Cruz"
    assert queue.approve(1) == "Request 1 is already approved."
    assert len(book.bookings) == 1


def test_reject_leaves_booking_unrecorded():
    book = AppointmentBook({"monday": "9:00 AM, 1:00 PM"})
    queue = BookingQueue(book)
    queue.request_booking("monday", "9:00 AM", "Dana Cruz")
    assert queue.reject(1) == "Request 1 rejected."
    assert queue.approve(1) == "Request 1 is already rejected."
    assert len(book.bookings) == 0


def test_approve_nonexistent_request():
    book = AppointmentBook({"monday": "9:00 AM"})
    queue = BookingQueue(book)
    assert queue.approve(99) == "There is no request 99."


def test_cancellation_goes_to_the_front_desk():
    helper = make_helper(FakeModel([]))
    reply = helper.respond("Please cancel my appointment")
    assert "front desk" in reply
    assert len(helper.history) == 2


def test_reschedule_goes_to_the_front_desk():
    helper = make_helper(FakeModel([]))
    reply = helper.respond("Can I reschedule my appointment?")
    assert "front desk" in reply


def test_unknown_tool_is_refused():
    model = FakeModel(
        [
            {"tool": "delete_appointment", "arguments": {"id": 1}},
            {"text": "Cannot do that."},
        ]
    )
    helper = make_helper(model)
    helper.respond("Delete slot 1")
    assert "There is no tool named delete_appointment" in helper.history[1]["content"]


def test_safe_reply_when_model_has_no_answer():
    helper = make_helper(SilentModel())
    assert "try again" in helper.respond("hello")


def test_loop_stops_after_three_tool_rounds():
    request = {"tool": "check_open_slots", "arguments": {"day": "monday"}}
    helper = make_helper(FakeModel([request, request, request]))
    reply = helper.respond("What times on Monday?")
    assert "front desk" in reply
    assert len(helper.history) == 5


def test_keyword_model_greeting():
    helper = make_helper(KeywordModel())
    assert helper.respond("hello") == "Hello! How can I help you today?"
