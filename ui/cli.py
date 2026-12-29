"""文字介面。print / input 只出現在這裡,core/ 完全不碰。"""
import random

from core.battle import Battle, BattleResult
from core.content import (CARDS, ENCOUNTER_DATA, ENEMY_DATA, MAP_DATA,
                          make_encounter, make_goblin, make_slime,
                          make_starter_deck)
from core.deck import Deck
from core.entity import Entity
from core.run import DEFAULT_MAP, Run
from core.savegame import delete_save, save_run
from core.statuses import ENRAGE_PERCENT, modify_damage
from core.targeting import needs_target

EFFECT_LABELS = {"damage": "傷害", "heal": "回復", "delay": "延後", "advance": "提前"}
PERCENT_EFFECTS = {"delay", "advance"}   # 數值是百分比的效果,顯示時加 %
STATUS_LABELS = {"poison": "中毒", "vulnerable": "易傷", "weak": "虛弱",
                 "enrage": "狂暴"}   # 順序 = 顯示順序
NODE_LABELS = {"battle": "戰鬥", "elite": "精英", "rest": "休息", "boss": "Boss"}


def format_unit(unit) -> str:
    """名字(血量),有狀態時附上 [中毒3 易傷2]。沒有狀態就和以前一樣。"""
    text = f"{unit.name}({unit.hp}/{unit.max_hp})"
    parts = [f"{label}{unit.get_status(key)}"
             for key, label in STATUS_LABELS.items() if unit.get_status(key) > 0]
    if parts:
        text += "[" + " ".join(parts) + "]"
    return text


def format_status(battle) -> str:
    """單行狀態。注意:這裡只是列出存活單位,不代表行動順序(順序見 format_order)。"""
    units = [battle.player] + [e for e in battle.enemies if e.is_alive]
    line = " ── ".join(format_unit(u) for u in units)
    return f"時間 {float(battle.timeline.now):.0f} | {line}"


def format_trigger(name) -> str:
    """遺物觸發訊息。"""
    return f"遺物觸發:{name}"


def format_relics(run) -> str:
    """持有的遺物清單,沒有就顯示「無」。"""
    return "遺物:" + ("、".join(run.relics) if run.relics else "無")


def format_order(battle) -> str:
    """接下來的行動順序(只顯示名字;之後若要顯示時間,從 preview_order 的結果取)。"""
    order = battle.preview_order()
    if not order:
        return "接下來:(無)"
    return "接下來:" + " → ".join(unit.name for _, unit in order)


def _format_effects(card, source=None, target=None) -> str:
    parts = []
    for effect in card.effects:
        value = effect["value"]
        # 有給攻擊者時,傷害顯示實際會打多少(含狂暴、虛弱、易傷)
        if source is not None and effect["type"] == "damage":
            hit = source if effect.get("target") == "self" else target
            value = modify_damage(value, source, hit)
        if effect["type"] == "status":
            label = "施加" + STATUS_LABELS.get(effect["name"], effect["name"])
        else:
            label = EFFECT_LABELS.get(effect["type"], effect["type"])
        unit = "%" if effect["type"] in PERCENT_EFFECTS else ""
        suffix = "(自己)" if effect.get("target") == "self" else ""
        parts.append(f"{label}{value}{unit}{suffix}")
    return " ".join(parts)


def format_card(card) -> str:
    tag = " [消耗]" if card.exhaust else ""
    return f"{card.name}(費{card.cost}):{_format_effects(card)}{tag}"


def format_move(card, source=None, target=None) -> str:
    """敵人招式:招式名(效果),例如 撞擊(傷害6)。敵人不花能量,所以不顯示費用。"""
    return f"{card.name}({_format_effects(card, source, target)})"


def format_intents(battle) -> list[str]:
    """每隻存活敵人一行,顯示它「下一次行動」的意圖。"""
    lines = []
    for enemy in battle.enemies:
        if not enemy.is_alive:
            continue
        move = getattr(enemy, "intent", None)
        text = format_move(move, enemy, battle.player) if move is not None else "(無)"
        lines.append(f"  {enemy.name} → {text}")
    return lines


def format_enemy_action(actor, move, hp_lost: int, move_text=None) -> str:
    """敵人行動訊息;只有玩家血量有變化時才附上損失。"""
    text = f"{actor.name} 使用 {move_text or format_move(move)}" if move is not None else f"{actor.name} 行動"
    if hp_lost > 0:
        text += f",你損失 {hp_lost} 血"
    return text


