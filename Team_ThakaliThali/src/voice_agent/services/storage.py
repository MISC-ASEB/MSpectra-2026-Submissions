from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from voice_agent.models import ComplaintRecord, OrderRecord


class JsonStorage:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.orders_path = data_dir / "orders.json"
        self.complaints_path = data_dir / "complaints.json"

    def list_orders(self) -> list[OrderRecord]:
        with self.orders_path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return [
            OrderRecord(
                order_id=item["order_id"],
                customer_phone=item.get("customer_phone"),
                status=item["status"],
                eta=item["eta"],
                summary=item["summary"],
            )
            for item in data
        ]

    def get_order(self, order_id: str | None) -> OrderRecord | None:
        if not order_id:
            return None
        for order in self.list_orders():
            if order.order_id == order_id:
                return order
        return None

    def save_complaint(self, complaint: ComplaintRecord) -> None:
        if self.complaints_path.exists():
            with self.complaints_path.open("r", encoding="utf-8") as handle:
                items = json.load(handle)
        else:
            items = []
        items.append(asdict(complaint))
        with self.complaints_path.open("w", encoding="utf-8") as handle:
            json.dump(items, handle, indent=2, ensure_ascii=False)
