"""牌組(純邏輯):抽牌堆、手牌、棄牌堆。洗牌使用傳入的 Random,可重現。"""
import random


class Deck:
    def __init__(self, cards, rng: random.Random) -> None:
        self._rng = rng
        self.draw_pile: list = list(cards)
        self.hand: list = []
        self.discard_pile: list = []
        self._rng.shuffle(self.draw_pile)

    def draw(self, n: int) -> list:
        """抽 n 張進手牌,回傳這次抽到的牌。
        抽牌堆空了就把棄牌堆洗回去;兩堆都空則抽到哪算哪。"""
        if n < 0:
            raise ValueError("抽牌數不能是負數")
        drawn = []
        for _ in range(n):
            if not self.draw_pile:
                if not self.discard_pile:
                    break
                self.draw_pile = self.discard_pile
                self.discard_pile = []
                self._rng.shuffle(self.draw_pile)
            card = self.draw_pile.pop()
            self.hand.append(card)
            drawn.append(card)
        return drawn

    def play(self, card) -> None:
        """打出手牌:從手牌移到棄牌堆。手牌中沒有該牌 -> ValueError。"""
        index = self._find_in_hand(card)
        self.discard_pile.append(self.hand.pop(index))

    def discard_hand(self) -> None:
        """回合結束:剩下的手牌全部丟棄。"""
        self.discard_pile.extend(self.hand)
        self.hand = []

    def _find_in_hand(self, card) -> int:
        # 用 is 比較:手牌可能有多張相同的「打擊」,只移除被點選的那一張
        for i, c in enumerate(self.hand):
            if c is card:
                return i
        raise ValueError("手牌中沒有這張牌")