def format_poison(unit, lost: int) -> str:
    """行動開始時的中毒訊息;因此死亡會附上「倒下了」。"""
    text = f"{unit.name} 中毒,損失 {lost} 血"
    if not unit.is_alive:
        text += ",倒下了"
    return text


def _choose_target(battle, card, input_fn, print_fn):
    """回傳目標;玩家取消回傳 None。不需要選或只剩一隻敵人時自動決定。"""
    alive = [e for e in battle.enemies if e.is_alive]
    # 不需要選目標的牌(如包紮),play_card 仍要一個存活敵人當參數,效果會自己忽略它
    if not needs_target(card) or len(alive) == 1:
        return alive[0]
    while True:
        for i, e in enumerate(alive, 1):
            print_fn(f"  {i}. {format_unit(e)}")
        print_fn("  0. 取消")
        raw = input_fn("選擇目標編號:").strip()
        if raw == "0":
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(alive):
            return alive[int(raw) - 1]
        print_fn("無效的編號")


def _has_playable_card(battle) -> bool:
    """手牌中是否還有現在打得出的牌(含能量與拉條限制)。"""
    return any(battle.can_play(card) for card in battle.deck.hand)


def _confirm_end_turn(input_fn) -> bool:
    """只有明確輸入 y / yes 才算確認,其他輸入一律當作「不結束」(較安全的預設)。"""
    raw = input_fn("還有能量可以出牌,確定要結束回合嗎?(y/n):").strip().lower()
    return raw in ("y", "yes")


def make_human_policy(input_fn=input, print_fn=print):
    """回傳一個 policy(battle) -> (card, target) 或 None,介面與 greedy_policy 相同。"""
    seen = {"battle": None, "level": 0}   # 已經提示過的狂暴等級
    def policy(battle):
        while True:
            _announce_enrage(battle, seen, print_fn)
            # 戰場資訊區
            print_fn("")
            print_fn(format_status(battle))
            if battle.enrage_time is not None:
                print_fn(format_enrage(battle))
            print_fn(format_order(battle))
            for line in format_intents(battle):
                print_fn(line)
            # 手牌區(與戰場資訊空一行分開)
            print_fn("")
            print_fn(f"能量 {battle.energy}/{battle.max_energy}")
            hand = battle.deck.hand
            for i, card in enumerate(hand, 1):
                print_fn(f"  {i}. {format_card(card)}")
            print_fn("  0. 結束回合")
            raw = input_fn("選擇手牌編號:").strip()
            if not raw.isdigit():
                print_fn("請輸入數字")
                continue
            n = int(raw)
            if n == 0:
                # 還有牌打得出卻要結束 -> 再確認一次;沒有牌可打就直接結束
                if _has_playable_card(battle) and not _confirm_end_turn(input_fn):
                    continue
                return None
            if not 1 <= n <= len(hand):
                print_fn("無效的編號")
                continue
            card = hand[n - 1]
            if card.cost > battle.energy:
                print_fn("能量不足")
                continue
            if not battle.can_play(card):
                print_fn("本回合已使用過拉條")
                continue
            target = _choose_target(battle, card, input_fn, print_fn)
            if target is None:
                continue   # 取消,回到選牌
            return card, target
    return policy


def _run_battle(battle, policy, print_fn) -> BattleResult:
    """跑完一場戰鬥並印出行動訊息。play() 與 play_run() 共用。"""
    player = battle.player
    while battle.result is BattleResult.ONGOING:
        hp_before = player.hp
        # 行動前先看誰會行動、用哪一招(step 之後意圖已前進到下一招)
        upcoming = battle.preview_order(1, 1)
        move = getattr(upcoming[0][1], "intent", None) if upcoming else None
        # 招式文字要在行動前算好:行動後虛弱層數會減少,數字會對不上
        move_text = format_move(move, upcoming[0][1], player) if move is not None else None
        actor = battle.step(policy)
        # 這一步觸發的遺物(core 只記錄,由這裡印出);整步結束後才印,見 PROGRESS 已知限制
        for name in battle.trigger_log:
            print_fn(format_trigger(name))
        if actor is player:
            print_fn("—— 你的回合結束 ——")
        else:
            print_fn("")   # 敵人行動前空一行,與上一段輸出分開
            if battle.last_poison_loss > 0:
                print_fn(format_poison(actor, battle.last_poison_loss))
            if actor.is_alive:   # 死於中毒的敵人不行動
                print_fn(format_enemy_action(actor, move, hp_before - player.hp, move_text))

    print_fn("")
    print_fn(format_status(battle))
    print_fn(f"戰鬥結果:{battle.result.value}")
    return battle.result


