"""Decision log: one metadata-only JSON line per request, never prompts or outputs. settle() reads it.

A line is built once a request has run, with its final decision, or when it is refused. Only the fields
in rules/parameters.yaml (log.fields) may be written: a record carrying anything else, such as a prompt
or an output, is refused. Signing and hash-chaining are described in governance.md, not built.
"""

import dataclasses
import json
from datetime import datetime, timedelta
from pathlib import Path

from inferentienet.model import load_world

from peakpool.contract import LogRecord, Request
from peakpool.plugins.participants import participant_of
from peakpool.plugins.rules import Rules
from peakpool.router.home_queue import Job
from peakpool.settlement.credits import credits_for

SITES = load_world().network.sites


def ran(job: Job, node_id: str, rules: Rules, day: datetime) -> LogRecord:
    """The log line of a job that has run on node_id."""
    request, decision = job.request, job.decision
    owner = rules.nodes[node_id].owner
    return LogRecord(
        request_id=request.id,
        ts=(day + timedelta(seconds=job.started_s)).isoformat(),
        requesting_org=request.requesting_org,
        participant=participant_of(request.requesting_org, rules),
        data_class=request.data_class,
        urgency=request.urgency,
        task_type=request.task_type,
        decision=decision.outcome,
        routing_reason=decision.reason,
        rejected_nodes=decision.rejected,
        executing_node=node_id,
        executing_participant=participant_of(owner, rules) if owner else None,  # None: external provider
        size_class=job.size_class,
        model=rules.size_models[job.size_class],
        model_reason=job.model_reason,
        tokens_in=request.tokens_in,
        tokens_out=request.tokens_out,
        credits=credits_for(job.size_class, request.tokens_in, request.tokens_out),  # metered, also at home
        energy_kwh=job.run_s / 3600 * SITES[node_id].kwh_per_gpu_hour,
    )


def refused(request: Request, reason: str, rules: Rules, ts: datetime) -> LogRecord:
    """The log line of a refused request: nothing ran."""
    return LogRecord(
        request_id=request.id,
        ts=ts.isoformat(),
        requesting_org=request.requesting_org,
        participant=participant_of(request.requesting_org, rules),
        data_class=request.data_class,
        urgency=request.urgency,
        task_type=request.task_type,
        decision="refused",
        routing_reason=reason,
    )


def write_log(records: list[LogRecord], path: Path, rules: Rules) -> None:
    allowed = set(rules.params["log"]["fields"])
    lines = []
    for record in records:
        line = dataclasses.asdict(record)
        extra = set(line) - allowed
        if extra:
            raise ValueError(f"log record {record.request_id} has fields outside log.fields: {sorted(extra)}")
        lines.append(json.dumps(line, ensure_ascii=False))
    path.write_text("".join(line + "\n" for line in lines), encoding="utf-8")


def read_log(path: Path) -> list[LogRecord]:
    """Read a log back. An unknown field fails, so nothing extra slips in (fail closed)."""
    records = []
    for line in path.read_text(encoding="utf-8").splitlines():
        record = LogRecord(**json.loads(line))
        record.rejected_nodes = [tuple(pair) for pair in record.rejected_nodes]
        records.append(record)
    return records
