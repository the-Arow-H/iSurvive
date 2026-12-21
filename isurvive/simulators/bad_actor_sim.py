"""SIMULATED bad-actor / anomaly detector for mesh relay packets.

Flags replay floods, forged hop counts, and malformed or spoofed relay
packets. This is a prototype over the mesh simulator, not a live monitor.
"""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Any, Mapping

from isurvive.simulators.mesh_sim import SIMULATED_BANNER as MESH_BANNER
from isurvive.simulators.mesh_sim import MeshSimulator, Packet, build_line

SIMULATED_BANNER = (
    "SIMULATED — bad-actor / anomaly detector "
    "(replay flood, forged hop count, malformed/spoofed relay; not a live monitor)"
)

REQUIRED_FIELDS = ("packet_id", "origin", "dest", "payload", "ttl", "hop_count", "path")
DEFAULT_WINDOW = 10.0
DEFAULT_REPLAY_THRESHOLD = 3
DEFAULT_MAX_HOPS = 16
DEFAULT_MAX_PAYLOAD = 512


@dataclass(frozen=True)
class Finding:
    kind: str
    packet_id: str | None
    detail: str

    def as_line(self) -> str:
        pid = self.packet_id or "-"
        return f"SIMULATED finding kind={self.kind} packet_id={pid} detail={self.detail}"


class BadActorDetector:
    """Sliding-window detector. Call inspect() once per observed packet."""

    def __init__(
        self,
        *,
        window: float = DEFAULT_WINDOW,
        replay_threshold: int = DEFAULT_REPLAY_THRESHOLD,
        max_hops: int = DEFAULT_MAX_HOPS,
        max_payload: int = DEFAULT_MAX_PAYLOAD,
    ) -> None:
        if window <= 0:
            raise ValueError("window must be > 0")
        if replay_threshold < 2:
            raise ValueError("replay_threshold must be >= 2")
        if max_hops < 1:
            raise ValueError("max_hops must be >= 1")
        if max_payload < 1:
            raise ValueError("max_payload must be >= 1")
        self.window = float(window)
        self.replay_threshold = replay_threshold
        self.max_hops = max_hops
        self.max_payload = max_payload
        self._arrivals: dict[str, deque[float]] = defaultdict(deque)
        self._last_hop: dict[str, int] = {}
        self._last_path: dict[str, tuple[str, ...]] = {}

    def inspect(
        self,
        packet: Packet | Mapping[str, Any] | Any,
        *,
        now: float,
        receiver: str | None = None,
        neighbors: set[str] | None = None,
        known_nodes: set[str] | None = None,
    ) -> list[Finding]:
        findings: list[Finding] = []
        raw = _as_mapping(packet)
        packet_id = _as_optional_str(raw.get("packet_id")) if raw is not None else None

        malformed = _malformed_findings(raw, packet_id, self.max_hops, self.max_payload)
        findings.extend(malformed)

        if raw is None:
            return findings

        if packet_id:
            findings.extend(self._replay_findings(packet_id, now))

        if not malformed:
            findings.extend(_forged_hop_findings(raw, packet_id, self._last_hop, self._last_path))
            findings.extend(
                _spoof_findings(
                    raw,
                    packet_id,
                    receiver=receiver,
                    neighbors=neighbors,
                    known_nodes=known_nodes,
                )
            )
            hop = raw.get("hop_count")
            path = _as_path(raw.get("path"))
            if packet_id and isinstance(hop, int) and not isinstance(hop, bool) and path is not None:
                self._last_hop[packet_id] = hop
                self._last_path[packet_id] = path

        return findings

    def _replay_findings(self, packet_id: str, now: float) -> list[Finding]:
        arrivals = self._arrivals[packet_id]
        cutoff = now - self.window
        while arrivals and arrivals[0] < cutoff:
            arrivals.popleft()
        arrivals.append(now)
        if len(arrivals) >= self.replay_threshold:
            return [
                Finding(
                    "replay_flood",
                    packet_id,
                    f"{len(arrivals)} copies of {packet_id} inside {self.window:g}s window",
                )
            ]
        return []


def observe_delivery(
    detector: BadActorDetector,
    sim: MeshSimulator,
    packet: Packet,
    *,
    now: float,
) -> list[Finding]:
    """Inspect a delivered SIMULATED packet at its destination."""
    dest = sim.nodes[packet.dest]
    sender = packet.path[-2] if len(packet.path) >= 2 else packet.origin
    view = packet.as_dict()
    view["sender"] = sender
    return detector.inspect(
        view,
        now=now,
        receiver=packet.dest,
        neighbors=set(dest.neighbors),
        known_nodes=set(sim.nodes),
    )