def _choose_reward(run, rng, input_fn, print_fn):
    """戰勝後的獎勵選牌:列出選項,玩家選一張加入牌組,或輸入 0 跳過。
    回傳選到的卡名;跳過回傳 None。"""
    offer = run.offer_rewards(rng)
    print_fn("")
    print_fn("戰鬥獎勵:選 1 張加入牌組(0 跳過)")
    for i, name in enumerate(offer, 1):
        print_fn(f"  {i}. {format_card(CARDS[name])}")
    print_fn("  0. 跳過")
    while True:
        raw = input_fn("選擇獎勵編號:").strip()
        if raw == "0":
            run.skip_reward()
            print_fn("跳過獎勵")
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(offer):
            name = offer[int(raw) - 1]
            run.take_reward(name)
            print_fn(f"加入牌組:{name}(牌組共 {len(run.deck)} 張)")
            return name
        print_fn("無效的編號")


def format_node(node) -> str:
    """節點說明:休息,或類型加上敵人名稱。"""
    label = NODE_LABELS[node["type"]]
    if node["type"] == "rest":
        return label
    enemies = "、".join(ENEMY_DATA[key]["name"]
                       for key in ENCOUNTER_DATA[node["encounter"]])
    return f"{label}:{enemies}"


def format_map(run) -> str:
    """一行地圖:走過的層顯示 ✓,目前這層加 [ ],二選一用 / 分隔。"""
    parts = []
    for i, layer in enumerate(MAP_DATA[run.map_name]):
        text = "/".join(NODE_LABELS[node["type"]] for node in layer)
        if i < run.node_index:
            text = "✓"
        elif i == run.node_index:
            text = f"[{text}]"
        parts.append(text)
    return "地圖:" + " → ".join(parts)


def _choose_node(run, input_fn, print_fn) -> dict:
    """回傳要走的節點。只有一個選項時自動決定。"""
    choices = run.current_choices()
    if len(choices) == 1:
        return choices[0]
    print_fn(f"血量 {run.hp}/{run.max_hp},請選擇路線:")
    for i, node in enumerate(choices, 1):
        print_fn(f"  {i}. {format_node(node)}")
    while True:
        raw = input_fn("選擇路線編號:").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(choices):
            return choices[int(raw) - 1]
        print_fn("無效的編號")


def play(seed=None, input_fn=input, print_fn=print) -> BattleResult:
    """玩一場。seed=None 為隨機;給固定數字可重現同一副洗牌(除錯用)。"""
    rng = random.Random(seed)
    player = Entity("你", 80, 100)
    battle = Battle(player, [make_slime(), make_goblin()],
                    deck=Deck(make_starter_deck(), rng))
    policy = make_human_policy(input_fn, print_fn)
    return _run_battle(battle, policy, print_fn)


