import inspect
from pathlib import Path
from typing import Any
from bcsfe import core


def _smart_call(func, sf: core.SaveFile, *args, **kwargs):
    """自動偵測 bcsfe 方法是否需要傳入 save_file 參數"""
    sig = inspect.signature(func)
    params = list(sig.parameters.keys())
    if params and params[0] in ("save_file", "sf"):
        return func(sf, *args, **kwargs)
    return func(*args, **kwargs)


class SaveManager:
    """統一封裝 bcsfe 3.6.0 的存檔與伺服器操作"""

    def __init__(self):
        self.save_file: core.SaveFile | None = None
        self.current_path: Path | None = None
        if hasattr(core, "core_data") and hasattr(core.core_data, "init_data"):
            try:
                core.core_data.init_data()
            except Exception:
                pass

    def _require_save(self) -> core.SaveFile:
        if self.save_file is None:
            raise ValueError("尚未載入任何存檔，請先讀取本地存檔或透過引繼碼下載。")
        return self.save_file

    # ================= 1. 存檔與引繼碼 =================
    def get_account_meta(self) -> dict[str, str]:
        """從已載入的存檔中讀取真實的地區代碼與遊戲版本號"""
        sf = self._require_save()
        cc_str = "tw"
        if hasattr(sf, "cc") and sf.cc is not None:
            cc_str = str(getattr(sf.cc, "value", sf.cc)).lower().strip()
            if "." in cc_str:
                cc_str = cc_str.split(".")[-1]

        gv_str = ""
        if hasattr(sf, "game_version") and sf.game_version is not None:
            if hasattr(sf.game_version, "to_string"):
                gv_str = sf.game_version.to_string()
            else:
                gv_str = str(sf.game_version)

        return {"cc": cc_str, "gv": gv_str}
    def load_local(self, file_path: str | Path) -> None:
        path = Path(file_path)
        data = core.Data.from_file(core.Path(str(path)))
        self.save_file = core.SaveFile(data)
        self.current_path = path

    def save_local(self, out_path: str | Path) -> None:
        sf = self._require_save()
        sf.to_file(core.Path(str(out_path)))

    def download_from_codes(
        self, transfer_code: str, confirmation_code: str, cc_str: str = "tw", gv_str: str = "15.7.0"
    ) -> None:
        cc = core.CountryCode.from_code(cc_str.lower().strip())
        gv = core.GameVersion.from_string(gv_str.strip())
        result = core.ServerHandler.from_codes(
            transfer_code.strip(), confirmation_code.strip(), cc, gv
        )
        if not isinstance(result, tuple) or result[0] is None:
            raise RuntimeError("引繼碼下載失敗，請確認引繼碼、認證碼、地區代碼與遊戲版本是否正確。")

        handler = result[0]
        if not isinstance(handler.save_file, core.SaveFile):
            raise RuntimeError("未能從伺服器回應中解析出存檔資料。")

        self.save_file = handler.save_file
        self.current_path = None
    def upload_for_codes(self) -> tuple[str, str]:
        """將目前記憶體中的存檔上傳至官方伺服器，並取得新的引繼碼與認證碼"""
        sf = self._require_save()
        handler = core.ServerHandler(sf)
        codes = handler.get_codes()
        if not codes or len(codes) < 2:
            raise RuntimeError("上傳失敗，伺服器未回傳完整的引繼碼與認證碼。")
        tc, cc = str(codes[0]), str(codes[1])
        # 同步更新存檔物件內的代碼記錄
        sf.transfer_code = tc
        sf.confirmation_code = cc
        return tc, cc

    def get_new_inquiry_code(self) -> str:
        sf = self._require_save()
        handler = core.ServerHandler(sf)
        new_code = handler.get_new_inquiry_code()
        if not new_code:
            raise RuntimeError("取得新查詢碼失敗。")
        return str(new_code)

    def get_account_info(self) -> dict[str, Any]:
        sf = self._require_save()
        cc_str = "未知"
        try:
            cc_obj = sf.detect_cc()
            cc_str = cc_obj.get_code() if hasattr(cc_obj, "get_code") else str(cc_obj)
        except Exception:
            pass

        inquiry_code = getattr(sf, "inquiry_code", "") or "未知"
        return {
            "user_rank": sf.calculate_user_rank(),
            "inquiry_code": str(inquiry_code),
            "cc": cc_str,
        }

    # ================= 2. 基本資源 =================
    def get_basic_resources(self) -> dict[str, int]:
        sf = self._require_save()
        return {
            "catfood": sf.get_catfood(),
            "xp": sf.get_xp(),
            "np": sf.get_np(),
            "leadership": sf.get_leadership(),
            "normal_tickets": sf.get_normal_tickets(),
            "rare_tickets": sf.get_rare_tickets(),
            "platinum_tickets": sf.get_platinum_tickets(),
            "platinum_shards": sf.get_platinum_shards(),
            "legend_tickets": sf.get_legend_tickets(),
        }

    def update_basic_resources(self, values: dict[str, int]) -> None:
        sf = self._require_save()
        setters = {
            "catfood": sf.set_catfood,
            "xp": sf.set_xp,
            "np": sf.set_np,
            "leadership": sf.set_leadership,
            "normal_tickets": sf.set_normal_tickets,
            "rare_tickets": sf.set_rare_tickets,
            "platinum_tickets": sf.set_platinum_tickets,
            "platinum_shards": sf.set_platinum_shards,
            "legend_tickets": sf.set_legend_tickets,
        }
        for k, v in values.items():
            if k in setters:
                setters[k](int(v))

    # ================= 3. 道具與素材（支援逐項物件與數值讀寫） =================
    def get_detailed_items(self) -> dict[str, list[int]]:
        """讀取所有分類道具的目前真實數量列表"""
        sf = self._require_save()

        battle: list[int] = []
        if hasattr(sf, "battle_items") and hasattr(sf.battle_items, "items"):
            for item in sf.battle_items.items:
                val = getattr(item, "amount", item)
                battle.append(int(val))

        catfruit = [int(x) for x in sf.catfruit] if hasattr(sf, "catfruit") else []
        catseyes = [int(x) for x in sf.catseyes] if hasattr(sf, "catseyes") else []
        catamins = [int(x) for x in sf.catamins] if hasattr(sf, "catamins") else []

        base_mats: list[int] = []
        if hasattr(sf, "ototo") and hasattr(sf.ototo, "base_materials"):
            mats = sf.ototo.base_materials.materials
            for m in mats[:8]:
                val = getattr(m, "amount", m)
                base_mats.append(int(val))

        return {
            "battle_items": battle,
            "catfruit": catfruit,
            "catseyes": catseyes,
            "catamins": catamins,
            "base_materials": base_mats,
        }

    def update_detailed_items(self, category: str, values: list[int]) -> None:
        """將逐項修改後的數字寫回 SaveFile 對應物件或陣列"""
        sf = self._require_save()

        if category == "battle_items":
            items = sf.battle_items.items
            for i in range(min(len(items), len(values))):
                val = int(values[i])
                if hasattr(items[i], "amount"):
                    items[i].amount = val
                    if val > 0 and hasattr(items[i], "unlocked"):
                        items[i].unlocked = True
                else:
                    items[i] = val

        elif category == "base_materials":
            mats = sf.ototo.base_materials.materials
            for i in range(min(len(mats), len(values))):
                val = int(values[i])
                if hasattr(mats[i], "amount"):
                    mats[i].amount = val
                else:
                    mats[i] = val

        elif category in ("catfruit", "catseyes", "catamins"):
            target = getattr(sf, category)
            for i in range(min(len(target), len(values))):
                target[i] = int(values[i])
        else:
            raise ValueError(f"未知的道具分類：{category}")

    # ================= 4. 貓咪管理 =================
    def get_all_cat_names(self) -> list[dict[str, Any]]:
        """取得所有貓咪的 ID 與名稱列表供搜尋使用"""
        sf = self._require_save()
        cats = getattr(sf.cats, "cats", [])
        result: list[dict[str, Any]] = []
        for c in cats:
            cid = int(getattr(c, "id", 0))
            names = getattr(c, "names", None)
            if not names and hasattr(core.Cat, "get_names"):
                try:
                    names = core.Cat.get_names(cid, sf)
                except Exception:
                    names = None
            display_name = " / ".join(n for n in (names or []) if n) or f"貓咪 #{cid}"
            result.append({
                "id": cid,
                "name": display_name,
                "unlocked": bool(getattr(c, "unlocked", 0)),
            })
        return result

    def unlock_all_cats(self) -> int:
        sf = self._require_save()
        cats = getattr(sf.cats, "cats", [])
        count = 0
        for c in cats:
            if hasattr(c, "unlocked"):
                c.unlocked = 1
                count += 1
            if hasattr(c, "gatya_seen"):
                c.gatya_seen = 1
        return count

    def set_all_cats_level(self, base: int, plus: int) -> None:
        sf = self._require_save()
        cats = getattr(sf.cats, "cats", [])
        for c in cats:
            if hasattr(c, "upgrade") and c.upgrade is not None:
                c.upgrade.base = max(0, int(base) - 1)
                c.upgrade.plus = max(0, int(plus))

    def set_all_cats_form(self, form_index: int) -> None:
        """0=一階, 1=二階, 2=三階, 3=四階"""
        sf = self._require_save()
        cats = getattr(sf.cats, "cats", [])
        for c in cats:
            if hasattr(c, "current_form"):
                c.current_form = int(form_index)
            if hasattr(c, "unlocked_forms"):
                c.unlocked_forms = max(int(getattr(c, "unlocked_forms", 0)), int(form_index))
            if form_index >= 3 and hasattr(c, "fourth_form"):
                c.fourth_form = 1

    def get_single_cat(self, cat_id: int) -> dict[str, Any]:
        """讀取指定 ID 貓咪的詳細狀態、名稱與本能"""
        sf = self._require_save()
        cats = getattr(sf.cats, "cats", [])
        target = next((c for c in cats if getattr(c, "id", -1) == cat_id), None)
        if target is None:
            raise ValueError(f"找不到編號為 {cat_id} 的貓咪（有效範圍 0 ~ {len(cats) - 1}）。")

        names = getattr(target, "names", None)
        if not names and hasattr(core.Cat, "get_names"):
            try:
                names = core.Cat.get_names(cat_id, sf)
            except Exception:
                names = None
        display_name = " / ".join(n for n in (names or []) if n) or f"貓咪 #{cat_id}"

        base_lv = (int(target.upgrade.base) + 1) if getattr(target, "upgrade", None) else 1
        plus_lv = int(target.upgrade.plus) if getattr(target, "upgrade", None) else 0
        form = int(getattr(target, "current_form", 0))
        unlocked = bool(getattr(target, "unlocked", 0))

        talents_info: list[dict[str, Any]] = []
        talents = getattr(target, "talents", None)
        if talents:
            for idx, t in enumerate(talents):
                t_id = getattr(t, "id", idx)
                t_lv = getattr(t, "level", getattr(t, "lv", 0))
                t_max = getattr(t, "max_level", getattr(t, "max_lv", 10))
                t_name = getattr(t, "name", f"本能 #{t_id}")
                talents_info.append({
                    "index": idx,
                    "id": int(t_id),
                    "name": str(t_name),
                    "level": int(t_lv),
                    "max_level": int(t_max) if int(t_max) > 0 else 10,
                })

        return {
            "id": cat_id,
            "name": display_name,
            "unlocked": unlocked,
            "base": base_lv,
            "plus": plus_lv,
            "form": form,
            "talents": talents_info,
        }

    def update_single_cat(
        self,
        cat_id: int,
        unlocked: bool,
        base: int,
        plus: int,
        form: int,
        talent_levels: list[int] | None = None,
    ) -> None:
        """修改指定 ID 貓咪的解鎖、等級、進化形態與本能等級"""
        sf = self._require_save()
        cats = getattr(sf.cats, "cats", [])
        target = next((c for c in cats if getattr(c, "id", -1) == cat_id), None)
        if target is None:
            raise ValueError(f"找不到編號為 {cat_id} 的貓咪。")

        if hasattr(target, "unlocked"):
            target.unlocked = 1 if unlocked else 0
        if unlocked and hasattr(target, "gatya_seen"):
            target.gatya_seen = 1
        if getattr(target, "upgrade", None) is not None:
            target.upgrade.base = max(0, int(base) - 1)
            target.upgrade.plus = max(0, int(plus))
        if hasattr(target, "current_form"):
            target.current_form = int(form)
        if hasattr(target, "unlocked_forms"):
            target.unlocked_forms = max(int(getattr(target, "unlocked_forms", 0)), int(form))
        if int(form) >= 3 and hasattr(target, "fourth_form"):
            target.fourth_form = 1

        if talent_levels is not None and getattr(target, "talents", None):
            for idx, new_lv in enumerate(talent_levels):
                if idx < len(target.talents):
                    t = target.talents[idx]
                    if hasattr(t, "level"):
                        t.level = max(0, int(new_lv))
                    elif hasattr(t, "lv"):
                        t.lv = max(0, int(new_lv))
    # ================= 5. 關卡與寶物 =================
    def clear_all_story_and_treasures(self, treasure_lv: int = 3) -> None:
        sf = self._require_save()
        if not hasattr(sf, "story"):
            raise AttributeError("存檔中找不到 story 模組")

        _smart_call(sf.story.clear_tutorial, sf)
        for chap in sf.story.chapters:
            if hasattr(chap, "stages"):
                for stage in chap.stages:
                    if hasattr(stage, "clear_times"):
                        stage.clear_times = max(int(stage.clear_times), 1)
            if hasattr(chap, "treasures"):
                for i in range(len(chap.treasures)):
                    chap.treasures[i] = int(treasure_lv)

    def _mark_chapter_cleared(self, obj: Any, stars: int = 4) -> None:
        if isinstance(obj, list):
            for item in obj:
                self._mark_chapter_cleared(item, stars)
            return

        if hasattr(obj, "stars"):
            obj.stars = max(int(obj.stars), int(stars))
        if hasattr(obj, "clear_times"):
            obj.clear_times = max(int(obj.clear_times), 1)
        if hasattr(obj, "clear_amount"):
            obj.clear_amount = max(int(obj.clear_amount), 1)

        for child_attr in ("chapters", "stages", "subchapters", "maps"):
            child = getattr(obj, child_attr, None)
            if isinstance(child, list):
                self._mark_chapter_cleared(child, stars)

    def clear_chapter_group(self, attr_name: str, stars: int = 4) -> None:
        sf = self._require_save()
        group = getattr(sf, attr_name, None)
        if group is None:
            raise AttributeError(f"存檔物件中找不到 {attr_name}")
        self._mark_chapter_cleared(group, stars=stars)
