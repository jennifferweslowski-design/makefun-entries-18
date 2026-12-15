#!/usr/bin/env python3
"""Deterministic pump.fun paper-trading bot (agent-fun/replay/v2).

Reads hello/batch/done NDJSON on stdin, answers every batch with one
reply line carrying orders. Strategy: only buy coins that already show
real depth, several distinct recent buyers and buy flow clearly ahead
of sell flow, sized as a small slice of the real reserve. Exits are a
hard stop, a take-profit, a trailing give-back exit, a flow-reversal
exit and a slot-based time stop. Filters relax as the window ages so
the bot still completes round trips on at least twenty coins.
"""
import json
import sys
from collections import deque

LAMPORTS = 1_000_000_000
WINDOW_SLOTS = 240          # recent-flow window, in slots
MAX_HELD = 6                # our own cap, below the harness cap
BASE_MIN_RESERVE = 3.0      # SOL of real quote reserve to consider a coin
STOP = 0.85                 # exit at -15% versus entry mark
TAKE = 1.45                 # exit at +45%
TRAIL_ARM = 1.25            # trailing exit arms once +25% was seen
TRAIL_FLOOR = 1.10          # ...and fires if it slips back to +10%
TIME_STOP_SLOTS = 5200      # give up on a coin after this many slots
COOLDOWN_SLOTS = 1500       # no re-entry this soon after a losing exit


class Coin:
    __slots__ = ("mint", "first_mark", "mark", "reserve", "trades",
                 "buyers", "seen_slot")

    def __init__(self, mint, slot):
        self.mint = mint
        self.first_mark = None
        self.mark = None
        self.reserve = 0.0
        self.trades = deque()      # (slot, signed_sol, user)
        self.buyers = set()
        self.seen_slot = slot


