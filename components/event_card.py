"""Kartu event: poster, status, tanggal, dan lokasi. Seluruh kartu bisa diklik."""
import tkinter as tk
from components.theme import WHITE, LINE, MUTED, label, badge, poster_view, tanggal_id


class EventCard(tk.Frame):
    """Widget kartu untuk menampilkan ringkasan satu event."""

    def __init__(self, master, event, on_detail=None):
        """Bangun kartu dari dictionary `event`; `on_detail(event)` dipanggil saat kartu diklik."""
        super().__init__(master, bg=WHITE, padx=14, pady=12, highlightbackground=LINE,
                         highlightthickness=1, cursor="hand2" if on_detail else "")
        poster_view(self, event.get("poster"), (120, 92), fit=True).pack(side="left", padx=(0, 14))
        box = tk.Frame(self, bg=WHITE)
        box.pack(side="left", fill="both", expand=True)
        top = tk.Frame(box, bg=WHITE)
        top.pack(anchor="w")
        badge(top, event.get("status", "")).pack(side="left")
        label(top, event.get("kategori", ""), 8, fg=MUTED, bg=WHITE).pack(side="left", padx=8)
        label(box, event.get("nama", "-"), 12, True, bg=WHITE, wraplength=230,
              justify="left").pack(anchor="w", pady=(5, 3))
        when = tanggal_id(event.get("tanggal")) + (f' • {event["waktu"]}' if event.get("waktu") else "")
        label(box, f"📅 {when}", 9, fg=MUTED, bg=WHITE).pack(anchor="w")
        label(box, f'📍 {event.get("lokasi", "-")}', 9, fg=MUTED, bg=WHITE,
              wraplength=230, justify="left").pack(anchor="w")
        if on_detail:
            self._bind_click(self, lambda e: on_detail(event))

    def _bind_click(self, widget, handler):
        """Pasang handler klik ke widget dan seluruh anak-anaknya."""
        widget.bind("<Button-1>", handler)
        for child in widget.winfo_children():
            self._bind_click(child, handler)