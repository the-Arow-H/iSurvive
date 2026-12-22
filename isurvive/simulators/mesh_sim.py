"""SIMULATED offline mesh relay.

Models multi-hop LoRa/BLE-style store-and-forward with TTL, packet loss,
battery drain, and per-node deduplication. This is not a radio driver and
does not talk to hardware.
"""

from __future__ import annotations

import argparse
import random
from collections import deque
from dataclasses import dataclass, field, replace

SIMULATED_BANNER = (
    "SIMULATED — offline mesh relay "
    "(TTL, packet loss, battery drain, dedup, store-and-forward; not a live radio)"
)

DEFAULT_TTL = 8
DEFAULT_TX_DRAIN = 1.0
DEFAULT_RX_DRAIN = 0.4
DEFAULT_BATTERY = 100.0
MAX_PAYLOAD_BYTES = 512


class MeshError(ValueError):
    """Invalid simulator configuration or send request."""


@dataclass(frozen=True)
class Packet:
    packet_id: str
    origin: str
    dest: str
    payload: str
    ttl: int
    hop_count: int
    path: tuple[str, ...]

    def forwarded(self, hop: str) -> Packet:
        return replace(
            self,
            ttl=self.ttl - 1,
            hop_count=self.hop_count + 1,
            path=self.path + (hop,),
        )

    def as_dict(self) -> dict[str, object]:
        return {
            "packet_id": self.packet_id,
            "origin": self.origin,
            "dest": self.dest,
            "payload": self.payload,
            "ttl": self.ttl,
            "hop_count": self.hop_count,
            "path": list(self.path),
            "sender": self.path[-2] if len(self.path) >= 2 else (self.path[0] if self.path else ""),
        }


@dataclass
class Node:
    node_id: str
    battery: float = DEFAULT_BATTERY
    online: bool = True
    neighbors: set[str] = field(default_factory=set)
    seen: set[str] = field(default_factory=set)
    inbox: list[Packet] = field(default_factory=list)
    store: list[Packet] = field(default_factory=list)


@dataclass(frozen=True)
class Delivery:
    packet_id: str
    status: str
    packet: Packet | None
    hops: int
    detail: str
    events: tuple[str, ...] = ()

    @property
    def delivered(self) -> bool:
        return self.status == "delivered"


