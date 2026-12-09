"""Whether a node can take guest work now: status, security, admission, reserve windows. Pure functions.

Node status (free GPUs, guests in use, clock) comes from the runtime as a NodeStatus; the rules come from
rules/nodes.yaml, rules/parameters.yaml and the starter's network. Simulated data only.
"""

import math
from dataclasses import dataclass
from datetime import datetime

from peakpool.contract import Node, Request
from peakpool.plugins.rules import Rules, opened_gpus


@dataclass
class NodeStatus:
    now: datetime
    free_gpus: int
    guest_gpus_in_use: int = 0
    reserve_gpus_lent: int = 0
    kritiek_guest_gpus_in_use: int = 0  # missing-model kritiek from other participants
    own_kritiek_waiting: int = 0


def window_open(now: datetime, hours: list[tuple[int, int]], weekends: bool) -> bool:
    """True inside a declared reserve window. [22, 6] wraps over midnight; weekends = Saturday and Sunday."""
    if weekends and now.weekday() >= 5:
        return True
    h = now.hour
    for start, end in hours:
        if (start <= h < end) if start < end else (h >= start or h < end):
            return True
    return False


def security_check(request: Request, node: Node, rules: Rules) -> tuple[str, str]:
    nr = rules.node_rules[node.id]
    if nr.status != "active":
        return "deny", f"node {nr.status}"
    if nr.security_level not in rules.accepted_security_levels:
        return "deny", f"security level {nr.security_level} not accepted"
    return "allow", f"security level {nr.security_level}"


def check(request: Request, node: Node, rules: Rules, status: NodeStatus) -> tuple[str, str]:
    """Admission control at the receiving node for one guest request needing one GPU."""
    nr = rules.node_rules[node.id]

    if (
        request.urgency == "kritiek"
    ):  # only under the missing-model exception: the 10% cap, not the opened share
        if status.own_kritiek_waiting > 0:
            return "wait", "host's own kritiek first"
        cap = math.floor(node.gpus * rules.params["kritiek"]["missing_model_max_host_share"] + 1e-9)
        used = status.kritiek_guest_gpus_in_use
        if used >= cap:
            return "wait", f"missing-model kritiek cap reached ({used} of {cap} GPU)"
        if status.free_gpus < 1:
            return "wait", "no free GPU"
        return (
            "allow",
            f"missing-model kritiek: {status.free_gpus} free, {used} of {cap} kritiek guest GPU in use",
        )

    # The host's kritiek reserve is not free for non-kritiek guests (lending it is the exception below).
    free = status.free_gpus - nr.reserve_gpus
    opened = opened_gpus(node)
    admission = min(free, opened - status.guest_gpus_in_use)
    if admission >= 1:
        in_use = status.guest_gpus_in_use
        return "allow", f"admission = min({free} free, {opened} opened − {in_use} in use) = {admission}"

    reserve_left = nr.reserve_gpus - status.reserve_gpus_lent
    if request.urgency == "batch" and reserve_left >= 1 and status.free_gpus >= 1:
        if window_open(status.now, nr.reserve_hours, nr.reserve_weekends):
            return "allow", "lent kritiek reserve inside a reserve window (batch only)"
        return "deny", "no free capacity opened to the network; reserve window closed"
    return "deny", "no free capacity opened to the network"