def run_demo() -> list[str]:
    lines = [SIMULATED_BANNER, MESH_BANNER]
    sim = build_line("alpha", "bravo", "charlie", seed=1)
    detector = BadActorDetector(window=5.0, replay_threshold=3)

    delivered = sim.send("alpha", "charlie", "clean relay", packet_id="clean-1")
    lines.extend(delivered.events)
    if delivered.packet is None:
        lines.append("SIMULATED clean packet failed to deliver")
    else:
        clean = observe_delivery(detector, sim, delivered.packet, now=1.0)
        lines.append(f"SIMULATED clean findings={len(clean)}")

    replay_hits = 0
    for i in range(4):
        findings = detector.inspect(
            {
                "packet_id": "replay-1",
                "origin": "alpha",
                "dest": "charlie",
                "payload": "again",
                "ttl": 5,
                "hop_count": 2,
                "path": ["alpha", "bravo", "charlie"],
                "sender": "bravo",
            },
            now=2.0 + i * 0.2,
            receiver="charlie",
            neighbors={"bravo"},
            known_nodes=set(sim.nodes),
        )
        replay_hits += sum(1 for item in findings if item.kind == "replay_flood")
        lines.extend(item.as_line() for item in findings)
    lines.append(f"SIMULATED replay_flood hits={replay_hits}")

    forged = detector.inspect(
        {
            "packet_id": "forge-1",
            "origin": "alpha",
            "dest": "charlie",
            "payload": "short path",
            "ttl": 5,
            "hop_count": 7,
            "path": ["alpha", "bravo", "charlie"],
            "sender": "bravo",
        },
        now=4.0,
        receiver="charlie",
        neighbors={"bravo"},
        known_nodes=set(sim.nodes),
    )
    lines.extend(item.as_line() for item in forged)

    malformed = detector.inspect(
        {"packet_id": "", "origin": "alpha", "ttl": -1, "hop_count": "nope"},
        now=5.0,
    )
    lines.extend(item.as_line() for item in malformed)

    spoofed = detector.inspect(
        {
            "packet_id": "spoof-1",
            "origin": "alpha",
            "dest": "charlie",
            "payload": "not from bravo",
            "ttl": 4,
            "hop_count": 2,
            "path": ["alpha", "bravo", "charlie"],
            "sender": "mallory",
        },
        now=6.0,
        receiver="charlie",
        neighbors={"bravo"},
        known_nodes={"alpha", "bravo", "charlie"},
    )
    lines.extend(item.as_line() for item in spoofed)
    lines.append("SIMULATED — end of bad-actor demo")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m isurvive.simulators.bad_actor_sim",
        description="SIMULATED bad-actor detector. Not a live monitor.",
    )
    parser.parse_args(argv)
    print(SIMULATED_BANNER)
    for line in run_demo()[1:]:
        print(line)
    return 0


def _as_mapping(packet: Any) -> dict[str, Any] | None:
    if isinstance(packet, Packet):
        return packet.as_dict()
    if isinstance(packet, Mapping):
        return dict(packet)
    return None


def _as_optional_str(value: Any) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _as_path(value: Any) -> tuple[str, ...] | None:
    if not isinstance(value, (list, tuple)):
        return None
    path: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            return None
        path.append(item.strip())
    return tuple(path)


def _malformed_findings(
    raw: dict[str, Any] | None,
    packet_id: str | None,
    max_hops: int,
    max_payload: int,
) -> list[Finding]:
    if raw is None:
        return [Finding("malformed", None, "packet is not a mapping")]
    findings: list[Finding] = []
    missing = [field for field in REQUIRED_FIELDS if field not in raw]
    if missing:
        findings.append(Finding("malformed", packet_id, f"missing fields: {', '.join(missing)}"))

    pid = raw.get("packet_id")
    if "packet_id" in raw and (not isinstance(pid, str) or not pid.strip()):
        findings.append(Finding("malformed", packet_id, "packet_id must be a non-empty string"))

    for field in ("origin", "dest"):
        value = raw.get(field)
        if field in raw and (not isinstance(value, str) or not value.strip()):
            findings.append(Finding("malformed", packet_id, f"{field} must be a non-empty string"))

    payload = raw.get("payload")
    if "payload" in raw:
        if not isinstance(payload, str) or payload == "":
            findings.append(Finding("malformed", packet_id, "payload must be a non-empty string"))
        elif len(payload.encode("utf-8")) > max_payload:
            findings.append(Finding("malformed", packet_id, "payload exceeds size limit"))

    ttl = raw.get("ttl")
    if "ttl" in raw and (not isinstance(ttl, int) or isinstance(ttl, bool) or ttl < 0):
        findings.append(Finding("malformed", packet_id, "ttl must be an integer >= 0"))

    hop = raw.get("hop_count")
    if "hop_count" in raw and (
        not isinstance(hop, int) or isinstance(hop, bool) or hop < 0 or hop > max_hops
    ):
        findings.append(
            Finding("malformed", packet_id, f"hop_count must be an integer in 0..{max_hops}")
        )

    if "path" in raw and _as_path(raw.get("path")) is None:
        findings.append(Finding("malformed", packet_id, "path must be a list of non-empty node ids"))
    elif "path" in raw:
        path = _as_path(raw.get("path"))
        if path is not None and len(path) == 0:
            findings.append(Finding("malformed", packet_id, "path must not be empty"))

    return findings


