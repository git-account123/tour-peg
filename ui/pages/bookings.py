"""Ticket sales: record visitors, show seats left, mark payment."""
from workpeg.ui import (
    App, State, Padding, Column, Row, Spacer, Text, Button, Table,
    TableHeader, TableRow, TableCell, Modal, Form, Field, TextInput, Select,
    on_table_change, set_title, store, toast, workpeg, required, min_value,
)

from components import EmptyState, ErrorState, LoadingState, PageHeader

LIMIT = 500


class BookingsPage(App):
    tours_table = State("")
    table = State("")
    tours = State([])
    rows = State([])
    options = State([])
    summary = State([])
    loading = State(True)
    error = State("")
    busy = State(False)
    adding = State(False)
    tour_id = State("")
    name = State("")
    phone = State("")
    seats = State("1")

    async def on_mount(self):
        store.page_title = "Bookings"
        set_title("Bookings")
        on_table_change(self.changed)
        await self.load()

    async def changed(self, event):
        await self.load()

    async def load(self):
        try:
            found = await workpeg.get_tables("tours")
            self.tours_table = found[0]["uuid"] if len(found) > 0 else ""
            made = await workpeg.get_tables("bookings")
            self.table = made[0]["uuid"] if len(made) > 0 else ""
            if self.tours_table != "" and self.table != "":
                self.tours = await workpeg.get_rows(self.tours_table, limit=LIMIT)
                self.rows = await workpeg.get_rows(self.table, limit=LIMIT)
                self.count_seats()
            self.error = ""
        except Exception as e:
            self.error = e.message
        self.loading = False

    def count_seats(self):
        options = []
        summary = []
        for t in self.tours:
            key = f"{t['id']}"
            sold = 0
            for b in self.rows:
                if b["data"].get("tour_id", "") == key:
                    sold += b["data"].get("seats", 0)
            label = f"{t['data']['title']}, {t['data'].get('date', '')}"
            left = t["data"].get("capacity", 0) - sold
            options.append({"value": key, "label": label})
            summary.append(f"{label}: {left} seats left")
        self.options = options
        self.summary = summary

    async def set_up(self):
        if self.busy:
            return
        self.busy = True
        try:
            await workpeg.create_table({
                "name": "Bookings",
                "namespace": "bookings",
                "permission": "740",
                "columns": [
                    {"id": "name", "name": "Visitor", "type": "text", "position": 1000, "required": True},
                    {"id": "phone", "name": "Phone", "type": "text", "position": 2000},
                    {"id": "tour_id", "name": "Tour ID", "type": "text", "position": 3000},
                    {"id": "tour", "name": "Tour", "type": "text", "position": 4000},
                    {"id": "seats", "name": "Seats", "type": "number", "position": 5000},
                    {"id": "paid", "name": "Paid", "type": "boolean", "position": 6000},
                ],
            })
        except Exception as e:
            toast(e.message, kind="danger")
        self.busy = False
        await self.load()

    def open_add(self):
        self.tour_id = ""
        self.name = ""
        self.phone = ""
        self.seats = "1"
        self.adding = True

    def close_add(self):
        self.adding = False

    def set_tour(self, value):
        self.tour_id = value

    def set_name(self, value):
        self.name = value

    def set_phone(self, value):
        self.phone = value

    def set_seats(self, value):
        self.seats = value

    async def save(self, values):
        if self.busy:
            return
        tour = next((t for t in self.tours if f"{t['id']}" == self.tour_id), None)
        if tour is None:
            toast("Choose a tour", kind="danger")
            return
        self.busy = True
        try:
            wanted = int(values["seats"])
            rows = await workpeg.get_rows(self.table, limit=LIMIT)
            sold = 0
            for b in rows:
                if b["data"].get("tour_id", "") == self.tour_id:
                    sold += b["data"].get("seats", 0)
            if sold + wanted > tour["data"].get("capacity", 0):
                toast("Not enough seats left", kind="danger")
            else:
                top = rows[0]["position"] if len(rows) > 0 else 0
                await workpeg.add_row(self.table, {
                    "data": {"name": values["name"], "phone": values["phone"],
                             "tour_id": self.tour_id,
                             "tour": f"{tour['data']['title']}, {tour['data'].get('date', '')}",
                             "seats": wanted, "paid": False},
                    "position": top + 1000,
                })
                self.adding = False
                toast("Booking saved", kind="success")
                await self.load()
        except Exception as e:
            toast(e.message, kind="danger")
        self.busy = False

    async def mark_paid(self, row):
        try:
            await workpeg.update_row(self.table, row["id"], {
                "data": {"name": row["data"]["name"], "phone": row["data"].get("phone", ""),
                         "tour_id": row["data"].get("tour_id", ""),
                         "tour": row["data"].get("tour", ""),
                         "seats": row["data"].get("seats", 0), "paid": True},
            })
            await self.load()
        except Exception as e:
            toast(e.message, kind="danger")

    def build(self):
        return Padding(
            Column(
                PageHeader(
                    "Bookings", "Tickets sold and seats left.",
                    Button("New booking", icon="plus", on_click=self.open_add,
                           visible=self.table != ""),
                ),
                self.body(),
                Modal(self.add_form(), open=self.adding,
                      on_close=self.close_add, title="New booking"),
                gap=24,
            ),
            all=24,
        )

    def body(self):
        if self.loading:
            return LoadingState("Loading bookings...")
        elif self.error != "":
            return ErrorState(self.error, Button("Try again", variant="outline-gray", on_click=self.load))
        elif self.tours_table == "":
            return Text("Set up the Tours page first, or ask the owner for access.")
        elif self.table == "":
            return EmptyState("users", "No booking list here yet",
                              "It is not set up, or you cannot see it.",
                              Button("Set up bookings", on_click=self.set_up))
        else:
            return Column(
                *[Text(line) for line in self.summary],
                Table(
                    TableHeader(
                        TableCell(title="Visitor"), TableCell(title="Phone"),
                        TableCell(title="Tour"), TableCell(title="Seats"),
                        TableCell(title="Payment"),
                    ),
                    *[TableRow(
                        TableCell(Text(r["data"]["name"], weight="medium")),
                        TableCell(Text(r["data"].get("phone", ""))),
                        TableCell(Text(r["data"].get("tour", ""))),
                        TableCell(Text(f"{r['data'].get('seats', 0)}")),
                        TableCell(
                            Column(
                                Text("Paid", visible=r["data"].get("paid", False)),
                                Button("Mark paid", variant="outline-gray", size="sm",
                                       visible=not r["data"].get("paid", False),
                                       on_click=lambda: self.mark_paid(r)),
                            ),
                        ),
                    ) for r in self.rows],
                    search="Search bookings",
                ),
                gap=16,
            )

    def add_form(self):
        return Form(
            Select(options=self.options, value=self.tour_id,
                   on_change=self.set_tour, label="Tour"),
            Field("name", TextInput(value=self.name, on_change=self.set_name),
                  label="Visitor name", validators=[required]),
            Field("phone", TextInput(value=self.phone, on_change=self.set_phone),
                  label="Phone", validators=[required]),
            Field("seats", TextInput(value=self.seats, on_change=self.set_seats, type="number"),
                  label="Seats", validators=[required, min_value(1)]),
            Row(Spacer(),
                Button("Cancel", variant="outline-gray", on_click=self.close_add),
                Button("Save booking", kind="submit"),
                gap=8),
            on_submit=self.save,
        )
