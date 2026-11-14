# my_tool.py
# Author: Aaron


class AppointmentBook:
    """A tool that manages and checks open appointment slots by weekday."""

    def __init__(self, schedule):
        """Initialize the appointment book with schedule and empty bookings list."""
        self.schedule = schedule
        self.bookings = []

    def find_day(self, text):
        """Scan text for a mentioned day of the week and return it, or None."""
        text_lower = text.lower()
        for day in self.schedule:
            if day.lower() in text_lower:
                return day
        return None

    def get_open_slots(self, day):
        """Return open time slots for a given day, or None if not listed."""
        return self.schedule.get(day)

    def times_for(self, day):
        """Return the open times for one day, or None if the day is unknown."""
        return self.schedule.get(day)

    def check_open_slots(self, day):
        """Look up the open appointment times on one day.

        Args:
            day: The day of the week, like Monday.
        """
        found = self.find_day(day)
        if found is None:
            return (
                "That day was not found. We offer appointments Monday through Friday."
            )
        slots = self.get_open_slots(found)
        if not slots or slots == "none":
            return f"There are no open appointment slots on {found.capitalize()}."
        return f"Open slots for {found.capitalize()}: {slots}."

    def check_open_times(self, day):
        """Look up the open appointment times on one day.

        Args:
            day: The day of the week, like Monday.
        """
        return self.check_open_slots(day)

    def add_booking(self, day, time, client):
        """Record one booking. Only an approval calls this."""
        self.bookings.append({"day": day, "time": time, "client": client})
