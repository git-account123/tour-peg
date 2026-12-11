"""My schedule: a guide's or driver's own tours, with team notes."""
from workpeg.ui import (
    App, State, Padding, Column, Row, Spacer, Container, Text, Button, Modal,
    Input, TextArea, on_table_change, set_title, store, toast, user, workpeg,
)

from components import EmptyState, ErrorState, LoadingState, PageHeader

LIMIT = 500


class SchedulePage(App):
    cards = State([])
    notes_table = State("")
    loading = State(True)
    error = State("")
    writing = State(False)
    busy = State(False)
    tour_id = State("")
    note = State("")

    async def on_mount(self):
        store.page_title = "My schedule"
        set_title("My schedule")
        on_table_change(self.changed)
        await self.load()

    async def changed(self, event):
        await self.load()

    async def load(self):
        try:
            tours = []
            bookings = []
            notes = []
            found = await workpeg.get_tables("tours")
            if len(found) > 0:
                tours = await workpeg.get_rows(found[0]["uuid"], limit=LIMIT)
            found = await workpeg.get_tables("bookings")
            if len(found) > 0:
                bookings = await workpeg.get_rows(found[0]["uuid"], limit=LIMIT)
            found = await workpeg.get_tables("tour_notes")
            self.notes_table = found[0]["uuid"] if len(found) > 0 else ""
            if self.notes_table != "":
                notes = await workpeg.get_rows(self.notes_table, limit=LIMIT)
            me = user.email.lower()
            cards = []
            for t in tours:
                key = f"{t['id']}"
                is_guide = t["data"].get("guide", "") == me
                if is_guide or t["data"].get("driver", "") == me:
                    heads = 0
                    guests = []
                    for b in bookings:
                        if b["data"].get("tour_id", "") == key:
                            heads += b["data"].get("seats", 0)
                            if is_guide:
                                guests.append(f"{b['data']['name']} ({b['data'].get('seats', 0)})")
                    cards.append({
                        "id": key,
                        "title": t["data"]["title"],
                        "when": f"{t['data'].get('date', '')} at {t['data'].get('time', '')}",
                        "place": f"Meet at {t['data'].get('place', '')}",
                        "heads": f"{heads} passengers",
                        "guests": guests,
                        "notes": [f"{n['data'].get('author', '')}: {n['data']['note']}"
                                  for n in notes if n["data"].get("tour_id", "") == key],
                    })
            self.cards = cards
            self.error = ""
        except Exception as e:
            self.error = e.message
        self.loading = False

    async def set_up(self):
        if self.busy:
            return
        self.busy = True
        try:
            await workpeg.create_table({
                "name": "Tour notes",
                "namespace": "tour_notes",
                "permission": "760",
                "columns": [
                    {"id": "note", "name": "Note", "type": "text", "position": 1000, "required": True},
                    {"id": "tour_id", "name": "Tour ID", "type": "text", "position": 2000},
                    {"id": "author", "name": "Author", "type": "text", "position": 3000},
                ],
            })
        except Exception as e:
            toast(e.message, kind="danger")
        self.busy = False
        await self.load()

    def open_note(self, tour_id):
        self.tour_id = tour_id
        self.note = ""
        self.writing = True

    def close_note(self):
        self.writing = False

    def set_note(self, value):
        self.note = value

    async def save(self):
        if self.busy or self.note.strip() == "":
            return
        self.busy = True
        try:
            rows = await workpeg.get_rows(self.notes_table, limit=1)
            top = rows[0]["position"] if len(rows) > 0 else 0
            await workpeg.add_row(self.notes_table, {
                "data": {"note": self.note.strip(), "tour_id": self.tour_id,
                         "author": user.name},
                "position": top + 1000,
            })
            self.writing = False
            await self.load()
        except Exception as e:
            toast(e.message, kind="danger")
        self.busy = False

    def build(self):
        return Padding(
            Column(
                PageHeader("My schedule", "Tours where you are the guide or driver.",
                           Button("Set up notes", on_click=self.set_up,
                                  visible=not self.loading and self.notes_table == "")),
                self.body(),
                Modal(
                    Column(
                        Input(TextArea(value=self.note, on_change=self.set_note, rows=4),
                              label="Note"),
                        Row(Spacer(),
                            Button("Cancel", variant="outline-gray", on_click=self.close_note),
                            Button("Save note", on_click=self.save),
                            gap=8),
                        gap=16,
                    ),
                    open=self.writing, on_close=self.close_note, title="Add a note",
                ),
                gap=24,
            ),
            all=24,
        )

    def body(self):
        if self.loading:
            return LoadingState("Loading your schedule...")
        elif self.error != "":
            return ErrorState(self.error, Button("Try again", variant="outline-gray", on_click=self.load))
        elif len(self.cards) == 0:
            return EmptyState("calendar", "No tours for you yet",
                              "Tours with your email as guide or driver show here.",
                              Button("Refresh", variant="outline-gray", on_click=self.load))
        else:
            return Column(
                *[Container(
                    Column(
                        Text(c["title"], weight="semibold"),
                        Text(c["when"]),
                        Text(c["place"]),
                        Text(c["heads"], variant="muted"),
                        Column(*[Text(g) for g in c["guests"]]),
                        Column(*[Text(n, variant="muted") for n in c["notes"]]),
                        Row(Button("Add note", variant="outline-gray", size="sm",
                                   visible=self.notes_table != "",
                                   on_click=lambda: self.open_note(c["id"]))),
                        gap=8,
                    ),
                    variant="card", padding=24,
                ) for c in self.cards],
                gap=16,
            )
