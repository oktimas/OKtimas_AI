"""Paper-only spot trading simulator; it never submits real exchange orders."""
import json
import os
import re
import threading
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import requests


class TradingEngine:
    STATE_FILE = os.path.join("brain", "paper_trading.json")
    FEE_RATE = Decimal("0.001")
    SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{3,20}$")

    def __init__(self, state_file=None, starting_cash="10000"):
        self.state_file = state_file or self.STATE_FILE
        self._lock = threading.RLock()
        self._starting_cash = self._positive_decimal(starting_cash, "starting_cash")
        self.state = self._load_state()

    @staticmethod
    def _positive_decimal(value, label):
        try:
            amount = Decimal(str(value))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError(f"{label} must be a valid number")
        if not amount.is_finite() or amount <= 0:
            raise ValueError(f"{label} must be greater than zero")
        return amount

    @staticmethod
    def _nonnegative_decimal(value, label):
        try:
            amount = Decimal(str(value))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError(f"{label} must be a valid number")
        if not amount.is_finite() or amount < 0:
            raise ValueError(f"{label} cannot be negative")
        return amount

    def _load_state(self):
        if not os.path.exists(self.state_file):
            return {
                "cash": str(self._starting_cash),
                "initial_cash": str(self._starting_cash),
                "positions": {},
                "trades": [],
            }
        try:
            with open(self.state_file, "r", encoding="utf-8") as state_file:
                state = json.load(state_file)
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Could not load paper trading state: {exc}") from exc

        if not isinstance(state, dict) or not all(
            key in state for key in ("cash", "initial_cash", "positions", "trades")
        ):
            raise RuntimeError("Paper trading state has an invalid format")
        if not isinstance(state["positions"], dict) or not isinstance(state["trades"], list):
            raise RuntimeError("Paper trading positions or history have an invalid format")
        self._nonnegative_decimal(state["cash"], "saved cash")
        self._positive_decimal(state["initial_cash"], "saved initial_cash")
        for symbol, position in state["positions"].items():
            if self._validate_symbol(symbol) != symbol or not isinstance(position, dict):
                raise RuntimeError("Paper trading position has an invalid format")
            if not all(key in position for key in ("quantity", "average_cost")):
                raise RuntimeError(f"Paper trading position for {symbol} is incomplete")
            self._positive_decimal(position["quantity"], f"{symbol} quantity")
            self._positive_decimal(position["average_cost"], f"{symbol} average_cost")
        if any(not isinstance(trade, dict) for trade in state["trades"]):
            raise RuntimeError("Paper trading history has an invalid format")
        return state

    def _save_state(self, state):
        directory = os.path.dirname(os.path.abspath(self.state_file))
        os.makedirs(directory, exist_ok=True)
        temp_path = self.state_file + ".tmp"
        try:
            with open(temp_path, "w", encoding="utf-8") as state_file:
                json.dump(state, state_file, ensure_ascii=False, indent=2)
                state_file.flush()
                os.fsync(state_file.fileno())
            os.replace(temp_path, self.state_file)
        except OSError as exc:
            try:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except OSError:
                pass
            raise RuntimeError(f"Could not save paper trading state: {exc}") from exc

    @classmethod
    def _validate_symbol(cls, symbol):
        normalized = str(symbol).strip().upper()
        if not cls.SYMBOL_PATTERN.fullmatch(normalized):
            raise ValueError("Use an exchange symbol such as BTCUSDT or ETHUSDT")
        return normalized

    def _get_price(self, symbol):
        response = requests.get(
            "https://api.binance.com/api/v3/ticker/price",
            params={"symbol": symbol},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict) or "price" not in data:
            raise RuntimeError(f"No market quote returned for {symbol}")
        try:
            price = Decimal(str(data["price"]))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise RuntimeError(f"Invalid market quote returned for {symbol}") from exc
        if not price.is_finite() or price <= 0:
            raise RuntimeError(f"Invalid market quote returned for {symbol}")
        return price

    def _trade(self, symbol, quantity, side, price=None):
        symbol = self._validate_symbol(symbol)
        quantity = self._positive_decimal(quantity, "quantity")
        price = self._positive_decimal(
            self._get_price(symbol) if price is None else price, "price"
        )

        with self._lock:
            next_state = json.loads(json.dumps(self.state))
            cash = Decimal(next_state["cash"])
            positions = next_state["positions"]
            position = positions.get(symbol, {"quantity": "0", "average_cost": "0"})
            held = Decimal(position["quantity"])
            average_cost = Decimal(position["average_cost"])
            gross = quantity * price
            fee = gross * self.FEE_RATE

            if side == "buy":
                total = gross + fee
                if total > cash:
                    raise ValueError(
                        f"Insufficient virtual cash: need {total:.2f}, have {cash:.2f}"
                    )
                new_quantity = held + quantity
                new_average_cost = ((held * average_cost) + total) / new_quantity
                positions[symbol] = {
                    "quantity": str(new_quantity),
                    "average_cost": str(new_average_cost),
                }
                cash -= total
                realized_pnl = Decimal("0")
            else:
                if quantity > held:
                    raise ValueError(
                        f"Insufficient {symbol} holdings: have {held}, requested {quantity}"
                    )
                new_quantity = held - quantity
                cash += gross - fee
                realized_pnl = (price - average_cost) * quantity - fee
                if new_quantity == 0:
                    del positions[symbol]
                else:
                    positions[symbol]["quantity"] = str(new_quantity)

            next_state["cash"] = str(cash)
            trade = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "symbol": symbol,
                "side": side,
                "quantity": str(quantity),
                "price": str(price),
                "fee": str(fee),
                "realized_pnl": str(realized_pnl),
            }
            next_state["trades"].append(trade)
            self._save_state(next_state)
            self.state = next_state

        return (
            f"Paper {side}: {quantity} {symbol} @ {price}; fee {fee:.2f}; "
            f"virtual cash {cash:.2f}. No real order was placed."
        )

    def buy(self, symbol, quantity, price=None):
        return self._trade(symbol, quantity, "buy", price)

    def sell(self, symbol, quantity, price=None):
        return self._trade(symbol, quantity, "sell", price)

    def analyze_market(self, symbol):
        symbol = self._validate_symbol(symbol)
        price = self._get_price(symbol)
        return f"Paper quote {symbol}: {price} (not investment advice)"

    def status(self):
        with self._lock:
            return {
                "mode": "paper",
                "cash": self.state["cash"],
                "initial_cash": self.state["initial_cash"],
                "positions": json.loads(json.dumps(self.state["positions"])),
                "trade_count": len(self.state["trades"]),
            }

    def history(self, limit=20):
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")
        with self._lock:
            return json.loads(json.dumps(self.state["trades"][-limit:]))

    def execute_trade(self, symbol, action, amount, price=None):
        normalized_action = str(action).strip().lower()
        if normalized_action == "buy":
            return self.buy(symbol, amount, price)
        if normalized_action == "sell":
            return self.sell(symbol, amount, price)
        raise ValueError("Paper trading action must be 'buy' or 'sell'")


trading_engine = TradingEngine()
