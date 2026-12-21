"""存檔讀寫(純邏輯):Run 與 JSON 檔互相轉換。core/ 內不得有 print / input。

路徑一律由呼叫端傳入,core/ 不決定存在哪裡(Colab、桌面版的使用者資料夾由 UI 層決定)。
Run 轉成 dict 與驗證的規則在 run.py(to_dict / from_dict),這裡只負責檔案。"""
import json
import os
from pathlib import Path

from core.run import Run


def save_run(run: Run, path) -> None:
    """把 Run 存成 JSON 檔。已結束的 run 不能存(from_dict 也不會讀回 hp = 0 的檔案)。

    先寫到同資料夾的暫存檔,成功後再用 os.replace 覆蓋:
    寫到一半失敗或斷線時,舊存檔不會被破壞。"""
    if run.is_over:
        raise RuntimeError("這趟 run 已經結束,不能存檔")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")   # 必須同資料夾,replace 才是同一個檔案系統內的操作
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(run.to_dict(), f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)   # 失敗時清掉暫存檔,再把原本的例外丟出去
        raise


def load_run(path) -> Run:
    """從 JSON 檔讀出 Run。
    檔案不存在 -> FileNotFoundError(與「存檔壞了」分開);
    JSON 損壞或內容不合法 -> ValueError,訊息帶檔名。"""
    path = Path(path)
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise ValueError(f"存檔 {path.name} 不是有效的 JSON:{e}") from e
    try:
        return Run.from_dict(data)
    except ValueError as e:
        raise ValueError(f"存檔 {path.name} 內容有誤:{e}") from e


def delete_save(path) -> None:
    """刪除存檔。檔案不存在不算錯誤(目的是「確保沒有存檔」)。
    run 結束(死亡或通關)時由呼叫端使用,避免留下過期的存檔。"""
    Path(path).unlink(missing_ok=True)
