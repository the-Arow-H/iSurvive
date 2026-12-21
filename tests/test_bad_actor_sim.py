from isurvive.simulators.bad_actor_sim import (
    SIMULATED_BANNER,
    BadActorDetector,
    main,
    observe_delivery,
    run_demo,
)
from isurvive.simulators.mesh_sim import build_line


def _clean_packet(**overrides):
    packet = {
        "packet_id": "p-clean",
        "origin": "alpha",
        "dest": "charlie",
        "payload": "ok",
        "ttl": 5,
        "hop_count": 2,
        "path": ["alpha", "bravo", "charlie"],
        "sender": "bravo",
    }
    packet.update(overrides)
    return packet


def test_banner_and_cli_are_simulated(capsys):
    assert "SIMULATED" in SIMULATED_BANNER
    lines = run_demo()
    assert lines[0].startswith("SIMULATED")
    assert any("replay_flood" in line for line in lines)
    assert any("forged_hop_count" in line for line in lines)
    assert any("malformed" in line for line in lines)
    assert any("spoofed" in line for line in lines)
    assert main([]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0].startswith("SIMULATED")


def test_clean_relay_has_no_findings():
    sim = build_line("alpha", "bravo", "charlie", seed=1)
    delivered = sim.send("alpha", "charlie", "clean", packet_id="ok-1")
    assert delivered.packet is not None
    detector = BadActorDetector()
    findings = observe_delivery(detector, sim, delivered.packet, now=1.0)
    assert findings == []


def test_replay_flood_trips_inside_window():
    detector = BadActorDetector(window=5.0, replay_threshold=3)
    kinds = []
    for i in range(3):
        findings = detector.inspect(_clean_packet(packet_id="flood-1"), now=float(i))
        kinds.extend(item.kind for item in findings)
    assert "replay_flood" in kinds


def test_replay_window_expires_old_copies():
    detector = BadActorDetector(window=2.0, replay_threshold=3)
    detector.inspect(_clean_packet(packet_id="flood-2"), now=0.0)
    detector.inspect(_clean_packet(packet_id="flood-2"), now=0.5)
    later = detector.inspect(_clean_packet(packet_id="flood-2"), now=3.0)
    assert all(item.kind != "replay_flood" for item in later)


def test_forged_hop_count_detected():
    detector = BadActorDetector()
    findings = detector.inspect(_clean_packet(packet_id="forge", hop_count=9), now=1.0)
    assert any(item.kind == "forged_hop_count" for item in findings)


def test_hop_count_jump_across_observations():
    detector = BadActorDetector()
    first = detector.inspect(
        _clean_packet(packet_id="jump", hop_count=1, path=["alpha", "bravo"], dest="bravo", sender="alpha"),
        now=1.0,
        receiver="bravo",
        neighbors={"alpha", "charlie"},
        known_nodes={"alpha", "bravo", "charlie"},
    )
    assert first == []
    second = detector.inspect(_clean_packet(packet_id="jump", hop_count=4), now=2.0)
    assert any(item.kind == "forged_hop_count" for item in second)


def test_malformed_packets_detected():
    detector = BadActorDetector()
    missing = detector.inspect({"packet_id": "x"}, now=1.0)
    assert any(item.kind == "malformed" for item in missing)
    bad_ttl = detector.inspect(_clean_packet(ttl=-3), now=2.0)
    assert any(item.kind == "malformed" for item in bad_ttl)
    not_mapping = detector.inspect("nope", now=3.0)
    assert any(item.kind == "malformed" for item in not_mapping)
    empty_id = detector.inspect(_clean_packet(packet_id=""), now=4.0)
    assert any(item.kind == "malformed" for item in empty_id)


def test_spoofed_sender_and_unknown_path():
    detector = BadActorDetector()
    spoof = detector.inspect(
        _clean_packet(packet_id="spoof", sender="mallory"),
        now=1.0,
        receiver="charlie",
        neighbors={"bravo"},
        known_nodes={"alpha", "bravo", "charlie"},
    )
    assert any(item.kind == "spoofed" for item in spoof)
    unknown = detector.inspect(
        _clean_packet(packet_id="ghost", path=["alpha", "mallory", "charlie"], sender="mallory"),
        now=2.0,
        receiver="charlie",
        neighbors={"bravo"},
        known_nodes={"alpha", "bravo", "charlie"},
    )
    assert any(item.kind == "spoofed" for item in unknown)


def test_path_loop_is_spoofed():
    detector = BadActorDetector()
    findings = detector.inspect(
        _clean_packet(
            packet_id="loop",
            hop_count=3,
            path=["alpha", "bravo", "alpha", "charlie"],
            sender="alpha",
        ),
        now=1.0,
    )
    assert any(item.kind == "spoofed" for item in findings)
