import customtkinter as ctk
from tkinter import messagebox
from i18n import t


class StagesTab(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self._build()

    def _build(self):
        box1 = ctk.CTkFrame(self)
        box1.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(box1, text=t("stg_main_title"), font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(12, 6)
        )
        ctk.CTkLabel(
            box1, text=t("stg_main_desc"), text_color="gray"
        ).pack(anchor="w", padx=14, pady=(0, 10))

        ctk.CTkButton(box1, text=t("stg_main_btn"), height=38, command=self._clear_story).pack(
            fill="x", padx=14, pady=(0, 14)
        )

        box2 = ctk.CTkFrame(self)
        box2.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(box2, text=t("stg_sub_title"), font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=14, pady=(12, 8)
        )

        groups = [
            (t("stg_sol_btn"), "event_stages"),
            (t("stg_ul_btn"), "uncanny"),
            (t("stg_zl_btn"), "zero_legends"),
            (t("stg_aku_btn"), "aku"),
        ]
        for label, attr in groups:
            ctk.CTkButton(box2, text=label, height=34, command=lambda a=attr, l=label: self._clear_group(a, l)).pack(
                fill="x", padx=14, pady=5
            )
        ctk.CTkLabel(box2, text="", height=4).pack()

    def _clear_story(self):
        try:
            self.app.manager.clear_all_story_and_treasures(3)
            messagebox.showinfo(t("dlg_done"), t("stg_main_ok"))
        except Exception as e:
            messagebox.showerror(t("dlg_exec_fail"), str(e))

    def _clear_group(self, attr: str, label: str):
        try:
            self.app.manager.clear_chapter_group(attr, stars=4)
            messagebox.showinfo(t("dlg_done"), t("stg_group_ok_fmt", label=label))
        except Exception as e:
            messagebox.showerror(t("dlg_exec_fail"), str(e))