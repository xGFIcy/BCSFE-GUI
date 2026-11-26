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

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class BCSFEApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("BCSFE-GUI v1.0.0-beta  |  貓咪大戰爭存檔編輯器GUI")
        self.geometry("760x600")
        self.manager = SaveManager()

        self._build_ui()

    def _build_ui(self):
        # 頂部狀態與匯出列
        top_bar = ctk.CTkFrame(self)
        top_bar.pack(fill="x", padx=16, pady=(14, 6))

        self.file_label = ctk.CTkLabel(
            top_bar, text="尚未載入存檔", font=ctk.CTkFont(weight="bold"), anchor="w"
        )
        self.file_label.pack(side="left", fill="x", expand=True, padx=14, pady=10)

        self.export_btn = ctk.CTkButton(
            top_bar, text="匯出本地存檔", width=130, state="disabled", command=self.export_save
        )
        self.export_btn.pack(side="right", padx=12, pady=10)

        # 主分頁容器
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=6)

        t_acc = self.tabs.add("存檔與引繼")
        t_res = self.tabs.add("基本資源")
        t_itm = self.tabs.add("道具與素材")
        t_cat = self.tabs.add("貓咪軍團")
        t_stg = self.tabs.add("關卡與寶物")
        t_fac = self.tabs.add("探險與貓咪砲")
        t_orb = self.tabs.add("本能玉")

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
        self.status_label = ctk.CTkLabel(self, text="準備就緒 — 請先載入本地存檔或輸入引繼碼", text_color="gray")
        self.status_label.pack(pady=(0, 10))

    def set_status(self, text: str):
        self.status_label.configure(text=text)

    def on_save_loaded(self, source_name: str):
        info = self.manager.get_account_info()
        self.file_label.configure(
            text=f"{source_name}  |  地區: {info['cc']}  |  等級排行: {info['user_rank']}"
        )
        self.account_tab.refresh_from_save()
        self.cats_tab.refresh_cat_catalog()
        self.orbs_tab.refresh_from_save()
        self.export_btn.configure(state="normal")
        self.resources_tab.refresh_from_save()
        self.items_tab.refresh_from_save()
        self.facilities_tab.refresh_from_save()
        self.set_status("存檔載入成功，可切換分頁進行修改")

    def sync_resources_to_manager(self):
        """匯出或上傳前自動同步基本資源欄位的最新輸入"""
        self.resources_tab.apply_values()

    def export_save(self):
        out_path = filedialog.asksaveasfilename(title="另存修改後的存檔", initialfile="SAVE_DATA")
        if not out_path:
            return
        try:
            self.sync_resources_to_manager()
            self.manager.save_local(out_path)
            self.set_status(f"已匯出存檔：{Path(out_path).name}")
            messagebox.showinfo("匯出成功", f"已儲存至：\n{out_path}")
        except Exception as e:
            messagebox.showerror("匯出失敗", str(e))


if __name__ == "__main__":
    app = BCSFEApp()
    app.mainloop()