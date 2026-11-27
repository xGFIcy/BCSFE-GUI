import re
import customtkinter as ctk
from tkinter import messagebox
from i18n import t, get_lang

ORB_EFFECT_EN = {
    "提升傷害": "Attack Up",
    "減輕傷害": "Resist",
    "善於攻擊": "Strong Against",
    "超大傷害": "Massive Damage",
    "極度傷害": "Insane Damage",
    "很耐打": "Tough",
    "超級耐打": "Insanely Tough",
    "死亡後復活": "Survive",
    "波浪傷害減輕": "Wave Resist",
    "烈波傷害減輕": "Surge Resist",
    "擊退無效": "Knockback Immune",
    "緩速無效": "Slow Immune",
    "暫停無效": "Freeze Immune",
    "降攻無效": "Weaken Immune",
    "傳送無效": "Warp Immune",
    "詛咒無效": "Curse Immune",
    "毒擊無效": "Toxic Immune",
    "基本體力提升": "Defense Up",
    "基本攻擊力提升": "Attack Up (Base)",
    "移動速度提升": "Move Speed Up",
    "生產成本減少": "Cost Down",
    "冷卻時間減少": "Research Up",
}

ORB_TRAIT_EN = {
    "紅": "Red",
    "紅色敵人": "Red",
    "浮": "Floating",
    "漂浮敵人": "Floating",
    "黑": "Black",
    "黑色敵人": "Black",
    "鋼鐵": "Metal",
    "鋼鐵敵人": "Metal",
    "天使": "Angel",
    "異星": "Alien",
    "異星戰士": "Alien",
    "不死": "Zombie",
    "不死生物": "Zombie",
    "古代": "Relic",
    "古代種": "Relic",
    "惡魔": "Aku",
    "無屬性": "Traitless",
    "白": "Traitless",
}


def _format_orb_name(raw_name: str) -> str:
    """當介面切換為英文時，將中文格式（如：提升傷害紅 【D】）轉為英文顯示"""
    if get_lang() != "en":
        return raw_name

    name = raw_name.strip()
    grade = ""
    m = re.search(r"[【\[]([A-Za-z]+)[】\]]", name)
    if m:
        grade = f" [{m.group(1)}]"
        name = name[: m.start()].strip()

    effect_en = ""
    for zh_eff in sorted(ORB_EFFECT_EN.keys(), key=len, reverse=True):
        if name.startswith(zh_eff):
            effect_en = ORB_EFFECT_EN[zh_eff]
            name = name[len(zh_eff) :].strip()
            break

    trait_en = ""
    for zh_tr in sorted(ORB_TRAIT_EN.keys(), key=len, reverse=True):
        if zh_tr in name:
            trait_en = ORB_TRAIT_EN[zh_tr]
            break

    if effect_en and trait_en:
        return f"{effect_en} - {trait_en}{grade}"
    if effect_en:
        return f"{effect_en}{grade}"
    return raw_name


class OrbsTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.all_orbs_cache: list[dict] = []
        self.edited_values: dict[int, int] = {}
        self.visible_entries: dict[int, ctk.CTkEntry] = {}
        self._build()

    def _build(self):
        top_box = ctk.CTkFrame(self)
        top_box.pack(fill="x", padx=12, pady=(10, 6))

        title_row = ctk.CTkFrame(top_box, fg_color="transparent")
        title_row.pack(fill="x", padx=14, pady=(10, 4))
        ctk.CTkLabel(title_row, text=t("orb_title"), font=ctk.CTkFont(size=15, weight="bold")).pack(
            side="left"
        )

        ctk.CTkButton(
            title_row,
            text=t("orb_set_99_btn"),
            width=165,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=lambda: self._batch_set(99),
        ).pack(side="right", padx=(6, 0))

        ctk.CTkButton(
            title_row,
            text=t("orb_set_0_btn"),
            width=115,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=lambda: self._batch_set(0),
        ).pack(side="right")

        filter_row = ctk.CTkFrame(top_box, fg_color="transparent")
        filter_row.pack(fill="x", padx=14, pady=(4, 10))
        ctk.CTkLabel(filter_row, text=t("orb_search_label")).pack(side="left")
        self.search_entry = ctk.CTkEntry(filter_row, placeholder_text=t("orb_search_ph"))
        self.search_entry.pack(side="left", fill="x", expand=True, padx=8)
        self.search_entry.bind("<KeyRelease>", lambda _e: self._render_list())

        self.only_owned_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            filter_row,
            text=t("orb_only_owned_chk"),
            variable=self.only_owned_var,
            command=self._render_list,
        ).pack(side="right")

        self.scroll_list = ctk.CTkScrollableFrame(self)
        self.scroll_list.pack(fill="both", expand=True, padx=12, pady=6)

        ctk.CTkButton(
            self,
            text=t("orb_save_btn"),
            height=38,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._save_orbs,
        ).pack(fill="x", padx=12, pady=(6, 12))

    def refresh_from_save(self):
        try:
            self.all_orbs_cache = self.app.manager.get_talent_orbs() or []
            self.edited_values = {item["id"]: item["value"] for item in self.all_orbs_cache}
            self._render_list()
        except Exception as e:
            for w in self.scroll_list.winfo_children():
                w.destroy()
            ctk.CTkLabel(self.scroll_list, text=t("orb_load_err_fmt", err=e), text_color="#EF4444").pack(pady=20)

    def _sync_visible_entries_to_cache(self):
        for oid, ent in self.visible_entries.items():
            raw = ent.get().strip()
            if raw.isdigit():
                self.edited_values[oid] = int(raw)

    def _render_list(self):
        self._sync_visible_entries_to_cache()
        for w in self.scroll_list.winfo_children():
            w.destroy()
        self.visible_entries.clear()

        kw = self.search_entry.get().strip().lower()
        only_owned = self.only_owned_var.get()

        matched = []
        for item in (self.all_orbs_cache or []):
            oid = item["id"]
            cur_val = self.edited_values.get(oid, item["value"])
            if only_owned and cur_val <= 0:
                continue
            disp_name = _format_orb_name(item["name"])
            if (
                kw
                and kw not in str(oid)
                and kw not in item["name"].lower()
                and kw not in disp_name.lower()
            ):
                continue
            matched.append((item, disp_name, cur_val))

        if not matched:
            ctk.CTkLabel(self.scroll_list, text=t("orb_empty_match"), text_color="gray").pack(pady=20)
            return

        for item, disp_name, cur_val in matched:
            oid = item["id"]
            row = ctk.CTkFrame(self.scroll_list, fg_color="transparent")
            row.pack(fill="x", padx=6, pady=3)

            ctk.CTkLabel(row, text=f"[{oid:03d}] {disp_name}", anchor="w").pack(side="left", fill="x", expand=True)

            ent = ctk.CTkEntry(row, width=75)
            ent.insert(0, str(cur_val))
            ent.pack(side="right", padx=(6, 0))
            self.visible_entries[oid] = ent

    def _batch_set(self, target_val: int):
        if not self.all_orbs_cache:
            messagebox.showwarning(t("itm_not_loaded_title"), t("itm_not_loaded_msg"))
            return
        for item in self.all_orbs_cache:
            self.edited_values[item["id"]] = target_val
        self._render_list()

    def _save_orbs(self):
        try:
            self._sync_visible_entries_to_cache()
            self.app.manager.update_talent_orbs(self.edited_values)
            messagebox.showinfo(t("dlg_done"), t("orb_save_ok"))
        except Exception as e:
            messagebox.showerror(t("dlg_apply_fail"), str(e))
