import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from concurrent.futures import ThreadPoolExecutor
from queue import Queue, Empty
from monitor import check, validate_url, load, save, export_csv

BG = "#f4f6fa"
PANEL = "#ffffff"
TEXT = "#17273d"
MUTED = "#66778d"
ACCENT = "#07866e"
BORDER = "#e1e7ef"
BLUE = "#3666d6"
RED = "#d3465e"


class App(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("PulsePort | API Health Monitor")
        self.geometry("1180x720")
        self.minsize(980, 690)
        self.configure(bg=BG)

        self.endpoints, self.history = load()
        self.latest = {r["url"]: r for r in self.history}

        self.queue = Queue()
        self.pool = ThreadPoolExecutor(max_workers=6)

        self.pending = 0
        self.auto = False
        self.job = None

        self.protocol("WM_DELETE_WINDOW", self.close)

        self.style()
        self.build()
        self.refresh()
        self.after(100, self.poll)

    def style(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL,
            fieldbackground=PANEL,
            foreground=TEXT,
            rowheight=28,
            font=("Segoe UI", 10),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#eef2f8",
            foreground=TEXT,
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "Treeview",
            background=[("selected", "#dce9ff")],
            foreground=[("selected", TEXT)]
        )

        style.configure("TCombobox", padding=5)

    def label(self, parent, text, size=11,
              color=TEXT, bg=BG, bold=False):

        return tk.Label(
            parent,
            text=text,
            fg=color,
            bg=bg,
            font=("Segoe UI", size,
                  "bold" if bold else "normal")
        )

    def button(self, parent, text, command, primary=False):

        base = ACCENT if primary else "#e8edf6"

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=base,
            fg="#ffffff" if primary else TEXT,
            activeforeground=TEXT,
            activebackground="#bef1e1",
            relief="flat",
            padx=15,
            pady=6,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            borderwidth=0
        )

        button.bind(
            "<Enter>",
            lambda _: button.config(
                bg="#05735f" if primary else "#dce5f1"
            ) if button["state"] != "disabled" else None
        )

        button.bind(
            "<Leave>",
            lambda _: button.config(bg=base)
        )

        return button

    def rounded(self, canvas, x1, y1, x2, y2,
                r, fill, tag=None):

        points = (
            x1+r, y1, x2-r, y1,
            x2, y1, x2, y1+r,
            x2, y2-r, x2, y2,
            x2-r, y2, x1+r, y2,
            x1, y2, x1, y2-r,
            x1, y1+r, x1, y1
        )

        return canvas.create_polygon(
            *points,
            fill=fill,
            outline="",
            smooth=True,
            tags=tag
        )

    def build(self):

        shell = tk.Frame(self, bg=BG)
        shell.pack(fill="both", expand=True)

        # FLOATING NAVIGATION

        topbar = tk.Frame(shell, bg=BG)
        topbar.pack(fill="x", padx=24, pady=(10, 0))

        brand = tk.Frame(topbar, bg=BG)
        brand.pack(side="left")

        logo = tk.Canvas(
            brand,
            width=34,
            height=34,
            bg=BG,
            highlightthickness=0
        )

        logo.pack(side="left", padx=(0, 6))

        logo.create_oval(
            1, 1, 33, 33,
            fill="#dff5ef",
            outline=""
        )

        logo.create_line(
            6, 17, 11, 17, 15, 8,
            20, 24, 24, 15, 29, 15,
            fill=ACCENT,
            width=2,
            joinstyle="round"
        )

        self.label(
            brand, "PulsePort", 17, TEXT, BG, True
        ).pack(side="left")

        dock = tk.Canvas(
            topbar,
            width=460,
            height=48,
            bg=BG,
            highlightthickness=0
        )

        dock.place(relx=0.5, rely=0.5, anchor="center")

        self.rounded(
            dock, 3, 5, 457, 47, 21, "#e0e6ee"
        )

        self.rounded(
            dock, 3, 1, 457, 43, 21, PANEL
        )

        self.nav = {}

        pages = (
            "Overview",
            "Endpoints",
            "Activity",
            "Settings"
        )

        for i, name in enumerate(pages):

            x = 8 + i * 111
            tag = "nav" + str(i)

            background = self.rounded(
                dock, x, 5, x+108, 39,
                17, PANEL, tag
            )

            label = dock.create_text(
                x+54,
                22,
                text=name,
                fill=MUTED,
                font=("Segoe UI", 10, "bold"),
                tags=tag
            )

            self.nav[name] = (dock, background, label)

            dock.tag_bind(
                tag,
                "<Button-1>",
                lambda _, n=name: self.navigate(n)
            )

            dock.tag_bind(
                tag,
                "<Enter>",
                lambda _, n=name: self.hover_nav(n, True)
            )

            dock.tag_bind(
                tag,
                "<Leave>",
                lambda _, n=name: self.hover_nav(n, False)
            )

        self.side_status = self.label(
            topbar,
            "●  Manual mode",
            10,
            ACCENT,
            BG,
            True
        )

        self.side_status.pack(side="right", pady=9)

        # MAIN CONTENT

        root = tk.Frame(shell, bg=BG)

        root.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=12
        )

        top = tk.Frame(root, bg=BG)
        top.pack(fill="x")

        self.heading = self.label(
            top, "Dashboard", 26, TEXT, bold=True
        )

        self.heading.pack(side="left")

        self.button(
            top,
            "+ Add endpoint",
            lambda: self.navigate("Endpoints"),
            True
        ).pack(side="right")

        self.subtitle = self.label(
            root,
            "Your service health, all in one place.",
            11,
            MUTED
        )

        self.subtitle.pack(anchor="w", pady=(0, 10))

        # HEALTH BANNER

        self.banner = tk.Frame(
            root,
            bg="#dff5ef",
            padx=18,
            pady=12
        )

        self.label(
            self.banner,
            "MONITORING / LIVE WORKSPACE",
            9,
            ACCENT,
            "#dff5ef",
            True
        ).pack(anchor="w")

        self.banner_text = self.label(
            self.banner,
            "Your service health at a glance",
            18,
            TEXT,
            "#dff5ef",
            True
        )

        self.banner_text.pack(anchor="w", pady=(3, 0))

        self.label(
            self.banner,
            "Track availability and discover failures before they become problems.",
            10,
            MUTED,
            "#dff5ef"
        ).pack(anchor="w")

        # STATISTIC CARDS

        self.card_panel = tk.Frame(root, bg=BG)
        self.cards = {}

        metrics = (
            ("ENDPOINTS", BLUE, "Configured APIs"),
            ("HEALTHY", ACCENT, "Responding normally"),
            ("FAILED", RED, "Requires attention"),
            ("AVG LATENCY", "#7854b6", "Successful checks")
        )

        for title, color, caption in metrics:

            card = tk.Frame(
                self.card_panel,
                bg=PANEL,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="x",
                expand=True,
                padx=(0, 7)
            )

            tk.Frame(
                card, bg=color, height=3
            ).pack(fill="x")

            inside = tk.Frame(
                card, bg=PANEL, padx=12, pady=6
            )

            inside.pack(fill="both", expand=True)

            self.label(
                inside, title, 9, MUTED, PANEL, True
            ).pack(anchor="w")

            value = self.label(
                inside, "--", 26, color, PANEL, True
            )

            value.pack(anchor="w")

            self.label(
                inside, caption, 9, MUTED, PANEL
            ).pack(anchor="w")

            self.cards[title] = value

        # LATENCY CHART

        self.chart_panel = tk.Frame(
            root,
            bg=PANEL,
            highlightthickness=1,
            highlightbackground=BORDER
        )

        chart_header = tk.Frame(
            self.chart_panel, bg=PANEL
        )

        chart_header.pack(
            fill="x", padx=12, pady=(7, 0)
        )

        self.label(
            chart_header,
            "Response times",
            11,
            TEXT,
            PANEL,
            True
        ).pack(side="left")

        self.label(
            chart_header,
            "LAST 16 SUCCESSFUL CHECKS",
            9,
            MUTED,
            PANEL
        ).pack(side="right")

        self.chart = tk.Canvas(
            self.chart_panel,
            bg=PANEL,
            height=100,
            highlightthickness=0
        )

        self.chart.pack(
            fill="x", padx=12, pady=(0, 5)
        )

        self.chart.bind(
            "<Configure>",
            lambda _: self.draw_chart()
        )

        # ENDPOINT MANAGEMENT

        self.toolbar = tk.Frame(root, bg=BG)

        self.label(
            self.toolbar, "URL", 10, MUTED, bold=True
        ).pack(side="left", padx=(0, 8))

        self.url = tk.Entry(
            self.toolbar,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=("Segoe UI", 12),
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT
        )

        self.url.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=6
        )

        self.url.bind("<Return>", lambda _: self.add())

        self.button(
            self.toolbar, "+ Add URL", self.add, True
        ).pack(side="left", padx=6)

        self.button(
            self.toolbar, "Remove", self.remove
        ).pack(side="left")

        self.actions = tk.Frame(root, bg=BG)

        self.run_button = self.button(
            self.actions, "Check all", self.run, True
        )

        self.run_button.pack(side="left")

        self.interval = tk.StringVar(value="30")

        self.label(
            self.actions, "Every (sec)", 10, MUTED
        ).pack(side="left", padx=(14, 5))

        ttk.Combobox(
            self.actions,
            textvariable=self.interval,
            values=["15", "30", "60", "120"],
            width=5,
            state="readonly"
        ).pack(side="left")

        self.auto_button = self.button(
            self.actions, "Start auto", self.toggle
        )

        self.auto_button.pack(side="left", padx=8)

        self.button(
            self.actions, "Export CSV", self.export
        ).pack(side="right")

        # ENDPOINT STATUS TABLE

        self.table_panel = tk.Frame(root, bg=BG)

        self.label(
            self.table_panel,
            "Endpoint status",
            13,
            TEXT,
            bold=True
        ).pack(anchor="w", pady=(0, 7))

        self.table = self.tree(
            self.table_panel,
            ("url", "status", "code", "ms", "time"),
            (
                "Endpoint URL",
                "Health",
                "HTTP",
                "Latency",
                "Last checked"
            ),
            (280, 80, 60, 80, 150),
            4
        )

        self.table.bind(
            "<<TreeviewSelect>>",
            self.show_details
        )

        self.detail = self.label(
            self.table_panel,
            "Select an endpoint to inspect its latest response.",
            10,
            MUTED
        )

        self.detail.pack(anchor="w", pady=8)

        # ACTIVITY PAGE

        self.activity_panel = tk.Frame(root, bg=BG)

        header = tk.Frame(self.activity_panel, bg=BG)
        header.pack(fill="x", pady=(0, 9))

        self.label(
            header, "Check history", 13, TEXT, bold=True
        ).pack(side="left")

        self.button(
            header, "Export CSV", self.export
        ).pack(side="right")

        self.log = self.tree(
            self.activity_panel,
            ("time", "url", "status", "code", "ms"),
            ("Time", "Endpoint", "Health", "HTTP", "Latency"),
            (155, 270, 80, 65, 80),
            12
        )

        # SETTINGS PAGE

        self.settings_panel = tk.Frame(
            root,
            bg=PANEL,
            padx=20,
            pady=20,
            highlightthickness=1,
            highlightbackground=BORDER
        )

        self.label(
            self.settings_panel,
            "Monitoring preferences",
            16,
            TEXT,
            PANEL,
            True
        ).pack(anchor="w")

        self.label(
            self.settings_panel,
            "Choose an interval above and enable automatic checks.",
            11,
            MUTED,
            PANEL
        ).pack(anchor="w", pady=10)

        self.label(
            self.settings_panel,
            "Local data storage",
            14,
            TEXT,
            PANEL,
            True
        ).pack(anchor="w", pady=(24, 0))

        self.label(
            self.settings_panel,
            "Your endpoint list and check history stay on this device.",
            10,
            MUTED,
            PANEL
        ).pack(anchor="w", pady=(8, 0))

        self.status = self.label(
            root,
            "Ready | Add an HTTP or HTTPS endpoint.",
            10,
            MUTED
        )

        self.navigate("Overview")

    # NAVIGATION

    def hover_nav(self, name, active):

        canvas, background, label = self.nav[name]

        canvas.config(cursor="hand2" if active else "")

        canvas.itemconfigure(
            background,
            fill=(
                "#e1f6ef" if name == self.page
                else "#edf2f7" if active
                else PANEL
            )
        )

    def navigate(self, page):

        self.page = page

        for name, widgets in self.nav.items():

            canvas, background, label = widgets

            canvas.itemconfigure(
                background,
                fill="#e1f6ef" if name == page else PANEL
            )

            canvas.itemconfigure(
                label,
                fill=ACCENT if name == page else MUTED
            )

        panels = (
            self.banner,
            self.card_panel,
            self.chart_panel,
            self.toolbar,
            self.actions,
            self.table_panel,
            self.activity_panel,
            self.settings_panel,
            self.status
        )

        for panel in panels:
            panel.pack_forget()

        titles = {
            "Overview": (
                "Dashboard",
                "Your service health, all in one place."
            ),
            "Endpoints": (
                "Endpoints",
                "Manage your URLs and run health checks."
            ),
            "Activity": (
                "Activity",
                "Inspect recent responses and export monitoring history."
            ),
            "Settings": (
                "Settings",
                "Configure your monitoring preferences."
            )
        }

        self.heading.config(text=titles[page][0])
        self.subtitle.config(text=titles[page][1])

        if page == "Overview":

            self.banner.pack(fill="x", pady=(0, 8))
            self.card_panel.pack(fill="x", pady=(0, 8))
            self.chart_panel.pack(fill="x", pady=(0, 8))
            self.table_panel.pack(fill="both", expand=True)

        elif page == "Endpoints":

            self.toolbar.pack(fill="x", pady=(0, 8))
            self.actions.pack(fill="x", pady=(0, 16))
            self.table_panel.pack(fill="both", expand=True)
            self.url.focus_set()

        elif page == "Activity":

            self.activity_panel.pack(
                fill="both", expand=True
            )

        else:

            self.actions.pack(fill="x", pady=(0, 16))
            self.settings_panel.pack(fill="x")

        self.status.pack(anchor="w", pady=(8, 0))

    # TABLE COMPONENT

    def tree(self, parent, columns, headings, widths, height):

        frame = tk.Frame(parent, bg=BG)
        frame.pack(fill="both", expand=True)

        tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=height
        )

        for column, heading, width in zip(
            columns, headings, widths
        ):

            tree.heading(column, text=heading)

            tree.column(
                column,
                width=width,
                anchor="w",
                stretch=column == "url"
            )

        tree.tag_configure("UP", foreground=ACCENT)
        tree.tag_configure("DOWN", foreground=RED)
        tree.tag_configure("PENDING", foreground=MUTED)

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return tree

    # MONITORING OPERATIONS

    def add(self):

        try:
            url = validate_url(self.url.get())

        except ValueError as error:
            messagebox.showwarning("Invalid URL", str(error))
            return

        if url in self.endpoints:
            messagebox.showinfo(
                "Duplicate", "Endpoint already exists."
            )
            return

        self.endpoints.append(url)
        self.url.delete(0, "end")

        self.persist()
        self.refresh()

    def remove(self):

        selected = self.table.selection()

        if not selected:
            return

        for url in selected:

            if url in self.endpoints:
                self.endpoints.remove(url)

        self.persist()
        self.refresh()

    def persist(self):

        try:
            save(self.endpoints, self.history)

        except OSError as error:
            self.status.config(
                text=f"Could not save: {error}"
            )

    def refresh(self):

        selected = self.table.selection()

        self.table.delete(*self.table.get_children())
        self.log.delete(*self.log.get_children())

        active = [
            self.latest[url]
            for url in self.endpoints
            if url in self.latest
        ]

        for url in self.endpoints:

            result = self.latest.get(url, {})
            state = result.get("status", "PENDING")

            self.table.insert(
                "",
                "end",
                iid=url,
                values=(
                    url,
                    state,
                    result.get("code", "-"),
                    f'{result["ms"]} ms' if result else "-",
                    result.get("time", "-")
                ),
                tags=(state,)
            )

        for url in selected:

            if url in self.endpoints:
                self.table.selection_add(url)

        for result in reversed(self.history[-100:]):

            self.log.insert(
                "",
                "end",
                values=(
                    result["time"],
                    result["url"],
                    result["status"],
                    result["code"],
                    f'{result["ms"]} ms'
                ),
                tags=(result["status"],)
            )

        healthy = [
            result for result in active
            if result["status"] == "UP"
        ]

        average = (
            f'{round(sum(r["ms"] for r in healthy) / len(healthy))} ms'
            if healthy else "-"
        )

        values = (
            len(self.endpoints),
            len(healthy),
            len(active) - len(healthy),
            average
        )

        for label, value in zip(
            self.cards.values(), values
        ):
            label.config(text=value)

        self.banner_text.config(
            text=(
                f"{len(healthy)} of {len(self.endpoints)} endpoints healthy"
                if self.endpoints
                else "Your service health at a glance"
            )
        )

        self.draw_chart()

    # DYNAMIC RESPONSE-TIME CHART

    def draw_chart(self):

        canvas = self.chart
        canvas.delete("all")

        width = max(canvas.winfo_width(), 250)
        height = max(canvas.winfo_height(), 65)

        values = [
            result["ms"]
            for result in self.history
            if result["status"] == "UP"
        ][-16:]

        for y in (12, height//2, height-12):

            canvas.create_line(
                0, y, width, y,
                fill=BORDER,
                dash=(3, 5)
            )

        if not values:

            canvas.create_text(
                width/2,
                height/2,
                text="Run an endpoint check to populate latency history",
                fill=MUTED,
                font=("Segoe UI", 10)
            )

            return

        maximum = max(1, max(values)) * 1.1

        points = [
            (
                12 + (width-24) * i / max(1, len(values)-1),
                height-10 - (height-20) * value / maximum
            )
            for i, value in enumerate(values)
        ]

        if len(points) > 1:

            coordinates = [
                coordinate
                for pair in points
                for coordinate in pair
            ]

            canvas.create_polygon(
                *coordinates,
                points[-1][0], height-10,
                points[0][0], height-10,
                fill="#d6f2ea",
                outline=""
            )

            canvas.create_line(
                *coordinates,
                fill=ACCENT,
                width=2,
                smooth=True
            )

        for x, y in points:

            canvas.create_oval(
                x-3, y-3, x+3, y+3,
                fill=ACCENT,
                outline=""
            )

        canvas.create_text(
            width-5,
            5,
            anchor="ne",
            text=f"{max(values)} ms peak",
            fill=TEXT,
            font=("Segoe UI", 9)
        )

    def show_details(self, _=None):

        selected = self.table.selection()

        result = (
            self.latest.get(selected[0])
            if selected else None
        )

        self.detail.config(
            text=(
                f'{result["status"]} | HTTP {result["code"] or "-"} | {result["detail"]}'
                if result else "No response recorded yet."
            )
        )

    def run(self):

        if self.pending:
            return

        if not self.endpoints:

            self.status.config(
                text="Add an endpoint before checking."
            )
            return

        self.pending = len(self.endpoints)

        self.run_button.config(state="disabled")

        self.status.config(
            text=f"Checking {self.pending} endpoint(s)..."
        )

        for url in self.endpoints:

            self.pool.submit(
                lambda u=url: self.queue.put(check(u))
            )

    def poll(self):

        while True:

            try:
                result = self.queue.get_nowait()

            except Empty:
                break

            self.latest[result["url"]] = result
            self.history.append(result)
            self.pending -= 1

            self.persist()
            self.refresh()

            if not self.pending:

                self.status.config(
                    text="Check complete. Results saved locally."
                )

                self.run_button.config(state="normal")

        self.after(150, self.poll)

    def toggle(self):

        self.auto = not self.auto

        self.auto_button.config(
            text="Stop auto" if self.auto else "Start auto"
        )

        self.side_status.config(
            text=(
                "●  Auto monitoring"
                if self.auto else "●  Manual mode"
            )
        )

        if self.auto:

            self.tick()

        elif self.job is not None:

            self.after_cancel(self.job)
            self.job = None

    def tick(self):

        if self.auto:

            self.run()

            self.job = self.after(
                int(self.interval.get()) * 1000,
                self.tick
            )

    def export(self):

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="pulseport-history.csv"
        )

        if path:

            try:

                export_csv(self.history, path)

                self.status.config(
                    text="CSV exported successfully."
                )

            except OSError as error:

                messagebox.showerror(
                    "Export failed", str(error)
                )

    def close(self):

        self.pool.shutdown(
            wait=False,
            cancel_futures=True
        )

        self.destroy()


if __name__ == "__main__":
    App().mainloop()