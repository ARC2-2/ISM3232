# my_main.py
# Author: Aaron

from my_assistant import AppointmentAssistant
from my_queue import BookingQueue
from my_tool import AppointmentBook
from my_toolbox import AppointmentToolbox
from ollama_model import OllamaModel

MODEL_NAME = "granite4.1:3b"

WEEKLY_SCHEDULE = {
    "monday": "9:00 AM, 11:30 AM, 3:00 PM",
    "tuesday": "10:00 AM, 2:00 PM",
    "wednesday": "1:00 PM, 4:00 PM",
    "thursday": "9:30 AM, 11:00 AM",
    "friday": "none",
}

INSTRUCTIONS = """You are Robin, a helpful scheduling assistant for Bayside Wellness Clinic.
Answer in one short sentence.
If the client only says hello, greet them and ask how you can help.
The clinic is located at 100 Ocean Drive, Suite 200.
We offer acupuncture, massage therapy, and nutritional counseling.
To request a booking you need the day, the time, and the client's full name.
Only state facts that appear in these instructions or in tool results.
If you do not know, say you do not know and offer to pass the client to the front desk."""

appointment_book = AppointmentBook(WEEKLY_SCHEDULE)
booking_queue = BookingQueue(appointment_book)
tools = AppointmentToolbox(appointment_book, booking_queue)
model = OllamaModel(MODEL_NAME)
assistant = AppointmentAssistant("Robin", INSTRUCTIONS, tools, model)

print("Type a message, or type quit to stop.")
user_message = input("You: ")
while user_message != "quit":
    print(f"{assistant.name}: {assistant.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(assistant.history)}")

print("Front desk review")
for request in booking_queue.waiting():
    number = request["number"]
    print(f"Request {number}: {request['client']}, {request['day']} {request['time']}")
    answer = input("Approve? yes or no: ")
    if answer == "yes":
        print(booking_queue.approve(number))
    else:
        print(booking_queue.reject(number))

print(f"Bookings: {len(appointment_book.bookings)}")
