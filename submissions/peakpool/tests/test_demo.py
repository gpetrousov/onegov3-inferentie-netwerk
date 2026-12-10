"""The core demo (docs/demo-script.md, steps 0 to 6): deterministic, and its key values. SIMULATED."""

from peakpool.demo import report, run


def test_two_runs_print_the_same_output(rules):
    assert report(rules) == report(rules)


def test_the_core_steps_match_the_demo_script(rules):
    result = run(rules)
    first, log = result["first"], result["log"]

    assert log["L1"].decision == "local" and log["L1"].executing_node == "gem-shared"  # step 0
    assert abs(log["L1"].credits - 0.0044) < 1e-9

    assert first["F1"].outcome == "refused" and "fail closed" in first["F1"].reason  # step 1

    assert first["B1"].outcome == "wait"  # step 2
    assert all(reason.startswith("bijzonder never") for _, reason in log["B1"].rejected_nodes)

    assert log["I1"].decision == "federated" and log["I1"].executing_node == "prov-dc1"  # step 3
    assert log["I1"].rejected_nodes == [
        ("min-rc1", "no free capacity opened to the network"),
        ("gem-shared", "model class middel not hosted"),
    ]
    assert abs(log["I1"].credits - 1.0) < 1e-9

    home_only = run(rules, federation=False)["log"]  # step 4: B2 starts earlier because I1 left
    assert log["B1"].executing_node == log["B2"].executing_node == "uvo-rc1"
    assert log["B2"].ts < home_only["B2"].ts

    balances = result["settlement"].balances  # step 5
    assert abs(balances["staat"] + 1.0) < 1e-9 and abs(balances["provincie"] - 1.0) < 1e-9
    assert abs(sum(balances.values())) < 1e-9
    assert "staat: -1.0000 credits (ministerie +0.0000, uitvoering -1.0000)" in report(rules)

    rows = result["occupancy"]  # step 6, at 10:05
    assert set(rows) == {"uvo-rc1", "min-rc1", "prov-dc1", "gem-shared"}
    assert rows["uvo-rc1"]["queue_length"] == 1  # B1
    assert rows["prov-dc1"]["guest_gpus_in_use"] == 1  # I1


def test_every_step_is_labelled_simulated(rules):
    text = report(rules)
    steps = text.split("\nStep ")[1:]
    assert text.startswith("SIMULATED") and len(steps) == 7
    assert all("SIMULATED" in step for step in steps)