# ================= 6. 加碼多多、貓咪砲與帳號修復 =================
    def _get_cannon_levels_list(self, cannon_obj: Any) -> list[int] | None:
        """自動尋找 Cannon 物件內存放等級的 list 屬性"""
        for attr in ("levels", "parts", "upgrade_levels", "cannon_levels"):
            val = getattr(cannon_obj, attr, None)
            if isinstance(val, list):
                return val
        for val in vars(cannon_obj).values():
            if isinstance(val, list):
                return val
        return None

    def get_ototo_and_gamatoto(self) -> dict[str, Any]:
        """讀取加碼多多與貓咪砲/工程師狀態（內部為 0-indexed，顯示時 +1 轉為遊戲真實等級）"""
        sf = self._require_save()
        g_xp = int(getattr(sf.gamatoto, "xp", 0)) if hasattr(sf, "gamatoto") else 0
        g_sec = float(getattr(sf.gamatoto, "remaining_seconds", 0.0)) if hasattr(sf, "gamatoto") else 0.0
        engineers = int(getattr(sf.ototo, "engineers", 1)) if hasattr(sf, "ototo") else 1

        cannon_levels: list[list[int]] = []
        if hasattr(sf, "ototo") and hasattr(sf.ototo, "cannons"):
            c_dict = getattr(sf.ototo.cannons, "cannons", {})
            for idx in sorted(c_dict.keys()):
                lvl_list = self._get_cannon_levels_list(c_dict[idx]) or []
                cannon_levels.append([int(p) + 1 for p in lvl_list])

        return {
            "gamatoto_xp": g_xp,
            "gamatoto_seconds": g_sec,
            "engineers": engineers,
            "cannons": cannon_levels,
        }

    def update_gamatoto(self, xp: int, finish_now: bool = False, fill_legend_helpers: bool = False) -> None:
        """修改加碼多多經驗值、立即完成探險，或補滿傳說隊員"""
        sf = self._require_save()
        if not hasattr(sf, "gamatoto"):
            raise AttributeError("存檔中找不到 gamatoto 模組")
        sf.gamatoto.xp = int(xp)
        if finish_now and hasattr(sf.gamatoto, "remaining_seconds"):
            sf.gamatoto.remaining_seconds = 0.0
        if fill_legend_helpers and hasattr(sf.gamatoto, "helpers"):
            helpers = getattr(sf.gamatoto.helpers, "helpers", [])
            legend_ids = [116, 117, 118, 119, 120, 121, 122, 123, 124, 125]
            for i in range(min(10, len(helpers))):
                if hasattr(helpers[i], "id"):
                    helpers[i].id = legend_ids[i]

    def update_ototo_cannons(self, engineers: int, cannon_levels: list[list[int]]) -> None:
        """更新工程師人數與各座貓咪砲的 [砲身, 砲台, 裝飾] 等級（寫入前 -1 轉回 0-indexed）"""
        sf = self._require_save()
        if not hasattr(sf, "ototo"):
            raise AttributeError("存檔中找不到 ototo 模組")
        sf.ototo.engineers = max(1, min(5, int(engineers)))

        c_dict = getattr(sf.ototo.cannons, "cannons", {})
        for idx, levels in enumerate(cannon_levels):
            if idx in c_dict:
                cannon = c_dict[idx]
                if hasattr(cannon, "state") and any(lv > 1 for lv in levels):
                    cannon.state = max(int(getattr(cannon, "state", 0)), 3)
                lvl_list = self._get_cannon_levels_list(cannon)
                if lvl_list is not None:
                    for p_i in range(min(len(lvl_list), len(levels))):
                        lvl_list[p_i] = max(0, int(levels[p_i]) - 1)

    def _set_num_attr(self, obj: Any, attr: str, target_val: float | int) -> None:
        """安全設定數值或時間戳記屬性，保留原始資料型別 (int / float / 包裝物件)"""
        if not hasattr(obj, attr):
            return
        cur = getattr(obj, attr)
        if isinstance(cur, bool):
            return
        if isinstance(cur, int):
            setattr(obj, attr, int(target_val))
        elif isinstance(cur, float):
            setattr(obj, attr, float(target_val))
        elif hasattr(cur, "value"):
            cur.value = type(cur.value)(target_val)

    def fix_time_errors(self) -> None:
        """清除時間變更懲罰 (HGT00 / 能量無法恢復異常)"""
        sf = self._require_save()

        # 1. 清除時間懲罰與累積異常時間
        for attr in (
            "energy_penalty_timestamp",
            "time_since_time_check_cumulative",
            "time_since_check",
            "reward_remaining_time",
        ):
            self._set_num_attr(sf, attr, 0)

        # 2. 取得目前存檔基準時間戳記，並將各項檢查紀錄對齊基準時間（避免時間倒流判定）
        base_ts = 0.0
        for ref_attr in ("server_timestamp", "timestamp", "g_servertimestamp", "g_timestamp"):
            if hasattr(sf, ref_attr):
                val = getattr(sf, ref_attr)
                num = val.value if hasattr(val, "value") else val
                if isinstance(num, (int, float)) and num > 0:
                    base_ts = float(num)
                    break

        for sync_attr in (
            "last_checked_energy_recovery_time",
            "last_checked_expedition_time",
            "last_checked_reward_time",
            "last_checked_zombie_time",
            "last_checked_castle_time",
            "m_gettimesave",
            "m_gettimesave_2",
            "m_dGetTimeSave2",
            "m_dGetTimeSave3",
        ):
            self._set_num_attr(sf, sync_attr, base_ts)

        if hasattr(sf, "show_ban_message"):
            sf.show_ban_message = False
