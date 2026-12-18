from optimizer import SLOTS, optimize


def player(pid, free):
    return {"id": pid, "av": {s: (1 if s in free else 0) for s in SLOTS}}


def test_no_double_booking():
    everyone = set(SLOTS)
    state = {
        "players": [player(f"p{i}", everyone) for i in range(1, 6)],
        "camps": [
            {"id": "a", "pl": ["p1", "p2", "p3"], "n": 1},
            {"id": "b", "pl": ["p3", "p4", "p5"], "n": 1},
        ],
    }
    asg = optimize(state)["asg"]
    assert len(asg) == 2 and asg["a:0"] != asg["b:0"]


def test_respects_unavailability():
    state = {
        "players": [player("p1", {"41"}), player("p2", {"41", "51"})],
        "camps": [{"id": "a", "pl": ["p1", "p2"], "n": 1}],
    }
    assert optimize(state)["asg"] == {"a:0": "41"}


def test_unplaceable_campaign_is_left_out():
    state = {
        "players": [player("p1", {"01"}), player("p2", {"11"})],
        "camps": [{"id": "a", "pl": ["p1", "p2"], "n": 1}],
    }
    assert optimize(state)["asg"] == {}
