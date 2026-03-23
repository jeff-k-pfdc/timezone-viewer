import tkinter as tk
from tkinter import ttk
from datetime import datetime
from zoneinfo import ZoneInfo

from timezone_utils import (
    find_timezone,
    format_zone_display,
    get_local_time_info,
    build_worldwide_suggestions,
)


class TimezoneViewerApp:
    STACK_BREAKPOINT = 860
    MAX_SUGGESTIONS = 12
    PLACEHOLDER_TEXT = "Search e.g. Tokyo, London, Berlin"

    BG = "#F5F7FB"
    SURFACE = "#FFFFFF"
    SURFACE_ALT = "#F8FAFC"
    BORDER = "#E5EAF2"
    TEXT = "#111827"
    MUTED = "#6B7280"
    ACCENT = "#2563EB"
    ACCENT_SOFT = "#DBEAFE"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Time Zone Viewer")
        self.root.geometry("980x620")
        self.root.minsize(760, 330)
        self.root.configure(bg=self.BG)

        self.suggestion_popup = None
        self.suggestion_listbox = None
        self.suggestion_values = build_worldwide_suggestions()
        self.displayed_suggestions = []
        self.active_search_timezone = None
        self.active_search_label = ""
        self.search_section_hidden = False
        self.current_view = "home"
        self.america_card_widgets = []
        self.america_items_cache = []
        self.last_america_refresh_minute = None
        self._resize_after_id = None
        self._search_after_id = None
        self._last_search_query = None
        self._last_layout_mode = None
        self._america_cards_built = False
        self._home_zone_ids = {
            "mountain": "America/Denver",
            "central": "America/Chicago",
            "eastern": "America/New_York",
        }

        self._configure_styles()
        self._build_ui()
        self._set_view_button_states()
        self._bind_events()
        self._apply_responsive_layout()
        self.update_clocks()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("App.TFrame", background=self.BG)
        style.configure("Surface.TFrame", background=self.SURFACE, relief="flat")
        style.configure("Card.TFrame", background=self.SURFACE, relief="flat")
        style.configure(
            "Title.TLabel",
            background=self.BG,
            foreground=self.TEXT,
            font=("Segoe UI", 20, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=self.BG,
            foreground=self.MUTED,
            font=("Segoe UI", 10),
        )
        style.configure(
            "HeaderDate.TLabel",
            background=self.BG,
            foreground="#000000",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "HeaderTime.TLabel",
            background=self.BG,
            foreground="#000000",
            font=("Segoe UI", 13, "bold"),
        )
        style.configure(
            "CardEyebrow.TLabel",
            background=self.SURFACE,
            foreground="#2563EB",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "CardZone.TLabel",
            background=self.SURFACE,
            foreground=self.TEXT,
            font=("Segoe UI", 16, "bold"),
        )
        style.configure(
            "CardOffset.TLabel",
            background=self.SURFACE,
            foreground=self.ACCENT,
            font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "CardTime.TLabel",
            background=self.SURFACE,
            foreground=self.TEXT,
            font=("Segoe UI", 14, "bold"),
        )
        style.configure(
            "CardDate.TLabel",
            background=self.SURFACE,
            foreground="#2563EB",
            font=("Segoe UI", 12),
        )
        style.configure(
            "SectionTitle.TLabel",
            background=self.SURFACE,
            foreground=self.TEXT,
            font=("Segoe UI", 13, "bold"),
        )
        style.configure(
            "ResultTitle.TLabel",
            background=self.SURFACE_ALT,
            foreground=self.TEXT,
            font=("Segoe UI", 12, "bold"),
        )
        style.configure(
            "ResultBody.TLabel",
            background=self.SURFACE_ALT,
            foreground=self.TEXT,
            font=("Segoe UI", 11),
        )
        style.configure(
            "ResultMeta.TLabel",
            background=self.SURFACE_ALT,
            foreground=self.MUTED,
            font=("Segoe UI", 10),
        )
        style.configure(
            "ResultDate.TLabel",
            background=self.SURFACE_ALT,
            foreground=self.MUTED,
            font=("Segoe UI", 12, "bold"),
        )
        style.configure(
            "Modern.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 8),
            background=self.ACCENT,
            foreground="#FFFFFF",
            borderwidth=0,
            focusthickness=0,
        )
        style.map(
            "Modern.TButton",
            background=[("active", "#1D4ED8"), ("pressed", "#1E40AF")],
            foreground=[("disabled", "#D1D5DB")],
        )
        style.configure(
            "Modern.TEntry",
            fieldbackground="#FFFFFF",
            foreground=self.TEXT,
            bordercolor=self.BORDER,
            lightcolor=self.BORDER,
            darkcolor=self.BORDER,
            insertcolor=self.TEXT,
            padding=(12, 10),
            relief="flat",
        )
        style.configure(
            "AmericaCardTitle.TLabel",
            background=self.SURFACE,
            foreground=self.TEXT,
            font=("Segoe UI", 20, "bold"),
        )
        style.configure(
            "AmericaCardZone.TLabel",
            background=self.SURFACE,
            foreground="#2563EB",
            font=("Segoe UI", 9),
        )
        style.configure(
            "AmericaCardTime.TLabel",
            background=self.SURFACE,
            foreground=self.TEXT,
            font=("Segoe UI", 19, "bold"),
        )
        style.configure(
            "AmericaCardMeta.TLabel",
            background=self.SURFACE,
            foreground=self.ACCENT,
            font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "ViewMode.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 7),
            background=self.SURFACE,
            foreground=self.TEXT,
            borderwidth=0,
            focusthickness=0,
        )
        style.map(
            "ViewMode.TButton",
            background=[("active", self.ACCENT_SOFT), ("pressed", self.ACCENT_SOFT)],
            foreground=[("active", self.TEXT)],
        )
        style.configure(
            "ViewModeActive.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 7),
            background=self.ACCENT,
            foreground="#FFFFFF",
            borderwidth=0,
            focusthickness=0,
        )
        style.map(
            "ViewModeActive.TButton",
            background=[("active", "#1D4ED8"), ("pressed", "#1E40AF")],
            foreground=[("active", "#FFFFFF")],
        )

    def _build_ui(self):
        self.main = ttk.Frame(self.root, style="App.TFrame", padding=20)
        self.main.pack(fill="both", expand=True)

        self.header = ttk.Frame(self.main, style="App.TFrame")
        self.header.pack(fill="x", pady=(0, 18))

        header_left = ttk.Frame(self.header, style="App.TFrame")
        header_left.pack(side="left", anchor="w")

        title_row = ttk.Frame(header_left, style="App.TFrame")
        title_row.pack(anchor="w")

        ttk.Label(title_row, text="Time Zone Viewer", style="Title.TLabel").pack(side="left")

        header_right = ttk.Frame(self.header, style="App.TFrame")
        header_right.pack(side="right", anchor="e")

        self.header_time_label = ttk.Label(header_right, text="", style="HeaderTime.TLabel")
        self.header_time_label.pack(anchor="e", pady=(2, 0))
        self.header_date_label = ttk.Label(header_right, text="", style="HeaderDate.TLabel")
        self.header_date_label.pack(anchor="e", pady=(4, 0))

        self.view_buttons_container = tk.Frame(header_left, bg=self.BG, highlightthickness=1, highlightbackground=self.BORDER)
        self.view_buttons_container.pack(anchor="w", pady=(10, 0))
        view_buttons_inner = tk.Frame(self.view_buttons_container, bg=self.SURFACE, padx=6, pady=6)
        view_buttons_inner.pack(fill="both", expand=True)

        self.home_view_button = ttk.Button(
            view_buttons_inner,
            text="Home",
            command=self._show_home_view,
            style="ViewModeActive.TButton",
        )
        self.home_view_button.pack(side="left", padx=(0, 6))

        self.overview_view_button = ttk.Button(
            view_buttons_inner,
            text="Time Zone List",
            command=self._show_america_view,
            style="ViewMode.TButton",
        )
        self.overview_view_button.pack(side="left", padx=(0, 6))

        self.standard_view = ttk.Frame(self.main, style="App.TFrame")
        self.standard_view.pack(fill="both", expand=True)

        self.standard_canvas = tk.Canvas(self.standard_view, bg=self.BG, highlightthickness=0, bd=0)
        self.standard_canvas.pack(fill="both", expand=True)

        self.standard_content = ttk.Frame(self.standard_canvas, style="App.TFrame")
        self.standard_canvas_window = self.standard_canvas.create_window((0, 0), window=self.standard_content, anchor="nw")

        self.standard_content.bind("<Configure>", self._on_standard_content_configure)
        self.standard_canvas.bind("<Configure>", self._on_standard_canvas_configure)
        self.standard_canvas.bind("<Enter>", self._bind_standard_mousewheel)
        self.standard_canvas.bind("<Leave>", self._unbind_standard_mousewheel)

        self.top_area = ttk.Frame(self.standard_content, style="App.TFrame")
        self.top_area.pack(fill="x", expand=False)

        self._build_cards()

        self.search_section = self._create_surface(self.standard_content, padding=16)
        self.search_section.pack(fill="x", pady=(16, 0))
        self._build_search_section(self.search_section)

        self.status_label = ttk.Label(self.standard_content, text="", style="Subtitle.TLabel")
        self.status_label.pack(anchor="w", pady=(12, 0))
        self._build_america_overview()

    def _create_surface(self, parent, padding=16, bg=None):
        bg = bg or self.SURFACE
        outer = tk.Frame(parent, bg=self.BG, highlightthickness=1, highlightbackground=self.BORDER)
        inner = tk.Frame(outer, bg=bg, padx=padding, pady=padding)
        inner.pack(fill="both", expand=True)
        return outer

    def _build_cards(self):
        self.mountain_frame = self._create_surface(self.top_area, padding=16)
        self.central_frame = self._create_surface(self.top_area, padding=16)
        self.eastern_frame = self._create_surface(self.top_area, padding=16)

        for frame in (self.mountain_frame, self.central_frame, self.eastern_frame):
            frame.configure(height=180)
            frame.grid_propagate(False)

        self._build_card(self.mountain_frame, "Mountain", "mountain")
        self._build_card(self.central_frame, "Central", "central")
        self._build_card(self.eastern_frame, "Eastern", "eastern")

    def _build_card(self, parent, title, prefix):
        content = parent.winfo_children()[0]

        ttk.Label(content, text=title.upper(), style="CardEyebrow.TLabel").pack(anchor="w")

        time_label = ttk.Label(content, text="", style="CardTime.TLabel")
        time_label.pack(anchor="w", pady=(8, 0))

        zone_label = ttk.Label(content, text="", style="CardZone.TLabel")
        zone_label.pack(anchor="w", pady=(4, 0))

        gmt_label = ttk.Label(content, text="", style="CardOffset.TLabel")
        gmt_label.pack(anchor="w", pady=(8, 0))

        setattr(self, f"{prefix}_zone_label", zone_label)
        setattr(self, f"{prefix}_gmt_label", gmt_label)
        setattr(self, f"{prefix}_time_label", time_label)

    def _build_america_overview(self):
        self.america_view = ttk.Frame(self.main, style="App.TFrame")

        self.america_canvas = tk.Canvas(self.america_view, bg=self.BG, highlightthickness=0, bd=0)
        self.america_canvas.pack(fill="both", expand=True)

        self.america_content = ttk.Frame(self.america_canvas, style="App.TFrame")
        self.america_canvas_window = self.america_canvas.create_window((0, 0), window=self.america_content, anchor="nw")

        self.america_content.bind("<Configure>", self._on_america_frame_configure)
        self.america_canvas.bind("<Configure>", self._on_america_canvas_configure)
        self.america_canvas.bind("<Enter>", self._bind_america_mousewheel)
        self.america_canvas.bind("<Leave>", self._unbind_america_mousewheel)

        overview_surface = self._create_surface(self.america_content, padding=0)
        overview_surface.pack(fill="both", expand=True)
        container = overview_surface.winfo_children()[0]

        header = tk.Frame(container, bg=self.SURFACE, padx=18, pady=18)
        header.pack(fill="x")
        ttk.Label(header, text="North America time zones", style="SectionTitle.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Core North American time zones sorted from earliest local time to latest local time.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        self.america_cards_frame = tk.Frame(container, bg=self.SURFACE, padx=18, pady=18)
        self.america_cards_frame.pack(fill="both", expand=True)

    def _on_standard_mousewheel(self, event):
        if self.current_view != "home" or not hasattr(self, "standard_canvas"):
            return
        if getattr(event, "delta", 0):
            self.standard_canvas.yview_scroll(int(-event.delta / 120), "units")
        elif getattr(event, "num", None) == 4:
            self.standard_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.standard_canvas.yview_scroll(1, "units")

    def _bind_standard_mousewheel(self, event=None):
        if hasattr(self, "standard_canvas") and self.current_view == "home":
            self.standard_canvas.bind_all("<MouseWheel>", self._on_standard_mousewheel)
            self.standard_canvas.bind_all("<Button-4>", self._on_standard_mousewheel)
            self.standard_canvas.bind_all("<Button-5>", self._on_standard_mousewheel)

    def _unbind_standard_mousewheel(self, event=None):
        if hasattr(self, "standard_canvas"):
            self.standard_canvas.unbind_all("<MouseWheel>")
            self.standard_canvas.unbind_all("<Button-4>")
            self.standard_canvas.unbind_all("<Button-5>")

    def _on_standard_content_configure(self, event=None):
        if hasattr(self, "standard_canvas"):
            self.standard_canvas.configure(scrollregion=self.standard_canvas.bbox("all"))

    def _on_standard_canvas_configure(self, event):
        if hasattr(self, "standard_canvas_window"):
            self.standard_canvas.itemconfigure(self.standard_canvas_window, width=event.width)

    def _on_america_mousewheel(self, event):
        if self.current_view != "list" or not hasattr(self, "america_canvas"):
            return
        if getattr(event, "delta", 0):
            self.america_canvas.yview_scroll(int(-event.delta / 120), "units")
        elif getattr(event, "num", None) == 4:
            self.america_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.america_canvas.yview_scroll(1, "units")

    def _bind_america_mousewheel(self, event=None):
        if hasattr(self, "america_canvas") and self.current_view == "list":
            self.america_canvas.bind_all("<MouseWheel>", self._on_america_mousewheel)
            self.america_canvas.bind_all("<Button-4>", self._on_america_mousewheel)
            self.america_canvas.bind_all("<Button-5>", self._on_america_mousewheel)

    def _unbind_america_mousewheel(self, event=None):
        if hasattr(self, "america_canvas"):
            self.america_canvas.unbind_all("<MouseWheel>")
            self.america_canvas.unbind_all("<Button-4>")
            self.america_canvas.unbind_all("<Button-5>")

    def _on_america_frame_configure(self, event=None):
        if hasattr(self, "america_canvas"):
            self.america_canvas.configure(scrollregion=self.america_canvas.bbox("all"))

    def _on_america_canvas_configure(self, event):
        if hasattr(self, "america_canvas_window"):
            self.america_canvas.itemconfigure(self.america_canvas_window, width=event.width)
        self.root.after_idle(self._layout_america_cards)


    def _set_view_button_states(self):
        self.home_view_button.configure(style="ViewModeActive.TButton" if self.current_view == "home" else "ViewMode.TButton")
        self.overview_view_button.configure(style="ViewModeActive.TButton" if self.current_view == "list" else "ViewMode.TButton")

    def _show_home_view(self):
        self.current_view = "home"
        self._show_search_section()
        self._set_view_button_states()
        self._toggle_view()

    def _show_america_view(self):
        self.current_view = "list"
        self._hide_suggestions()
        self._set_view_button_states()
        self._toggle_view()

    def _toggle_view(self):
        self._hide_suggestions()
        self._unbind_standard_mousewheel()
        self._unbind_america_mousewheel()
        self.standard_view.pack_forget()
        self.america_view.pack_forget()

        if self.current_view == "list":
            self.america_view.pack(fill="both", expand=True)
            self.root.update_idletasks()
            self._ensure_america_cards()
            self._update_america_card_times()
            self._on_america_frame_configure()
            self.root.after_idle(self._layout_america_cards)
            self.status_label.config(text="")
        else:
            self.standard_view.pack(fill="both", expand=True)
            self.root.update_idletasks()
            self._on_standard_content_configure()
            self._apply_responsive_layout()

    def _get_america_timezones(self):
        core_zones = [
            ("Hawaii", "Pacific/Honolulu"),
            ("Alaska", "America/Anchorage"),
            ("Pacific", "America/Los_Angeles"),
            ("Mountain", "America/Denver"),
            ("Central", "America/Chicago"),
            ("Eastern", "America/New_York"),
            ("Atlantic", "America/Halifax"),
        ]

        now_utc = datetime.now(ZoneInfo("UTC"))
        items = []
        for label, zone in core_zones:
            dt = now_utc.astimezone(ZoneInfo(zone))
            items.append({
                "label": label,
                "zone": zone,
                "time": dt.strftime("%I:%M:%S %p").lstrip("0"),
                "sort_key": (dt.utcoffset().total_seconds(), zone.lower()),
            })

        items.sort(key=lambda item: item["sort_key"])
        return items

    def _ensure_america_cards(self):
        if self._america_cards_built:
            return

        for item in self._get_america_timezones():
            card = tk.Frame(self.america_cards_frame, bg=self.BG, highlightthickness=1, highlightbackground=self.BORDER)
            inner = tk.Frame(card, bg=self.SURFACE, padx=14, pady=14)
            inner.pack(fill="both", expand=True)

            title_label = ttk.Label(inner, text=item["label"], style="AmericaCardTitle.TLabel")
            title_label.pack(anchor="w")
            time_label = ttk.Label(inner, text=item["time"], style="AmericaCardTime.TLabel")
            time_label.pack(anchor="w", pady=(8, 0))
            zone_label = ttk.Label(inner, text=item["zone"], style="AmericaCardZone.TLabel")
            zone_label.pack(anchor="w", pady=(4, 0))

            self.america_card_widgets.append(card)
            self.america_items_cache.append({
                "title": title_label,
                "time": time_label,
                "zone": zone_label,
                "label": item["label"],
                "zone_name": item["zone"],
            })

        self._america_cards_built = True
        self._layout_america_cards()
        self._on_america_frame_configure()

    def _refresh_america_cards(self):
        self._ensure_america_cards()
        self._update_america_card_times()

    def _update_america_card_times(self):
        self._ensure_america_cards()
        current_items = self._get_america_timezones()
        if len(current_items) != len(self.america_items_cache):
            return

        for cache_item, current_item in zip(self.america_items_cache, current_items):
            cache_item["time"].config(text=current_item["time"])
            cache_item["zone"].config(text=current_item["zone"])

    def _layout_america_cards(self):
        if not hasattr(self, "america_cards_frame") or not self.america_card_widgets:
            return

        for widget in self.america_card_widgets:
            widget.grid_forget()

        available_width = self.america_cards_frame.winfo_width()
        if available_width <= 1 and hasattr(self, "america_canvas"):
            available_width = self.america_canvas.winfo_width()
        if available_width <= 1:
            available_width = self.root.winfo_width()

        horizontal_padding = 36
        card_gap = 12
        min_card_width = 240
        usable_width = max(min_card_width, available_width - horizontal_padding)
        columns = max(1, usable_width // (min_card_width + card_gap))
        columns = min(columns, len(self.america_card_widgets))

        existing_columns = max(self.america_cards_frame.grid_size()[0], len(self.america_card_widgets), 8)
        for idx in range(existing_columns):
            self.america_cards_frame.columnconfigure(idx, weight=0, uniform="")

        for idx in range(columns):
            self.america_cards_frame.columnconfigure(idx, weight=1, uniform="america_cards")

        rows = (len(self.america_card_widgets) + columns - 1) // columns
        for idx in range(rows):
            self.america_cards_frame.rowconfigure(idx, weight=0)

        for index, widget in enumerate(self.america_card_widgets):
            row = index // columns
            col = index % columns
            widget.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)

    def _build_search_section(self, parent):
        content = parent.winfo_children()[0]

        ttk.Label(content, text="Search", style="SectionTitle.TLabel").pack(anchor="w")
        ttk.Label(
            content,
            text="Type a city or time zone name.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 14))

        self.search_row = tk.Frame(content, bg=self.SURFACE)
        self.search_row.pack(fill="x")

        self.search_entry = ttk.Entry(self.search_row, style="Modern.TEntry", font=("Segoe UI", 12))
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=4)
        self.search_entry.insert(0, self.PLACEHOLDER_TEXT)
        self.search_placeholder_active = True
        self.search_entry.configure(foreground="#94A3B8")

        self.search_button = ttk.Button(
            self.search_row,
            text="Search",
            style="Modern.TButton",
            command=self._search_from_button,
            width=12,
        )
        self.search_button.pack(side="right")

        self.result_frame = self._create_surface(content, padding=14, bg=self.SURFACE_ALT)
        self.result_frame.pack(fill="x", pady=(16, 0))

        result_content = self.result_frame.winfo_children()[0]
        self.search_result_title = ttk.Label(result_content, text="No result yet", style="ResultTitle.TLabel")
        self.search_result_title.pack(anchor="w")

        self.search_result_zone = ttk.Label(
            result_content,
            text="Search for a city like Tokyo or London.",
            style="ResultMeta.TLabel",
        )
        self.search_result_zone.pack(anchor="w", pady=(6, 0))

        self.search_result_main = ttk.Label(result_content, text="", style="ResultBody.TLabel")
        self.search_result_main.pack(anchor="w", pady=(8, 0))

        self.search_result_date = ttk.Label(result_content, text="", style="ResultDate.TLabel")
        self.search_result_date.pack(anchor="w", pady=(8, 0))

    def _bind_events(self):
        self.root.bind("<Configure>", self._on_resize)
        self.search_entry.bind("<Return>", self.on_enter)
        self.search_entry.bind("<KP_Enter>", self.on_enter)
        self.search_entry.bind("<Down>", self._on_entry_down)
        self.search_entry.bind("<Up>", self._on_entry_up)
        self.search_entry.bind("<Tab>", self._on_entry_tab)
        self.search_entry.bind("<ISO_Left_Tab>", self._on_entry_shift_tab)
        self.search_entry.bind("<Shift-Tab>", self._on_entry_shift_tab)
        self.search_entry.bind("<Escape>", self._on_escape)
        self.search_entry.bind("<KeyRelease>", self._on_search_change)
        self.search_entry.bind("<FocusIn>", self._on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)
        self.root.bind("<Button-1>", self._on_root_click, add="+")

    def _on_resize(self, event):
        if event.widget != self.root:
            return
        if self._resize_after_id is not None:
            try:
                self.root.after_cancel(self._resize_after_id)
            except tk.TclError:
                pass
        self._resize_after_id = self.root.after(30, self._handle_resized_window)

    def _handle_resized_window(self):
        self._resize_after_id = None
        self._apply_responsive_layout()
        if self.current_view == "list":
            self._layout_america_cards()
        current = self._entry_value()
        if self.current_view == "home" and current and self.suggestion_popup is not None:
            suggestions = self._get_filtered_suggestions(current)
            if suggestions:
                self._show_suggestions(suggestions)
            else:
                self._hide_suggestions()
        else:
            self._hide_suggestions()

    def _apply_responsive_layout(self):
        if self.current_view != "home":
            return

        width = self.root.winfo_width()
        new_mode = "stack" if width < self.STACK_BREAKPOINT else "row"
        if self._last_layout_mode == new_mode:
            return
        self._last_layout_mode = new_mode

        for widget in (self.mountain_frame, self.central_frame, self.eastern_frame):
            widget.grid_forget()

        for idx in range(3):
            self.top_area.columnconfigure(idx, weight=0)

        if new_mode == "stack":
            self.top_area.columnconfigure(0, weight=1)
            self.mountain_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
            self.central_frame.grid(row=1, column=0, sticky="ew", pady=(0, 12))
            self.eastern_frame.grid(row=2, column=0, sticky="ew")
        else:
            self.top_area.columnconfigure(0, weight=1)
            self.top_area.columnconfigure(1, weight=1)
            self.top_area.columnconfigure(2, weight=1)
            self.mountain_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
            self.central_frame.grid(row=0, column=1, sticky="nsew", padx=8)
            self.eastern_frame.grid(row=0, column=2, sticky="nsew", padx=(8, 0))

    def _entry_value(self):
        if self.search_placeholder_active:
            return ""
        return self.search_entry.get().strip()

    def _set_placeholder(self):
        if not self.search_entry.get().strip():
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, self.PLACEHOLDER_TEXT)
            self.search_entry.configure(foreground="#94A3B8")
            self.search_placeholder_active = True

    def _clear_placeholder(self):
        if self.search_placeholder_active:
            self.search_entry.delete(0, tk.END)
            self.search_entry.configure(foreground=self.TEXT)
            self.search_placeholder_active = False

    def _show_suggestions(self, values):
        if not values:
            self.displayed_suggestions = []
            self._hide_suggestions()
            return

        values = values[: self.MAX_SUGGESTIONS]
        previous_value = None
        if self.suggestion_listbox is not None and self.suggestion_listbox.winfo_exists():
            selection = self.suggestion_listbox.curselection()
            if selection:
                previous_value = self.suggestion_listbox.get(selection[0])

        if self.suggestion_popup is None or not self.suggestion_popup.winfo_exists():
            self.suggestion_popup = tk.Toplevel(self.root)
            self.suggestion_popup.wm_overrideredirect(True)
            self.suggestion_popup.transient(self.root)
            self.suggestion_popup.configure(bg=self.BORDER)

            popup_frame = tk.Frame(self.suggestion_popup, bg="#FFFFFF", padx=1, pady=1)
            popup_frame.pack(fill="both", expand=True)

            self.suggestion_listbox = tk.Listbox(
                popup_frame,
                height=min(len(values), self.MAX_SUGGESTIONS),
                font=("Segoe UI", 10),
                activestyle="none",
                exportselection=False,
                bd=0,
                relief="flat",
                highlightthickness=0,
                bg="#FFFFFF",
                fg=self.TEXT,
                selectbackground=self.ACCENT_SOFT,
                selectforeground=self.TEXT,
            )
            self.suggestion_listbox.pack(side="left", fill="both", expand=True)

            scrollbar = ttk.Scrollbar(popup_frame, orient="vertical", command=self.suggestion_listbox.yview)
            scrollbar.pack(side="right", fill="y")
            self.suggestion_listbox.configure(yscrollcommand=scrollbar.set)

            self.suggestion_listbox.bind("<<ListboxSelect>>", self._on_suggestion_select)
            self.suggestion_listbox.bind("<ButtonRelease-1>", self._on_suggestion_click)
            self.suggestion_listbox.bind("<Return>", self._on_suggestion_enter)
            self.suggestion_listbox.bind("<KP_Enter>", self._on_suggestion_enter)
            self.suggestion_listbox.bind("<Tab>", self._on_suggestion_tab)
            self.suggestion_listbox.bind("<Escape>", self._on_escape)

        self.displayed_suggestions = list(values)
        self.suggestion_listbox.delete(0, tk.END)
        for value in values:
            self.suggestion_listbox.insert(tk.END, value)

        self.suggestion_listbox.configure(height=len(values))
        if self.suggestion_listbox.size() > 0:
            target_index = 0
            if previous_value in self.displayed_suggestions:
                target_index = self.displayed_suggestions.index(previous_value)
            self.suggestion_listbox.selection_clear(0, tk.END)
            self.suggestion_listbox.selection_set(target_index)
            self.suggestion_listbox.activate(target_index)
            self.suggestion_listbox.see(target_index)

        self.root.update_idletasks()

        entry_x = self.search_entry.winfo_rootx()
        entry_y = self.search_entry.winfo_rooty()
        entry_h = self.search_entry.winfo_height()
        entry_w = self.search_entry.winfo_width()

        popup_height = len(values) * 24 + 4
        self.suggestion_popup.geometry(f"{entry_w}x{popup_height}+{entry_x}+{entry_y + entry_h + 2}")
        self.suggestion_popup.deiconify()
        self.suggestion_popup.lift()

    def _hide_suggestions(self):
        self.displayed_suggestions = []
        if self.suggestion_popup is not None and self.suggestion_popup.winfo_exists():
            self.suggestion_popup.withdraw()

    def _get_filtered_suggestions(self, text):
        q = text.strip().lower()
        if len(q) < 1:
            return []

        starts_with = [v for v in self.suggestion_values if v.lower().startswith(q)]
        contains = [v for v in self.suggestion_values if q in v.lower() and not v.lower().startswith(q)]
        return starts_with + contains

    def _on_search_change(self, event):
        if self.search_placeholder_active or self.current_view != "home":
            return
        if getattr(event, "keysym", "") in {"Return", "KP_Enter", "Tab", "ISO_Left_Tab", "Shift_L", "Shift_R", "Up", "Down", "Escape"}:
            return
        if self._search_after_id is not None:
            try:
                self.root.after_cancel(self._search_after_id)
            except tk.TclError:
                pass
        self._search_after_id = self.root.after(40, self._run_search_suggestions)

    def _run_search_suggestions(self):
        self._search_after_id = None
        current = self._entry_value()
        if current == self._last_search_query:
            return
        self._last_search_query = current
        suggestions = self._get_filtered_suggestions(current)
        self._show_suggestions(suggestions)

    def _on_search_focus_in(self, event):
        self._show_search_section()
        self._clear_placeholder()
        if self.current_view != "home":
            self._hide_suggestions()
            return
        current = self._entry_value()
        suggestions = self._get_filtered_suggestions(current)
        self._show_suggestions(suggestions)

    def _on_search_focus_out(self, event):
        self.root.after(150, self._hide_suggestions)
        self.root.after(160, self._set_placeholder)

    def _on_root_click(self, event):
        if event.widget not in {self.search_entry, self.suggestion_listbox}:
            self._hide_suggestions()


    def _select_suggestion_index(self, index):
        if self.suggestion_listbox is None or not self.suggestion_listbox.winfo_exists():
            return
        size = self.suggestion_listbox.size()
        if size <= 0:
            return
        index = index % size
        self.suggestion_listbox.selection_clear(0, tk.END)
        self.suggestion_listbox.selection_set(index)
        self.suggestion_listbox.activate(index)
        self.suggestion_listbox.see(index)

    def _move_suggestion_selection(self, step):
        current_selection = self.suggestion_listbox.curselection() if self.suggestion_listbox else ()
        current_index = current_selection[0] if current_selection else -1
        target_index = 0 if current_index == -1 else current_index + step
        self._select_suggestion_index(target_index)

    def _on_entry_down(self, event):
        if self.suggestion_popup is not None and self.suggestion_popup.winfo_exists() and self.suggestion_popup.state() != "withdrawn" and self.suggestion_listbox is not None and self.suggestion_listbox.size() > 0:
            self._move_suggestion_selection(1)
            return "break"
        suggestions = self._get_filtered_suggestions(self._entry_value())
        if suggestions:
            self._show_suggestions(suggestions)
            self._select_suggestion_index(0)
            return "break"

    def _on_entry_up(self, event):
        if self.suggestion_popup is not None and self.suggestion_popup.winfo_exists() and self.suggestion_popup.state() != "withdrawn" and self.suggestion_listbox is not None and self.suggestion_listbox.size() > 0:
            self._move_suggestion_selection(-1)
            return "break"
        suggestions = self._get_filtered_suggestions(self._entry_value())
        if suggestions:
            self._show_suggestions(suggestions)
            self._select_suggestion_index(-1)
            return "break"

    def _on_entry_tab(self, event):
        if self.suggestion_popup is not None and self.suggestion_popup.winfo_exists() and self.suggestion_popup.state() != "withdrawn" and self.suggestion_listbox is not None and self.suggestion_listbox.size() > 0:
            self._move_suggestion_selection(1)
            return "break"
        suggestions = self._get_filtered_suggestions(self._entry_value())
        if suggestions:
            self._show_suggestions(suggestions)
            self._select_suggestion_index(0)
            return "break"
        return None

    def _on_entry_shift_tab(self, event):
        if self.suggestion_popup is not None and self.suggestion_popup.winfo_exists() and self.suggestion_popup.state() != "withdrawn" and self.suggestion_listbox is not None and self.suggestion_listbox.size() > 0:
            self._move_suggestion_selection(-1)
            return "break"
        return None

    def _on_suggestion_tab(self, event):
        self._move_suggestion_selection(1)
        return "break"

    def _on_escape(self, event):
        self._hide_suggestions()
        self.search_entry.focus_set()
        return "break"

    def _on_suggestion_select(self, event):
        selection = self.suggestion_listbox.curselection()
        if not selection:
            return

    def _on_suggestion_click(self, event):
        self._commit_suggestion_selection()

    def _on_suggestion_enter(self, event):
        self._commit_suggestion_selection()
        return "break"

    def _apply_selected_suggestion(self):
        selection = self.suggestion_listbox.curselection()
        if not selection:
            return None
        value = self.suggestion_listbox.get(selection[0])
        self._clear_placeholder()
        self.search_entry.delete(0, tk.END)
        self.search_entry.insert(0, value)
        return value

    def _commit_suggestion_selection(self):
        value = self._apply_selected_suggestion()
        if not value:
            return
        self._hide_suggestions()
        self.search_timezone(value)
        self._hide_suggestions()

    def _with_seconds(self, zone_name):
        return datetime.now(ZoneInfo(zone_name)).strftime("%I:%M:%S %p").lstrip("0")

    def _update_card(self, prefix, info):
        zone_text = info["zone"]
        if zone_text.startswith("America/"):
            zone_text = zone_text.split("/", 1)[1]
        getattr(self, f"{prefix}_zone_label").config(text=zone_text)
        getattr(self, f"{prefix}_gmt_label").config(text=info["gmt"])
        getattr(self, f"{prefix}_time_label").config(text=self._with_seconds(info["zone"]))

    def _render_search_result(self, title, zone_text, main_text, date_text):
        self.search_result_title.config(text=title)
        self.search_result_zone.config(text=zone_text)
        self.search_result_main.config(text=main_text)
        self.search_result_date.config(text=date_text)

    def update_clocks(self):
        local_info = get_local_time_info()
        self.header_date_label.config(text=local_info["date"])
        self.header_time_label.config(text=f"Current time: {local_info['time'].lstrip('0')}")

        if self.current_view == "list":
            self._update_america_card_times()
            self.status_label.config(text="")
        else:
            for prefix, zone_name in self._home_zone_ids.items():
                info = format_zone_display(zone_name)
                self._update_card(prefix, info)

            if self.active_search_timezone:
                info = format_zone_display(self.active_search_timezone)
                self._render_search_result(
                    self.active_search_label,
                    f"Time Zone: {info['zone']}",
                    f"{info['gmt']}  •  {self._with_seconds(info['zone'])}",
                    f"Date: {info['date']}",
                )

            self.status_label.config(text="Live clocks refresh every second.")

        self.root.after(1000, self.update_clocks)

    def _hide_search_section(self):
        self._hide_suggestions()

    def _show_search_section(self):
        pass

    def _search_from_button(self):
        popup_visible = (
            self.suggestion_popup is not None
            and self.suggestion_popup.winfo_exists()
            and self.suggestion_popup.state() != "withdrawn"
            and self.suggestion_listbox is not None
            and self.suggestion_listbox.size() > 0
        )
        if popup_visible and self.suggestion_listbox.curselection():
            self._commit_suggestion_selection()
        else:
            self.search_timezone()

    def search_timezone(self, query_override=None):
        query = query_override if query_override is not None else self._entry_value()
        self._hide_suggestions()

        if not query:
            self.active_search_timezone = None
            self.active_search_label = ""
            self._render_search_result(
                "Search is empty",
                "Enter a city, region, or time zone name.",
                "",
                "",
            )
            return

        result = find_timezone(query)
        if not result:
            self.active_search_timezone = None
            self.active_search_label = ""
            self._render_search_result(
                "Not found",
                "Try a city, country, or IANA time zone name.",
                "",
                "",
            )
            return

        tz_name, label = result
        self.active_search_timezone = tz_name
        self.active_search_label = label

        info = format_zone_display(tz_name)
        self._render_search_result(
            label,
            f"Time Zone: {info['zone']}",
            f"{info['gmt']}  •  {self._with_seconds(info['zone'])}",
            f"Date: {info['date']}",
        )

    def on_enter(self, event=None):
        popup_visible = (
            self.suggestion_popup is not None
            and self.suggestion_popup.winfo_exists()
            and self.suggestion_popup.state() != "withdrawn"
            and self.suggestion_listbox is not None
            and self.suggestion_listbox.size() > 0
        )
        if popup_visible:
            if not self.suggestion_listbox.curselection():
                self._select_suggestion_index(0)
            self._commit_suggestion_selection()
        else:
            self.search_timezone()
            self._hide_suggestions()
        return "break"


if __name__ == "__main__":
    root = tk.Tk()
    app = TimezoneViewerApp(root)
    root.mainloop()