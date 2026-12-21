import pytest

from isurvive.simulators.mesh_sim import (
    SIMULATED_BANNER,
    MeshError,
    MeshSimulator,
    build_line,
    main,
    run_demo,
)


def test_banner_says_simulated():
    assert "SIMULATED" in SIMULATED_BANNER
    lines = run_demo()
    assert lines[0].startswith("SIMULATED")
    assert all("SIMULATED" in line for line in lines)


def test_cli_prints_simulated(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0].startswith("SIMULATED")
    assert "SIMULATED" in out


def test_multi_hop_delivery_records_path_and_ttl():
    sim = build_line("a", "b", "c", "d", seed=1)
    result = sim.send("a", "d", "hello mesh", ttl=6, packet_id="p1")
    assert result.delivered
    assert result.hops == 3
    assert result.packet is not None
    assert result.packet.path == ("a", "b", "c", "d")
    assert result.packet.ttl == 3
    assert result.packet.hop_count == 3
    assert sim.nodes["d"].inbox[0].payload == "hello mesh"


def test_ttl_exhaustion_drops_before_destination():
    sim = build_line("a", "b", "c", "d", seed=1)
    result = sim.send("a", "d", "too far", ttl=2, packet_id="short")
    assert result.status == "ttl_expired"
    assert sim.nodes["d"].inbox == []


def test_packet_loss_rate_one_never_delivers():
    sim = build_line("a", "b", "c", seed=1, loss_rate=1.0)
    result = sim.send("a", "c", "drop me", packet_id="lost-1")
    assert result.status == "lost"
    assert sim.nodes["c"].inbox == []


def test_zero_loss_is_deterministic():
    first = build_line("a", "b", "c", seed=99, loss_rate=0.0).send("a", "c", "ok", packet_id="z")
    second = build_line("a", "b", "c", seed=99, loss_rate=0.0).send("a", "c", "ok", packet_id="z")
    assert first.status == second.status == "delivered"


def test_battery_drain_and_offline_on_empty():
    sim = MeshSimulator(tx_drain=2.0, rx_drain=1.0, seed=1)
    sim.add_node("a", battery=5.0)
    sim.add_node("b", battery=1.0)
    sim.link("a", "b")
    result = sim.send("a", "b", "costly", packet_id="bat-1")
    assert result.delivered
    assert sim.nodes["a"].battery == 3.0
    assert sim.nodes["b"].battery == 0.0
    assert sim.nodes["b"].online is False
    blocked = sim.send("b", "a", "no power", packet_id="bat-2")
    assert blocked.status == "origin_offline"


def test_sender_without_tx_budget_fails():
    sim = MeshSimulator(tx_drain=3.0, rx_drain=0.1, seed=1)
    sim.add_node("a", battery=2.0)
    sim.add_node("b", battery=10.0)
    sim.link("a", "b")
    result = sim.send("a", "b", "need three", packet_id="bat-3")
    assert result.status == "battery_exhausted"
    assert sim.nodes["a"].online is False


def test_dedup_rejects_replayed_packet_id():
    sim = build_line("a", "b", "c", seed=1)
    first = sim.send("a", "c", "once", packet_id="dup-1")
    second = sim.send("a", "c", "twice", packet_id="dup-1")
    assert first.delivered
    assert second.status == "duplicate"
    assert len(sim.nodes["c"].inbox) == 1


def test_store_and_forward_waits_for_offline_relay():
    sim = build_line("a", "b", "c", seed=1)
    sim.set_online("b", False)
    stored = sim.send("a", "c", "wait for bravo", packet_id="sf-1")
    assert stored.status == "stored"
    assert sim.nodes["a"].store
    sim.set_online("b", True)
    retries = sim.tick()
    assert retries
    assert retries[0].delivered
    assert sim.nodes["c"].inbox[0].packet_id == "sf-1"
    assert sim.nodes["a"].store == []


def test_local_delivery_and_validation():
    sim = MeshSimulator()
    sim.add_node("solo")
    local = sim.send("solo", "solo", "note to self", packet_id="self-1")
    assert local.delivered
    assert local.hops == 0
    with pytest.raises(MeshError):
        sim.add_node("solo")
    with pytest.raises(MeshError):
        MeshSimulator(loss_rate=1.5)
    with pytest.raises(MeshError):
        sim.send("solo", "missing", "nope")
    with pytest.raises(MeshError):
        sim.send("solo", "solo", "")
    with pytest.raises(MeshError):
        sim.link("solo", "solo")


def test_route_ignores_offline_nodes():
    sim = build_line("a", "b", "c", seed=1)
    assert sim.route("a", "c") == ("a", "b", "c")
    sim.set_online("b", False)
    assert sim.route("a", "c") is None