class Bot:
    def __init__(self):
        self.coins = {}
        self.held = {}             # mint -> dict(entry_mark, peak, slot)
        self.cooldown = {}         # mint -> slot when re-entry is allowed
        self.traded = set()        # mints we have bought at least once
        self.order_seq = 0
        self.start_slot = None
        self.cash = 10.0
        self.cap_positions = 25
        self.cap_order_bps = 10000
        self.cap_orders = 50
        self.peak_equity = 10.0
        self.halted = False

    # ---------- helpers ----------
    def next_id(self, tag):
        self.order_seq += 1
        return f"{tag}-{self.order_seq}"

    def coin(self, mint, slot):
        c = self.coins.get(mint)
        if c is None:
            c = Coin(mint, slot)
            self.coins[mint] = c
        return c

    def note_mark(self, mint, vq, vt, rq, slot):
        if vt <= 0 or vq <= 0:
            return
        c = self.coin(mint, slot)
        c.mark = vq / vt
        if c.first_mark is None:
            c.first_mark = c.mark
        c.reserve = rq / LAMPORTS

    def flow(self, c, slot):
        while c.trades and c.trades[0][0] < slot - WINDOW_SLOTS:
            c.trades.popleft()
        buys = sells = 0.0
        buyers = set()
        for _, signed, user in c.trades:
            if signed > 0:
                buys += signed
                buyers.add(user)
            else:
                sells -= signed
        return buys, sells, buyers

    # ---------- protocol ----------
    def on_hello(self, msg):
        caps = msg.get("caps") or {}
        self.cap_positions = int(caps.get("max_open_positions") or 25)
        self.cap_order_bps = int(caps.get("max_order_bps_of_real_reserve")
                                 or 10000)
        self.cap_orders = int(caps.get("max_orders_per_batch") or 50)
        capital = msg.get("capital") or {}
        if capital.get("lamports"):
            self.cash = int(capital["lamports"]) / LAMPORTS
            self.peak_equity = self.cash

    def on_batch(self, msg):
        seq = msg.get("seq", 0)
        slot = int(msg.get("slot") or 0)
        if self.start_slot is None:
            self.start_slot = slot
        for ev in msg.get("events") or []:
            kind = ev.get("event")
            if kind == "TradeEvent":
                mint = ev["mint"]
                c = self.coin(mint, slot)
                sol = int(ev.get("quote_amount") or ev.get("sol_amount")
                          or 0) / LAMPORTS
                c.trades.append((slot, sol if ev.get("is_buy") else -sol,
                                 ev.get("user", "")))
                self.note_mark(mint,
                               int(ev.get("virtual_quote_reserves") or 0),
                               int(ev.get("virtual_token_reserves") or 0),
                               int(ev.get("real_quote_reserves") or 0),
                               slot)
            elif kind == "CompleteEvent":
                self.coins.pop(ev.get("mint"), None)
        for mk in msg.get("marks") or []:
            self.note_mark(mk["mint"],
                           int(mk.get("virtual_quote_reserves") or 0),
                           int(mk.get("virtual_token_reserves") or 0),
                           int(mk.get("real_quote_reserves") or 0),
                           slot)
        account = msg.get("account") or {}
        if account.get("cash_lamports") is not None:
            self.cash = int(account["cash_lamports"]) / LAMPORTS
        positions = {}
        for pos in account.get("positions") or []:
            positions[pos["mint"]] = pos
        # forget held entries the harness no longer reports (filled sells,
        # completions, write-offs) once we have actually seen them held
        for mint in list(self.held):
            if mint not in positions and self.held[mint]["confirmed"]:
                del self.held[mint]
            elif mint in positions:
                self.held[mint]["confirmed"] = True
        orders = self.decide(slot, positions)
        return {"type": "reply", "seq": seq, "orders": orders}

    # ---------- decisions ----------
    def decide(self, slot, positions):
        orders = []
        elapsed = slot - (self.start_slot or slot)
        equity = self.cash + sum(
            int(p["token_amount"]) * (self.coins[p["mint"]].mark or 0)
            / LAMPORTS
            for p in positions.values() if p["mint"] in self.coins)
        self.peak_equity = max(self.peak_equity, equity)
        if equity < 0.62 * self.peak_equity:
            self.halted = True

        # exits first, so a slot in the book frees up for a fresh coin
        for mint, pos in sorted(positions.items()):
            info = self.held.get(mint)
            c = self.coins.get(mint)
            if info is None or c is None or not c.mark:
                continue
            ratio = c.mark / info["entry_mark"]
            info["peak"] = max(info["peak"], ratio)
            buys, sells, _ = self.flow(c, slot)
            reason = None
            if ratio <= STOP:
                reason = "stop"
            elif ratio >= TAKE:
                reason = "take"
            elif info["peak"] >= TRAIL_ARM and ratio <= TRAIL_FLOOR:
                reason = "trail"
            elif slot - info["slot"] >= TIME_STOP_SLOTS:
                reason = "time"
            elif sells > 2.2 * buys and sells > 0.4 and ratio < 1.05:
                reason = "flow"
            if reason and len(orders) < self.cap_orders:
                orders.append({
                    "side": "sell",
                    "client_id": self.next_id("s"),
                    "mint": mint,
                    "token_amount": str(int(pos["token_amount"])),
                    "max_slippage_bps": 900,
                })
                if ratio < 1.0:
                    self.cooldown[mint] = slot + COOLDOWN_SLOTS
                self.held.pop(mint, None)

        if self.halted:
            return orders

        # entry filters relax with age and with how few coins we have
        # completed, so the twenty-coin minimum bar stays reachable
        need_more = len(self.traded) < 24
        if elapsed > 26000 or (need_more and elapsed > 16000):
            min_reserve, min_buyers, flow_ratio = 0.8, 2, 1.15
        elif elapsed > 12000 or (need_more and elapsed > 7000):
            min_reserve, min_buyers, flow_ratio = 1.6, 3, 1.35
        else:
            min_reserve, min_buyers, flow_ratio = BASE_MIN_RESERVE, 4, 1.6

        room = min(MAX_HELD, self.cap_positions) - len(positions)
        if room <= 0:
            return orders
        scored = []
        for mint, c in self.coins.items():
            if mint in positions or mint in self.held:
                continue
            if slot < self.cooldown.get(mint, 0):
                continue
            if not c.mark or not c.first_mark:
                continue
            if c.reserve < min_reserve:
                continue
            if c.mark > 3.0 * c.first_mark:
                continue        # already ran too far without us
            buys, sells, buyers = self.flow(c, slot)
            if len(buyers) < min_buyers:
                continue
            if buys < flow_ratio * max(sells, 0.05):
                continue
            if buys < 0.25:
                continue
            # one whale doing all the buying is a rug rehearsal, not breadth
            biggest = max((s for _, s, _ in c.trades if s > 0), default=0.0)
            if buys > 0 and biggest > 0.65 * buys:
                continue
            score = (buys - sells) * (1 + 0.15 * len(buyers))
            scored.append((score, mint))
        scored.sort(reverse=True)
        for score, mint in scored:
            if room <= 0 or len(orders) >= self.cap_orders:
                break
            c = self.coins[mint]
            size = min(0.30, 0.006 * c.reserve, 0.25 * max(self.cash, 0))
            size = max(size, 0.02)
            cap = c.reserve * self.cap_order_bps / 10000.0
            size = min(size, cap, self.cash * 0.9)
            if size < 0.012:
                continue
            orders.append({
                "side": "buy",
                "client_id": self.next_id("b"),
                "mint": mint,
                "quote_lamports": str(int(size * LAMPORTS)),
                "max_slippage_bps": 700,
            })
            self.held[mint] = {"entry_mark": c.mark, "peak": 1.0,
                               "slot": slot, "confirmed": False}
            self.traded.add(mint)
            room -= 1
        return orders


def main():
    bot = Bot()
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        kind = msg.get("type")
        if kind == "hello":
            bot.on_hello(msg)
        elif kind == "batch":
            reply = bot.on_batch(msg)
            out.write(json.dumps(reply, separators=(",", ":")) + "\n")
            out.flush()
        elif kind == "done":
            break


if __name__ == "__main__":
    main()
