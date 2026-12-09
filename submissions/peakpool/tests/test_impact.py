"""PeakPool's displacement rule in the starter simulator: the hard rules still hold. SIMULATED."""

from inferentienet import simulate
from inferentienet.model import load_world

from peakpool.impact import make_route
from peakpool.plugins.rules import load_rules


def test_bijzonder_never_leaves_and_vertrouwelijk_needs_a_slice():
    world = load_world()
    rules = load_rules(world=world)
    original = simulate.route
    simulate.route = make_route(rules)
    try:
        result = simulate.run(world, "piek-uitvoering", "coordinated")
    finally:
        simulate.route = original
    owner = {s.id: s.owner for s in world.network.sites.values()}
    for r in result.records:
        if not r.site:
            continue
        if r.data_class == "bijzonder":
            assert owner[r.site] == r.org
        if r.data_class == "vertrouwelijk" and owner[r.site] != r.org:
            node = rules.node_rules[r.site]
            assert node.dedicated_slice and r.org in node.processing_agreements
