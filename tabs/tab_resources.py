import customtkinter as ctk
from tkinter import messagebox
from i18n import t


class ResourcesTab(ctk.CTkScrollableFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.entries: dict[str, ctk.CTkEntry] = {}
        self._build()

    def _build(self):
        fields = [
            ("catfood", t("res_catfood")),
            ("xp", t("res_xp")),
            ("np", t("res_np")),
            ("leadership", t("res_leadership")),
            ("normal_tickets", t("res_normal_tickets")),
            ("rare_tickets", t("res_rare_tickets")),
            ("platinum_tickets", t("res_platinum_tickets")),
            ("platinum_shards", t("res_platinum_shards")),
            ("legend_tickets", t("res_legend_tickets")),
        ]

        for idx, (key, label_text) in enumerate(fields):
            ctk.CTkLabel(self, text=label_text).grid(row=idx, column=0, padx=14, pady=9, sticky="w")
            entry = ctk.CTkEntry(self, width=220, placeholder_text=t("res_load_first_ph"))
            entry.grid(row=idx, column=1, padx=14, pady=9, sticky="e")
            self.entries[key] = entry

        self.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(self, text=t("res_apply_btn"), height=38, command=self.apply_values).grid(
            row=len(fields), column=0, columnspan=2, padx=14, pady=16, sticky="ew"
        )

    def refresh_from_save(self):
        data = self.app.manager.get_basic_resources()
        for key, val in data.items():
            if key in self.entries:
                self.entries[key].delete(0, "end")
                self.entries[key].insert(0, str(val))

    def apply_values(self):
        try:
            values = {k: int(e.get().strip() or 0) for k, e in self.entries.items()}
            self.app.manager.update_basic_resources(values)
            self.app.set_status(t("res_updated_status"))
        except ValueError:
            messagebox.showerror(t("dlg_fmt_err"), t("res_int_only_msg"))
        except Exception as e:
            messagebox.showerror(t("dlg_apply_fail"), str(e))