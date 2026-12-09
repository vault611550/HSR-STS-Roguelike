"""敵人 = 有固定攻擊牌的 Entity。MVP 2 會在這裡擴充意圖與多招式。"""
from dataclasses import dataclass

from core.card import Card
from core.entity import Entity


@dataclass
class Enemy(Entity):
    # 繼承的欄位中 hp 是 init=False 且沒有預設值,
    # 所以子類別新增的欄位必須給預設值,否則 dataclass 會報欄位順序錯誤
    attack: Card | None = None