# ================= 7. 本能玉管理 (Talent Orbs) =================
    def get_talent_orbs(self) -> list[dict[str, Any]]:
        """讀取存檔內所有本能玉的 ID、名稱與持有數量"""
        sf = self._require_save()
        if not hasattr(sf, "talent_orbs") or sf.talent_orbs is None:
            return []

        orbs_dict = getattr(sf.talent_orbs, "orbs", {}) or {}
        orb_info_list = None
        if hasattr(core, "OrbInfoList") and hasattr(core.OrbInfoList, "create"):
            try:
                orb_info_list = core.OrbInfoList.create(sf)
            except Exception:
                orb_info_list = None

        result: list[dict[str, Any]] = []
        for orb_id in sorted(orbs_dict.keys()):
            orb_obj = orbs_dict[orb_id]
            val = int(getattr(orb_obj, "value", 0))
            name_str = f"本能玉 #{orb_id}"
            grade_str = ""
            if orb_info_list is not None:
                try:
                    info = orb_info_list.get_orb_info(int(orb_id))
                    if info is not None:
                        rank = str(getattr(info, "rank", "") or "").strip()
                        target = str(getattr(info, "target", "") or "").strip()
                        eff = str(getattr(info, "effect", "") or "").strip()

                        if "%@" in eff:
                            formatted = eff
                            if target:
                                formatted = formatted.replace("%@", target, 1)
                            if rank:
                                formatted = formatted.replace("%@", rank, 1)
                            formatted = formatted.replace("%@", "").strip()
                            name_str = formatted
                        else:
                            parts = [p for p in (rank, target, eff) if p]
                            if parts:
                                name_str = " / ".join(parts)
                        grade_str = rank
                except Exception:
                    pass

            result.append({
                "id": int(orb_id),
                "name": name_str,
                "grade": grade_str,
                "value": val,
            })

        return result