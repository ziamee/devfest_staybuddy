from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.genai import types
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.apps.app import EventsCompactionConfig
from google.adk.tools import load_memory
from google.adk.tools.tool_context import ToolContext
 
MODEL = "gemini-3.1-flash-lite"
 
# A tiny, made-up hotel list so the lab needs no booking API.
HOTELS = {
    "Tala Bay Resort": {"area": "Mactan", "rooms": {"sea-view king": 6500, "garden twin": 4800}},
    "Kalye Uno Hotel": {"area": "IT Park", "rooms": {"standard queen": 3200, "deluxe twin": 3900}},
    "Banwa Garden Inn": {"area": "Lahug", "rooms": {"standard twin": 2500, "family room": 4200}},
}
 
PREFERENCE_FIELDS = ("room_type", "budget", "special_requests")
 
 
def search_rooms(area: str, max_price: int, tool_context: ToolContext) -> dict:
    """Finds hotel rooms in Cebu.
 
    Args:
        area: "Mactan", "IT Park", "Lahug" or "any".
        max_price: The highest price per night in pesos.
    """
    rooms = [
        {"hotel": name, "area": h["area"], "room_type": room, "price_per_night": price}
        for name, h in HOTELS.items()
        for room, price in h["rooms"].items()
        if (area.lower() == "any" or h["area"].lower() == area.lower()) and price <= max_price
    ]
    tool_context.state["temp:last_search"] = rooms  # this turn only
    return {"status": "success", "rooms": rooms}
 
 
def save_preference(field: str, value: str, tool_context: ToolContext) -> dict:
    """Saves a guest preference that should apply to every future booking.
 
    Args:
        field: "room_type", "budget" or "special_requests".
        value: What to remember, for example "non-smoking, high floor".
    """
    if field not in PREFERENCE_FIELDS:
        return {"status": "error", "message": f"field must be one of {PREFERENCE_FIELDS}"}
    tool_context.state["user:" + field] = value  # this guest, every chat
    return {"status": "success", "saved": {field: value}}
 
 
def book_room(hotel: str, room_type: str, check_in: str, nights: int,
              tool_context: ToolContext) -> dict:
    """Books a room after the guest has confirmed every detail.
 
    Args:
        hotel: Hotel name exactly as returned by search_rooms.
        room_type: Room type exactly as returned by search_rooms.
        check_in: Check-in date, for example "2026-12-12".
        nights: Number of nights.
    """
    price = HOTELS.get(hotel, {}).get("rooms", {}).get(room_type)
    if price is None:
        return {"status": "error", "message": "Unknown hotel or room type. Search first."}
    booking = {
        "hotel": hotel, "room_type": room_type, "check_in": check_in,
        "nights": nights, "total": price * nights,
        "confirmation": f"CEB-{len(hotel) * 100 + nights * 7:04d}",
    }
    tool_context.state["booking"] = booking  # this chat only
    return {"status": "success", "booking": booking}
 
 
def load_policy(callback_context: CallbackContext) -> None:
    """Puts the hotel policy in app state, shared by every guest."""
    if "app:policy" not in callback_context.state:
        callback_context.state["app:policy"] = (
            "Check-in 2 PM, check-out 12 noon. "
            "Free cancellation up to 48 hours before check-in."
        )
 
 
async def save_to_memory(callback_context: CallbackContext) -> None:
    """Copies this chat into long-term memory after every turn."""
    await callback_context.add_session_to_memory()
 
 
root_agent = Agent(
    name="staybuddy",
    model=Gemini(
        model=MODEL,
        # Retry 503 "high demand" errors with growing waits (2s, 4s, 8s...).
        retry_options=types.HttpRetryOptions(initial_delay=2.0, attempts=6, max_delay=20.0),
    ),
    description="A hotel booking assistant for Cebu that remembers its guests.",
    instruction="""You are StayBuddy, a friendly hotel booking assistant for Cebu.
 
Hotel policy (same for every guest): {app:policy?}
 
This guest's saved preferences:
- Room type: {user:room_type?}
- Budget per night: {user:budget?}
- Special requests: {user:special_requests?}
 
Booking made in this chat: {booking?}
 
Rules:
- When the guest states a lasting preference (room type, budget or special
  requests), call save_preference.
- Use the saved preferences when you search. Use search_rooms; never invent
  hotels or prices.
- Call book_room only after the guest confirms hotel, room, check-in date
  and number of nights.
- If the guest mentions an earlier stay or chat ("last time", "same as
  before", "where did I stay"), call load_memory first.
""",
    tools=[search_rooms, save_preference, book_room, load_memory],
    before_agent_callback=load_policy,
    after_agent_callback=save_to_memory,
)
 
app = App(
    name="staybuddy",
    root_agent=root_agent,
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=3,
        overlap_size=1,
    ),
)