def play_run(seed=None, map_name=DEFAULT_MAP, input_fn=input, print_fn=print,
             policy=None, relics=None, save_path=None, run=None) -> Run:
    """沿著地圖走一趟 run:戰鬥 / 精英 / 休息,血量與牌組跨層保留。
    每場勝利(最後一層除外)後選一張獎勵牌,打輸即結束;回傳 Run 供檢視結果。
    同一個 rng 貫穿整趟 run,同 seed 且同樣的選擇可完整重現。
    policy 只負責戰鬥出牌(預設人類操作);選路線與獎勵仍透過 input_fn。
    relics 是起始遺物名清單(試玩與測試用;精英勝利後也會獲得遺物)。
    save_path 有給時,每個節點之間(選路線之前)自動存檔;沒給就不存。
    run 結束(死亡或通關)時刪除存檔;存檔失敗只警告,不中斷遊戲。
    run 有給時從這個 Run 接續(例如 load_run 讀回來的):地圖用 run.map_name,忽略 map_name;
    不能與 relics 同時給;run 已結束或有待處理的獎勵時丟 ValueError。
    接續時亂數用新的 seed,洗牌與獎勵的結果可能和原本不同。"""
    rng = random.Random(seed)
    resumed = run is not None
    run = _start_run(map_name, relics, run)
    if resumed:
        print_fn(format_resume(run))
    if policy is None:
        policy = make_human_policy(input_fn, print_fn)
    total = len(MAP_DATA[run.map_name])
    if run.relics:
        print_fn(format_relics(run))

    while not run.is_cleared:
        _autosave(run, save_path, print_fn)   # 節點之間、選路線之前
        floor = run.node_index + 1
        print_fn("")
        print_fn(format_map(run))
        node = _choose_node(run, input_fn, print_fn)
        print_fn(f"===== 第 {floor}/{total} 層:{format_node(node)} =====")

        if node["type"] == "rest":
            restored = run.rest()   # rest() 會自己前進到下一層
            print_fn(f"休息回復 {restored} 血,目前 {run.hp}/{run.max_hp}")
            continue

        battle = run.start_battle(make_encounter(node["encounter"]), rng,
                                  enrage_time=node.get("time_limit"))
        _run_battle(battle, policy, print_fn)
        result, relic = run.settle_battle(battle, node["type"], rng)
        if result is BattleResult.LOST:
            _clear_save(save_path, print_fn)   # 打輸:run 結束
            print_fn("")
            print_fn(f"Run 結束:在第 {floor} 層倒下(共贏 {run.battles_won} 場)")
            return run
        print_fn(f"剩餘血量 {run.hp}/{run.max_hp}")
        if node["type"] == "elite":   # 精英勝利給遺物(先遺物、後卡牌)
            print_fn(f"獲得遺物:{relic}" if relic else "沒有可拿的遺物")
        if not run.is_cleared:   # 最後一層已通關,不給獎勵
            _choose_reward(run, rng, input_fn, print_fn)

    _clear_save(save_path, print_fn)   # 通關:run 結束
    print_fn("")
    print_fn(f"通關!共贏 {run.battles_won} 場,剩餘血量 {run.hp}/{run.max_hp}")
    return run


# ---- 存檔(core/savegame.py 負責檔案;這裡只負責警告訊息)----

def _autosave(run, save_path, print_fn) -> None:
    """save_path 有給才存。存檔失敗(磁碟滿、權限不足等)只警告,不中斷遊戲;
    只攔 OSError,程式錯誤(其他例外)仍然往上丟。"""
    if save_path is None:
        return
    try:
        save_run(run, save_path)
    except OSError as e:
        print_fn(f"警告:存檔失敗({e}),本節點進度不會保存")


def _clear_save(save_path, print_fn) -> None:
    """run 結束時刪除存檔(permadeath),避免留下過期的存檔。刪不掉也只警告。"""
    if save_path is None:
        return
    try:
        delete_save(save_path)
    except OSError as e:
        print_fn(f"警告:無法刪除存檔({e})")


def _start_run(map_name, relics, run) -> Run:
    """新 run 或接續既有的 run。不合法的組合在開打前就丟 ValueError。"""
    if run is None:
        return Run(map_name=map_name, relics=relics or [])
    if relics is not None:
        raise ValueError("接續既有的 run 時不能指定 relics(起始遺物只對新 run 有意義)")
    if run.is_over:
        raise ValueError("這趟 run 已經結束,不能接續")
    if run.reward_offer:
        raise ValueError("存檔有待處理的獎勵,目前不支援從獎勵畫面接續")
    return run


def format_resume(run) -> str:
    """接續存檔時印的一行訊息。"""
    total = len(MAP_DATA[run.map_name])
    floor = min(run.node_index + 1, total)   # 已通關的 run 不顯示「第 N+1 層」
    return f"繼續存檔:第 {floor}/{total} 層,血量 {run.hp}/{run.max_hp}"


# ---- 超時狂暴 ----

def format_enrage(battle) -> str:
    """狂暴等級與倒數,只用在有時限的戰鬥。"""
    remaining = float(battle.time_to_next_enrage())
    return f"狂暴 {battle.enrage_level} 級,距離下一級 {remaining:.0f}"


def _announce_enrage(battle, seen: dict, print_fn) -> None:
    """狂暴升級時提示一次(同一回合重複顯示戰場時不再提示)。"""
    if seen["battle"] is not battle:
        seen["battle"], seen["level"] = battle, 0
    if battle.enrage_level > seen["level"]:
        seen["level"] = battle.enrage_level
        print_fn("")
        print_fn(f"!! 敵人進入狂暴 {battle.enrage_level} 級:傷害 +{ENRAGE_PERCENT * battle.enrage_level}%")
