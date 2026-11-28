"""
Revthon Standard Library // UI
==============================
Sleek Project Revision Noir-Crimson Cyberpunk GUI toolkit.
Fast, reactive, and visually stunning.
"""

import sys
import tkinter as tk
from typing import Callable, Optional

BG_COLOR = "#08090c"
PANEL_COLOR = "#0d0f14"
CRIMSON = "#ff1e38"
CRIMSON_HOVER = "#ff3a52"
TEXT_COLOR = "#e8eaf0"
MUTED_COLOR = "#8b93a3"

class QuickWindow:
    @classmethod
    def show(cls, title: str = "Revthon App", subtitle: str = "Project Revision Runtime", on_action: Optional[Callable] = None):
        root = tk.Tk()
        root.title(title)
        root.geometry("640x480")
        root.configure(bg=BG_COLOR)

        header = tk.Frame(root, bg=PANEL_COLOR, height=60)
        header.pack(fill="x", side="top")
        
        lbl_brand = tk.Label(header, text="REVTHON", font=("Segoe UI", 14, "bold"), fg=CRIMSON, bg=PANEL_COLOR)
        lbl_brand.pack(side="left", padx=20, pady=15)

        lbl_sub = tk.Label(header, text=f"• {title}", font=("Segoe UI", 11), fg=MUTED_COLOR, bg=PANEL_COLOR)
        lbl_sub.pack(side="left", pady=15)

        # Center card
        card = tk.Frame(root, bg=PANEL_COLOR, highlightthickness=1, highlightbackground=CRIMSON)
        card.place(relx=0.5, rely=0.5, anchor="center", width=520, height=320)

        c_title = tk.Label(card, text=title, font=("Segoe UI", 20, "bold"), fg=TEXT_COLOR, bg=PANEL_COLOR)
        c_title.pack(pady=(30, 8))

        c_sub = tk.Label(card, text=subtitle, font=("Segoe UI", 11), fg=MUTED_COLOR, bg=PANEL_COLOR)
        c_sub.pack(pady=(0, 24))

        status_lbl = tk.Label(card, text="Revthon Engine Running [OK]", font=("Consolas", 10), fg=CRIMSON, bg="#10131a", padx=12, pady=6)
        status_lbl.pack(pady=(0, 24))

        def _handle_click():
            if on_action:
                on_action()
            status_lbl.config(text="Action Triggered Successfully!")

        btn = tk.Button(
            card, text="EXECUTE", font=("Segoe UI", 11, "bold"),
            bg=CRIMSON, fg="#ffffff", activebackground=CRIMSON_HOVER, activeforeground="#ffffff",
            relief="flat", bd=0, padx=24, pady=8, cursor="hand2", command=_handle_click
        )
        btn.pack()

        root.mainloop()
        return True