def _forged_hop_findings(
    raw: dict[str, Any],
    packet_id: str | None,
    last_hop: dict[str, int],
    last_path: dict[str, tuple[str, ...]],
) -> list[Finding]:
    findings: list[Finding] = []
    hop = raw["hop_count"]
    path = _as_path(raw["path"])
    origin = raw["origin"].strip()
    if path is None:
        return findings
    if path[0] != origin:
        findings.append(Finding("forged_hop_count", packet_id, "path[0] does not match origin"))
    expected = len(path) - 1
    if hop != expected:
        findings.append(
            Finding(
                "forged_hop_count",
                packet_id,
                f"hop_count {hop} does not match path length {expected}",
            )
        )
    if packet_id and packet_id in last_hop:
        previous = last_hop[packet_id]
        if hop < previous:
            findings.append(
                Finding("forged_hop_count", packet_id, f"hop_count decreased from {previous} to {hop}")
            )
        elif hop > previous + 1:
            findings.append(
                Finding(
                    "forged_hop_count",
                    packet_id,
                    f"hop_count jumped from {previous} to {hop}",
                )
            )
        prior_path = last_path.get(packet_id)
        if prior_path and path[: len(prior_path)] != prior_path and hop >= previous:
            findings.append(
                Finding("spoofed", packet_id, "path rewritten relative to earlier observation")
            )
    return findings


def _spoof_findings(
    raw: dict[str, Any],
    packet_id: str | None,
    *,
    receiver: str | None,
    neighbors: set[str] | None,
    known_nodes: set[str] | None,
) -> list[Finding]:
    findings: list[Finding] = []
    path = _as_path(raw.get("path"))
    if path is None:
        return findings
    hop = raw.get("hop_count")
    expected_tip = path[-1]
    expected_sender = path[0] if len(path) == 1 else path[-2]
    sender = raw.get("sender")
    if sender is None:
        sender = expected_sender
    if not isinstance(sender, str) or not sender.strip():
        findings.append(Finding("spoofed", packet_id, "sender must be a non-empty string"))
        return findings
    sender = sender.strip()
    if sender != expected_sender:
        findings.append(
            Finding(
                "spoofed",
                packet_id,
                f"sender {sender} does not match previous hop {expected_sender}",
            )
        )
    dest = raw.get("dest")
    if receiver and expected_tip != receiver:
        findings.append(
            Finding("spoofed", packet_id, f"path tip {expected_tip} does not match receiver {receiver}")
        )
    if (
        isinstance(dest, str)
        and dest.strip()
        and receiver
        and receiver == dest.strip()
        and expected_tip != dest.strip()
    ):
        findings.append(Finding("spoofed", packet_id, "destination does not match path tip"))
    if isinstance(hop, int) and not isinstance(hop, bool) and hop == 0 and sender != path[0]:
        findings.append(Finding("spoofed", packet_id, "origin hop sender must match origin"))
    if neighbors is not None and sender != receiver and sender not in neighbors:
        findings.append(
            Finding("spoofed", packet_id, f"sender {sender} is not a neighbor of receiver")
        )
    if known_nodes is not None:
        unknown = [node for node in path if node not in known_nodes]
        if unknown:
            findings.append(
                Finding("spoofed", packet_id, f"path contains unknown nodes: {', '.join(unknown)}")
            )
        origin = raw.get("origin")
        if isinstance(origin, str) and origin.strip() and origin.strip() not in known_nodes:
            findings.append(Finding("spoofed", packet_id, "origin is not a known node"))
    if len(path) != len(set(path)):
        findings.append(Finding("spoofed", packet_id, "path contains a loop"))
    return findings


if __name__ == "__main__":
    raise SystemExit(main())