class MeshSimulator:
    """Deterministic when seeded. Every public result is from a simulation."""

    def __init__(
        self,
        *,
        loss_rate: float = 0.0,
        tx_drain: float = DEFAULT_TX_DRAIN,
        rx_drain: float = DEFAULT_RX_DRAIN,
        seed: int = 0,
        default_ttl: int = DEFAULT_TTL,
        store_limit: int = 32,
    ) -> None:
        if not 0.0 <= loss_rate <= 1.0:
            raise MeshError("loss_rate must be between 0.0 and 1.0")
        if tx_drain < 0 or rx_drain < 0:
            raise MeshError("battery drain must be >= 0")
        if default_ttl < 0:
            raise MeshError("default_ttl must be >= 0")
        if store_limit < 1:
            raise MeshError("store_limit must be >= 1")
        self.loss_rate = loss_rate
        self.tx_drain = tx_drain
        self.rx_drain = rx_drain
        self.default_ttl = default_ttl
        self.store_limit = store_limit
        self.rng = random.Random(seed)
        self.nodes: dict[str, Node] = {}
        self._seq = 0

    def add_node(
        self,
        node_id: str,
        *,
        battery: float = DEFAULT_BATTERY,
        online: bool = True,
    ) -> Node:
        node_id = _require_id(node_id, "node_id")
        if node_id in self.nodes:
            raise MeshError(f"duplicate node {node_id}")
        if battery < 0:
            raise MeshError("battery must be >= 0")
        node = Node(node_id=node_id, battery=float(battery), online=online and battery > 0)
        if battery <= 0:
            node.online = False
        self.nodes[node_id] = node
        return node

    def link(self, a: str, b: str) -> None:
        left = self._node(a)
        right = self._node(b)
        if left.node_id == right.node_id:
            raise MeshError("cannot link a node to itself")
        left.neighbors.add(right.node_id)
        right.neighbors.add(left.node_id)

    def set_online(self, node_id: str, online: bool) -> None:
        node = self._node(node_id)
        if online and node.battery <= 0:
            raise MeshError(f"{node_id} has no battery left")
        node.online = bool(online)

    def send(
        self,
        origin: str,
        dest: str,
        payload: str,
        *,
        ttl: int | None = None,
        packet_id: str | None = None,
    ) -> Delivery:
        origin_node = self._node(origin)
        dest_node = self._node(dest)
        payload = _require_payload(payload)
        ttl_value = self.default_ttl if ttl is None else ttl
        if not isinstance(ttl_value, int) or isinstance(ttl_value, bool) or ttl_value < 0:
            raise MeshError("ttl must be an integer >= 0")
        pid = packet_id or self._next_id()
        pid = _require_id(pid, "packet_id")
        events: list[str] = [f"SIMULATED originate {pid} {origin}->{dest} ttl={ttl_value}"]

        if not origin_node.online:
            return Delivery(pid, "origin_offline", None, 0, f"{origin} is offline", tuple(events))
        if pid in origin_node.seen:
            events.append(f"SIMULATED dedup drop {pid} at {origin}")
            return Delivery(pid, "duplicate", None, 0, f"duplicate {pid} at origin", tuple(events))

        packet = Packet(
            packet_id=pid,
            origin=origin_node.node_id,
            dest=dest_node.node_id,
            payload=payload,
            ttl=ttl_value,
            hop_count=0,
            path=(origin_node.node_id,),
        )
        origin_node.seen.add(pid)

        if origin_node.node_id == dest_node.node_id:
            origin_node.inbox.append(packet)
            events.append(f"SIMULATED local deliver {pid} at {origin}")
            return Delivery(pid, "delivered", packet, 0, "delivered locally", tuple(events))

        return self._forward_from(origin_node, packet, events)

    def tick(self) -> list[Delivery]:
        """Retry packets held for store-and-forward."""
        results: list[Delivery] = []
        for node in self.nodes.values():
            held = list(node.store)
            node.store.clear()
            for packet in held:
                events = [f"SIMULATED store-and-forward retry {packet.packet_id} at {node.node_id}"]
                if not node.online:
                    self._store(node, packet, events)
                    results.append(
                        Delivery(
                            packet.packet_id,
                            "stored",
                            packet,
                            packet.hop_count,
                            f"{node.node_id} still offline",
                            tuple(events),
                        )
                    )
                    continue
                results.append(self._forward_from(node, packet, events))
        return results

    def route(self, origin: str, dest: str) -> tuple[str, ...] | None:
        """Shortest path over currently online nodes, including endpoints."""
        if origin not in self.nodes or dest not in self.nodes:
            raise MeshError("unknown node in route")
        if not self.nodes[origin].online or not self.nodes[dest].online:
            return None
        if origin == dest:
            return (origin,)
        queue: deque[tuple[str, ...]] = deque([(origin,)])
        seen = {origin}
        while queue:
            path = queue.popleft()
            current = path[-1]
            for neighbor in sorted(self.nodes[current].neighbors):
                if neighbor in seen:
                    continue
                node = self.nodes[neighbor]
                if not node.online:
                    continue
                next_path = path + (neighbor,)
                if neighbor == dest:
                    return next_path
                seen.add(neighbor)
                queue.append(next_path)
        return None

    def _forward_from(self, holder: Node, packet: Packet, events: list[str]) -> Delivery:
        current = holder
        while packet.dest != current.node_id:
            if packet.ttl <= 0:
                events.append(f"SIMULATED ttl expired {packet.packet_id} at {current.node_id}")
                return Delivery(
                    packet.packet_id,
                    "ttl_expired",
                    packet,
                    packet.hop_count,
                    f"ttl exhausted at {current.node_id}",
                    tuple(events),
                )
            path = self.route(current.node_id, packet.dest)
            if path is None or len(path) < 2:
                self._store(current, packet, events)
                return Delivery(
                    packet.packet_id,
                    "stored",
                    packet,
                    packet.hop_count,
                    f"no online path from {current.node_id} to {packet.dest}",
                    tuple(events),
                )
            nxt = self.nodes[path[1]]
            hop_result = self._transmit(current, nxt, packet, events)
            if hop_result is not None:
                return hop_result
            packet = packet.forwarded(nxt.node_id)
            current = nxt
            if packet.ttl < 0:
                events.append(f"SIMULATED ttl expired {packet.packet_id} at {current.node_id}")
                return Delivery(
                    packet.packet_id,
                    "ttl_expired",
                    packet,
                    packet.hop_count,
                    f"ttl exhausted at {current.node_id}",
                    tuple(events),
                )

        current.inbox.append(packet)
        events.append(
            f"SIMULATED deliver {packet.packet_id} at {current.node_id} hops={packet.hop_count}"
        )
        return Delivery(
            packet.packet_id,
            "delivered",
            packet,
            packet.hop_count,
            f"delivered to {current.node_id}",
            tuple(events),
        )

    def _transmit(
        self,
        sender: Node,
        receiver: Node,
        packet: Packet,
        events: list[str],
    ) -> Delivery | None:
        if not sender.online:
            self._store(sender, packet, events)
            return Delivery(
                packet.packet_id,
                "stored",
                packet,
                packet.hop_count,
                f"{sender.node_id} went offline",
                tuple(events),
            )
        if sender.battery < self.tx_drain:
            sender.battery = 0.0
            sender.online = False
            events.append(f"SIMULATED battery empty {sender.node_id} before tx")
            return Delivery(
                packet.packet_id,
                "battery_exhausted",
                packet,
                packet.hop_count,
                f"{sender.node_id} battery exhausted",
                tuple(events),
            )

        sender.battery = _drain(sender.battery, self.tx_drain)
        events.append(
            f"SIMULATED tx {packet.packet_id} {sender.node_id}->{receiver.node_id} "
            f"battery={sender.battery:.1f}"
        )
        if sender.battery <= 0:
            sender.online = False
            events.append(f"SIMULATED node offline {sender.node_id} (battery)")

        if self.rng.random() < self.loss_rate:
            events.append(f"SIMULATED packet loss {packet.packet_id} on {sender.node_id}->{receiver.node_id}")
            return Delivery(
                packet.packet_id,
                "lost",
                packet,
                packet.hop_count,
                f"lost on hop {sender.node_id}->{receiver.node_id}",
                tuple(events),
            )

        if not receiver.online:
            self._store(sender, packet, events)
            return Delivery(
                packet.packet_id,
                "stored",
                packet,
                packet.hop_count,
                f"{receiver.node_id} is offline",
                tuple(events),
            )

        if receiver.battery < self.rx_drain:
            receiver.battery = 0.0
            receiver.online = False
            events.append(f"SIMULATED battery empty {receiver.node_id} before rx")
            self._store(sender, packet, events)
            return Delivery(
                packet.packet_id,
                "stored",
                packet,
                packet.hop_count,
                f"{receiver.node_id} battery exhausted",
                tuple(events),
            )

        receiver.battery = _drain(receiver.battery, self.rx_drain)
        events.append(
            f"SIMULATED rx {packet.packet_id} at {receiver.node_id} battery={receiver.battery:.1f}"
        )
        if receiver.battery <= 0:
            receiver.online = False
            events.append(f"SIMULATED node offline {receiver.node_id} (battery)")

        if packet.packet_id in receiver.seen:
            events.append(f"SIMULATED dedup drop {packet.packet_id} at {receiver.node_id}")
            return Delivery(
                packet.packet_id,
                "duplicate",
                packet,
                packet.hop_count,
                f"duplicate {packet.packet_id} at {receiver.node_id}",
                tuple(events),
            )
        receiver.seen.add(packet.packet_id)
        return None

    def _store(self, node: Node, packet: Packet, events: list[str]) -> None:
        if any(held.packet_id == packet.packet_id for held in node.store):
            events.append(f"SIMULATED store skip duplicate {packet.packet_id} at {node.node_id}")
            return
        if len(node.store) >= self.store_limit:
            dropped = node.store.pop(0)
            events.append(f"SIMULATED store overflow drop {dropped.packet_id} at {node.node_id}")
        node.store.append(packet)
        events.append(f"SIMULATED stored {packet.packet_id} at {node.node_id}")

    def _node(self, node_id: str) -> Node:
        try:
            return self.nodes[node_id]
        except KeyError as exc:
            raise MeshError(f"unknown node {node_id}") from exc

    def _next_id(self) -> str:
        self._seq += 1
        return f"pkt-{self._seq:04d}"


