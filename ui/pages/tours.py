"""Tours: the owner schedules them; guides and drivers read them."""
from workpeg.ui import (
    App, State, Padding, Column, Row, Spacer, Text, Button, Table,
    TableHeader, TableRow, TableCell, Modal, Form, Field, TextInput,
    DateInput, TimeInput, on_table_change, set_title, store, toast, user,
    workpeg, required, email, min_value,
)

from components import EmptyState, ErrorState, LoadingState, PageHeader

TABLE_NAMESPACE = "tours"
LIMIT = 500


class ToursPage(App):
    table = State("")
    rows = State([])
    shown = State([])
    mine = State(False)
    loading = State(True)
    error = State("")
    busy = State(False)
    adding = State(False)
    title = State("")
    day = State(None)
    start = State(None)
    place = State("")
    price = State("")
    capacity = State("")
    guide = State("")
    driver = State("")

    async def on_mount(self):
        store.page_title = "Tours"
        set_title("Tours")
        on_table_change(self.changed)
        await self.load()

    async def changed(self, event):
        await self.load()

    async def load(self):
        try:
            if self.table == "":
                tables = await workpeg.get_tables(TABLE_NAMESPACE)
                self.table = tables[0]["uuid"] if len(tables) > 0 else ""
            if self.table != "":
                self.rows = await workpeg.get_rows(self.table, limit=LIMIT)
                self.apply_filter()
            self.error = ""
        except Exception as e:
            self.error = e.message
        self.loading = False

    def apply_filter(self):
        me = user.email.lower()
        self.shown = [r for r in self.rows
                      if not self.mine
                      or r["data"].get("guide", "").lower() == me
                      or r["data"].get("driver", "").lower() == me]

    def toggle_mine(self):
        self.mine = not self.mine
        self.apply_filter()

    async def set_up(self):
        if self.busy:
            return
        self.busy = True
        try:
            made = await workpeg.create_table({
                "name": "Tours",
                "namespace": TABLE_NAMESPACE,
                "permission": "740",
                "columns": [
                    {"id": "title", "name": "Tour", "type": "text", "position": 1000, "required": True},
                    {"id": "date", "name": "Date", "type": "text", "position": 2000},
                    {"id": "time", "name": "Time", "type": "text", "position": 3000},
                    {"id": "place", "name": "Meeting point", "type": "text", "position": 4000},
                    {"id": "price", "name": "Price", "type": "number", "position": 5000},
                    {"id": "capacity", "name": "Seats", "type": "number", "position": 6000},
                    {"id": "guide", "name": "Guide", "type": "text", "position": 7000},
                    {"id": "driver", "name": "Driver", "type": "text", "position": 8000},
                ],
            })
            self.table = made["uuid"]
        except Exception as e:
            toast(e.message, kind="danger")
        self.busy = False
        await self.load()

    def open_add(self):
        self.adding = True

    def close_add(self):
        self.adding = False

    def set_title_text(self, value):
        self.title = value

    def set_day(self, value):
        self.day = value

    def set_start(self, value):
        self.start = value

    def set_place(self, value):
        self.place = value

    def set_price(self, value):
        self.price = value

    def set_capacity(self, value):
        self.capacity = value

    def set_guide(self, value):
        self.guide = value

    def set_driver(self, value):
        self.driver = value

    async def save(self, values):
        if self.busy or self.table == "":
            return
        if not self.day or not self.start:
            toast("Choose a date and a time", kind="danger")
            return
        self.busy = True
        try:
            rows = await workpeg.get_rows(self.table, limit=LIMIT)
            guide = values["guide"].strip().lower()
            driver = values["driver"].strip().lower()
            clash = any(r["data"].get("date", "") == self.day
                        and (r["data"].get("guide", "") == guide
                             or r["data"].get("driver", "") == driver)
                        for r in rows)
            if clash:
                toast("That guide or driver already has a tour that day", kind="danger")
            else:
                top = rows[0]["position"] if len(rows) > 0 else 0
                await workpeg.add_row(self.table, {
                    "data": {"title": values["title"], "date": self.day,
                             "time": self.start, "place": values["place"],
                             "price": int(values["price"]),
                             "capacity": int(values["capacity"]),
                             "guide": guide, "driver": driver},
                    "position": top + 1000,
                })
                self.adding = False
                self.title = ""
                toast("Tour added", kind="success")
                await self.load()
        except Exception as e:
            toast(e.message, kind="danger")
        self.busy = False

    def build(self):
        return Padding(
            Column(
                PageHeader(
                    "Tours", "Schedule, guide and driver for each trip.",
                    Button("New tour", icon="plus", on_click=self.open_add,
                           visible=self.table != ""),
                ),
                self.body(),
                Modal(self.add_form(), open=self.adding,
                      on_close=self.close_add, title="New tour"),
                gap=24,
            ),
            all=24,
        )

    def body(self):
        if self.loading:
            return LoadingState("Loading tours...")
        elif self.error != "":
            return ErrorState(self.error, Button("Try again", variant="outline-gray", on_click=self.load))
        elif self.table == "":
            return EmptyState("calendar", "No tour list here yet",
                              "It is not set up, or you cannot see it.",
                              Button("Set up tours", on_click=self.set_up))
        else:
            return Column(
                Row(Button("Show all or only mine", variant="outline-gray", on_click=self.toggle_mine)),
                Table(
                    TableHeader(
                        TableCell(title="Tour"), TableCell(title="When"),
                        TableCell(title="Meet at"), TableCell(title="Seats"),
                        TableCell(title="Guide"), TableCell(title="Driver"),
                    ),
                    *[TableRow(
                        TableCell(Text(r["data"]["title"], weight="medium")),
                        TableCell(Text(f"{r['data'].get('date', '')} {r['data'].get('time', '')}")),
                        TableCell(Text(r["data"].get("place", ""))),
                        TableCell(Text(f"{r['data'].get('capacity', '')}")),
                        TableCell(Text(r["data"].get("guide", ""))),
                        TableCell(Text(r["data"].get("driver", ""))),
                    ) for r in self.shown],
                    search="Search tours",
                    sortable=True,
                ),
                gap=16,
            )

    def add_form(self):
        return Form(
            Field("title", TextInput(value=self.title, on_change=self.set_title_text),
                  label="Tour name", validators=[required]),
            DateInput(value=self.day, on_change=self.set_day, label="Date"),
            TimeInput(value=self.start, on_change=self.set_start, label="Start time"),
            Field("place", TextInput(value=self.place, on_change=self.set_place),
                  label="Meeting point", validators=[required]),
            Field("price", TextInput(value=self.price, on_change=self.set_price, type="number"),
                  label="Price", validators=[required, min_value(0)]),
            Field("capacity", TextInput(value=self.capacity, on_change=self.set_capacity, type="number"),
                  label="Seats", validators=[required, min_value(1)]),
            Field("guide", TextInput(value=self.guide, on_change=self.set_guide, type="email"),
                  label="Guide email", validators=[required, email]),
            Field("driver", TextInput(value=self.driver, on_change=self.set_driver, type="email"),
                  label="Driver email", validators=[required, email]),
            Row(Spacer(),
                Button("Cancel", variant="outline-gray", on_click=self.close_add),
                Button("Save tour", kind="submit"),
                gap=8),
            on_submit=self.save,
        )
