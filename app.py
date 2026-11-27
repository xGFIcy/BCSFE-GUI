import customtkinter as ctk
from tabs.tab_orbs import OrbsTab
from tkinter import filedialog, messagebox
from pathlib import Path
from core_adapter import SaveManager
from tabs.tab_account import AccountTab
from tabs.tab_resources import ResourcesTab
from tabs.tab_items import ItemsTab
from tabs.tab_cats import CatsTab
from tabs.tab_stages import StagesTab
from tabs.tab_facilities import FacilitiesTab
from i18n import t, get_lang, set_lang, LANG_DISPLAY_TO_CODE, CODE_TO_LANG_DISPLAY

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class BCSFEApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(t("app_title"))
        self.geometry("760x600")
        self.manager = SaveManager()
        self.current_source_name: str | None = None

        self._build_ui()

    def _build_ui(self):
        # 頂部狀態、語言切換與匯出列
        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", padx=16, pady=(14, 6))

        self.file_label = ctk.CTkLabel(
            top_bar, text=t("no_save_loaded"), font=ctk.CTkFont(weight="bold"), anchor="w"
        )
        self.file_label.pack(side="left", fill="x", expand=True, padx=(14, 6), pady=10)

        self.export_btn = ctk.CTkButton(
            top_bar, text=t("export_btn"), width=130, state="disabled", command=self.export_save
        )
        self.export_btn.pack(side="right", padx=(6, 12), pady=10)

        self.lang_var = ctk.StringVar(value=CODE_TO_LANG_DISPLAY.get(get_lang(), "繁體中文"))
        self.lang_menu = ctk.CTkOptionMenu(
            top_bar,
            values=list(LANG_DISPLAY_TO_CODE.keys()),
            variable=self.lang_var,
            width=105,
            command=self._on_language_change,
        )
        self.lang_menu.pack(side="right", padx=(6, 0), pady=10)

        # 主分頁容器
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=6)

        self._tab_keys = [
            "tab_save",
            "tab_basic",
            "tab_items",
            "tab_cats",
            "tab_stages",
            "tab_facilities",
            "tab_orbs",
        ]
        t_acc = self.tabs.add(t("tab_save"))
        t_res = self.tabs.add(t("tab_basic"))
        t_itm = self.tabs.add(t("tab_items"))
        t_cat = self.tabs.add(t("tab_cats"))
        t_stg = self.tabs.add(t("tab_stages"))
        t_fac = self.tabs.add(t("tab_facilities"))
        t_orb = self.tabs.add(t("tab_orbs"))

        self.account_tab = AccountTab(t_acc, self)
        self.account_tab.pack(fill="both", expand=True)

        self.resources_tab = ResourcesTab(t_res, self)
        self.resources_tab.pack(fill="both", expand=True)

        self.items_tab = ItemsTab(t_itm, self)
        self.items_tab.pack(fill="both", expand=True)

        self.cats_tab = CatsTab(t_cat, self)
        self.cats_tab.pack(fill="both", expand=True)

        self.stages_tab = StagesTab(t_stg, self)
        self.stages_tab.pack(fill="both", expand=True)

        self.facilities_tab = FacilitiesTab(t_fac, self)
        self.facilities_tab.pack(fill="both", expand=True)

        self.orbs_tab = OrbsTab(t_orb, self)
        self.orbs_tab.pack(fill="both", expand=True)

        # 底部狀態列
        self.status_label = ctk.CTkLabel(self, text=t("status_ready"), text_color="gray")
        self.status_label.pack(pady=(0, 10))

    def _on_language_change(self, selected_display: str):
        new_code = LANG_DISPLAY_TO_CODE.get(selected_display, "zh-TW")
        if new_code == get_lang():
            return

        # 記錄切換前停留的分頁索引
        current_tab_name = self.tabs.get()
        old_tab_names = [t(k) for k in self._tab_keys]
        tab_idx = old_tab_names.index(current_tab_name) if current_tab_name in old_tab_names else 0

        set_lang(new_code)
        self.title(t("app_title"))

        for widget in self.winfo_children():
            widget.destroy()

        self._build_ui()

        # 恢復原本停留的分頁
        new_tab_name = t(self._tab_keys[tab_idx])
        self.tabs.set(new_tab_name)

        # 若已載入存檔，重新整理各分頁資料與頂部資訊列
        if self.current_source_name is not None and getattr(self.manager, "save_file", None) is not None:
            self.on_save_loaded(self.current_source_name)

    def set_status(self, text: str):
        self.status_label.configure(text=text)

    def on_save_loaded(self, source_name: str):
        self.current_source_name = source_name
        info = self.manager.get_account_info()
        self.file_label.configure(
            text=t("file_info_fmt", source=source_name, cc=info["cc"], rank=info["user_rank"])
        )
        self.account_tab.refresh_from_save()
        self.cats_tab.refresh_cat_catalog()
        self.orbs_tab.refresh_from_save()
        self.export_btn.configure(state="normal")
        self.resources_tab.refresh_from_save()
        self.items_tab.refresh_from_save()
        self.facilities_tab.refresh_from_save()
        self.set_status(t("status_loaded"))

    def sync_resources_to_manager(self):
        """匯出或上傳前自動同步基本資源欄位的最新輸入"""
        self.resources_tab.apply_values()

    def export_save(self):
        out_path = filedialog.asksaveasfilename(title=t("save_dialog_title"), initialfile="SAVE_DATA")
        if not out_path:
            return
        try:
            self.sync_resources_to_manager()
            self.manager.save_local(out_path)
            self.set_status(t("status_exported", name=Path(out_path).name))
            messagebox.showinfo(t("export_ok_title"), t("export_ok_msg", path=out_path))
        except Exception as e:
            messagebox.showerror(t("export_err_title"), str(e))


if __name__ == "__main__":
    app = BCSFEApp()
    app.mainloop()