def build_line(*node_ids: str, **kwargs: object) -> MeshSimulator:
    if len(node_ids) < 2:
        raise MeshError("line topology needs at least two nodes")
    sim = MeshSimulator(**kwargs)  # type: ignore[arg-type]
    for node_id in node_ids:
        sim.add_node(node_id)
    for left, right in zip(node_ids, node_ids[1:]):
        sim.link(left, right)
    return sim


def run_demo(seed: int = 7) -> list[str]:
    """Run a small SIMULATED mesh and return printable lines."""
    lines = [SIMULATED_BANNER]
    sim = build_line("alpha", "bravo", "charlie", "delta", seed=seed, loss_rate=0.0)
    delivered = sim.send("alpha", "delta", "rally at north spur", ttl=6, packet_id="demo-1")
    lines.extend(delivered.events)
    lines.append(
        f"SIMULATED result status={delivered.status} hops={delivered.hops} "
        f"path={list(delivered.packet.path) if delivered.packet else []}"
    )

    sim.set_online("bravo", False)
    stored = sim.send("alpha", "charlie", "hold until bravo returns", ttl=6, packet_id="demo-2")
    lines.extend(stored.events)
    lines.append(f"SIMULATED result status={stored.status} detail={stored.detail}")
    sim.set_online("bravo", True)
    retries = sim.tick()
    for item in retries:
        lines.extend(item.events)
        lines.append(f"SIMULATED retry status={item.status} hops={item.hops}")

    lossy = build_line("alpha", "bravo", "charlie", seed=seed, loss_rate=1.0)
    lost = lossy.send("alpha", "charlie", "this hop always drops", packet_id="demo-loss")
    lines.extend(lost.events)
    lines.append(f"SIMULATED result status={lost.status}")

    dup = sim.send("alpha", "delta", "replay", packet_id="demo-1")
    lines.extend(dup.events)
    lines.append(f"SIMULATED result status={dup.status}")

    batteries = ", ".join(
        f"{node_id}={sim.nodes[node_id].battery:.1f}" for node_id in ("alpha", "bravo", "charlie", "delta")
    )
    lines.append(f"SIMULATED batteries {batteries}")
    lines.append("SIMULATED — end of mesh relay demo")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m isurvive.simulators.mesh_sim",
        description="SIMULATED offline mesh relay. Not a live radio.",
    )
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args(argv)
    print(SIMULATED_BANNER)
    for line in run_demo(seed=args.seed)[1:]:
        print(line)
    return 0


def _require_id(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise MeshError(f"{label} must be a non-empty string")
    cleaned = value.strip()
    if any(ch.isspace() for ch in cleaned):
        raise MeshError(f"{label} must not contain whitespace")
    return cleaned


def _require_payload(payload: str) -> str:
    if not isinstance(payload, str):
        raise MeshError("payload must be a string")
    encoded = payload.encode("utf-8")
    if not encoded:
        raise MeshError("payload must be non-empty")
    if len(encoded) > MAX_PAYLOAD_BYTES:
        raise MeshError(f"payload exceeds {MAX_PAYLOAD_BYTES} bytes")
    return payload


def _drain(battery: float, cost: float) -> float:
    remaining = battery - cost
    return 0.0 if remaining < 0 else remaining


if __name__ == "__main__":
    raise SystemExit(main())
