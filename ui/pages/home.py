"""Tour operations dashboard: links to the MVP's working modules."""
from workpeg.ui import (
    App, Padding, Column, Row, Container, Expanded, Text, Button, Icon,
    biz_url, navigate, set_title, store,
)


class HomePage(App):
    def on_mount(self):
        store.page_title = "Overview"
        set_title("Tour operations overview")

    def open_tours(self):
        navigate(biz_url("/tours"))

    def open_bookings(self):
        navigate(biz_url("/bookings"))

    def open_schedule(self):
        navigate(biz_url("/schedule"))

    def module(self, icon, title, detail, label, action):
        return Container(
            Row(
                Icon(icon, size=24),
                Expanded(Column(Text(title, weight="semibold"),
                               Text(detail, variant="muted"), gap=4)),
                Button(label, variant="outline-gray", icon="arrow-right",
                       icon_position="right", on_click=action),
                align="center", gap=16,
            ),
            variant="card", padding=24,
        )

    def build(self):
        return Padding(
            Column(
                Column(
                    Text(f"Welcome to {store.business}", variant="heading"),
                    Text("Manage tours, ticket bookings and the daily dispatch schedule.",
                         variant="muted"),
                    gap=4,
                ),
                self.module("calendar", "Tours", "Create tours and assign a guide and driver.",
                            "Manage tours", self.open_tours),
                self.module("ticket", "Bookings", "Record ticket reservations and track payment status.",
                            "Manage bookings", self.open_bookings),
                self.module("users", "Team schedule", "See tours assigned to guides and drivers.",
                            "View schedule", self.open_schedule),
                Container(
                    Column(
                        Text("MVP scope note", weight="semibold"),
                        Text("This Workpeg peg is the staff operations workspace. Public visitor checkout and live payment processing need a public booking entry point and a payment-provider integration; they are specified in PROJECT_SPEC.md but are not represented as completed features.",
                             variant="muted"),
                        gap=8,
                    ),
                    variant="card", padding=24,
                ),
                gap=16,
            ),
            all=24,
        )
