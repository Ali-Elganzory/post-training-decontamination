"""Loopback-only vLLM client. Run after server readiness."""
import argparse
import asyncio
import json
import statistics
import subprocess
import time
from pathlib import Path

import aiohttp
from prometheus_client.parser import text_string_to_metric_families
from domains import RULES, blind, domain_request
from study import LABELS, SEEDS, evaluate, external, ratio, request, timing

COUNTERS = ("num_preemptions_total", "spec_decode_num_accepted_tokens_total",
            "spec_decode_num_draft_tokens_total")
GAUGES = ("num_requests_running", "num_requests_waiting", "kv_cache_usage_perc")


def metrics(raw):
    values = {}
    for family in text_string_to_metric_families(raw):
        for item in family.samples:
            key = item.name.removeprefix("vllm:")
            if key in COUNTERS + GAUGES:
                values[key] = values.get(key, 0) + item.value
    return values


def gpu():
    cmd = ["nvidia-smi", "--query-gpu=uuid,utilization.gpu,memory.used,power.draw",
           "--format=csv,noheader,nounits"]
    return subprocess.check_output(cmd, text=True, timeout=8).strip().splitlines()


def family_request(row, seed, family):
    body = domain_request(row, seed) if "domain" in row else request(row, seed)
    if family == "gemma":
        body.update(top_k=64, chat_template_kwargs={"enable_thinking": True})
    elif family == "gptoss":
        body.pop("chat_template_kwargs")
        body.update(reasoning_effort="low", top_k=-1, top_p=1.0)
    elif family != "qwen":
        raise ValueError(family)
    return body


async def run(args):
    suite = getattr(args, "suite", None)
    timing_only = args.reference is None and suite is None
    rows = blind(suite) if suite else (timing() if timing_only else external(args.reference))
    warm = rows[:32] if timing_only else timing()[:32]
    if timing_only:
        rows = rows[32:]
    seeds = (51,) if timing_only else SEEDS
    args.out.mkdir(exist_ok=False)
    base = f"http://127.0.0.1:{args.port}"
    limit = asyncio.Semaphore(args.concurrency)
    predictions, records, samples = {}, [], []

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=900)) as session:
        async def sample():
            async with session.get(base + "/metrics") as response:
                response.raise_for_status()
                return metrics(await response.text())

        async def observe():
            while True:
                obs = dict(time=time.time(), **await sample())
                try:
                    obs["gpu"] = await asyncio.to_thread(gpu)
                except (OSError, subprocess.SubprocessError) as err:
                    obs["gpu_error"] = str(err)
                telemetry.write(json.dumps(obs)+"\n")
                samples.append(obs)
                await asyncio.sleep(2)

        async def infer(row, seed):
            async with limit:
                start = time.monotonic()
                async with session.post(base+"/v1/chat/completions",
                                        json=family_request(row, seed, args.family)) as resp:
                    if resp.status != 200:
                        raise RuntimeError(f"HTTP {resp.status} for {row['pair_id']}: {(await resp.text())[:400]}")
                    obj = await resp.json()
                choice = obj["choices"][0]
                try:
                    value = json.loads(choice["message"]["content"])
                    if (choice["finish_reason"] != "stop" or value["label"] not in RULES.get(row.get("domain"), LABELS)
                            or not value["evidence"].strip()):
                        raise ValueError
                except (ValueError, KeyError, TypeError, AttributeError):
                    value = dict(label="invalid", evidence="")
                return dict(pair_id=row["pair_id"], seed=seed, **value,
                            finish=choice["finish_reason"], latency=time.monotonic()-start,
                            output=obj["usage"]["completion_tokens"],
                            prompt=obj["usage"]["prompt_tokens"])

        ready = await asyncio.gather(*(infer(r, 51) for r in warm))
        if not any(r["label"] in LABELS for r in ready):
            raise RuntimeError("no valid warmup responses")
        with (args.out/"reviews.jsonl").open("x", buffering=1) as out, \
             (args.out/"telemetry.jsonl").open("x", buffering=1) as telemetry:
            before = await sample()
            observer = asyncio.create_task(observe())
            start = time.monotonic()
            try:
                for seed in seeds:
                    jobs = [infer(r, seed) for r in rows]
                    for response in asyncio.as_completed(jobs):
                        r = await response
                        out.write(json.dumps(r)+"\n")
                        records.append(r)
                        predictions[r["pair_id"], seed] = r["label"]
                elapsed = time.monotonic()-start
            finally:
                observer.cancel()
                try:
                    await observer
                except asyncio.CancelledError:
                    pass
            after = await sample()
    delta = {k: after[k]-before[k] if k in before and k in after else None for k in COUNTERS}
    valid = sum(r["label"] != "invalid" for r in records)
    stats = dict(family=args.family, seconds=elapsed, requests=len(records), valid=valid, concurrency=args.concurrency,
                 requests_s=len(records)/elapsed, valid_s=valid/elapsed,
                 output_tokens_s=sum(r["output"] for r in records)/elapsed,
                 prompt_tokens_s=sum(r["prompt"] for r in records)/elapsed,
                 median_latency_s=statistics.median(r["latency"] for r in records),
                 samples=len(samples), **delta)
    if delta[COUNTERS[1]] is not None:
        stats["acceptance"] = ratio(delta[COUNTERS[1]], delta[COUNTERS[2]])
    for key in GAUGES:
        values = [s[key] for s in samples if key in s]
        if values:
            stats[key] = dict(mean=statistics.mean(values), peak=max(values))
    for i, key in [(1, "gpu_util_pct"), (2, "gpu_memory_MiB"), (3, "power_W")]:
        values = [float(line.split(",")[i]) for s in samples for line in s.get("gpu", [])
                  if line.split(",")[i].strip().replace(".", "", 1).isdigit()]
        if values:
            stats[key] = dict(mean=statistics.mean(values), peak=max(values))
    if args.reference:
        stats["external"] = {"all": evaluate(rows, predictions)}
        for split in sorted(set(r["split"] for r in rows)):
            stats["external"][split] = evaluate([r for r in rows if r["split"] == split], predictions)
    (args.out/"metrics.json").write_text(json.dumps(stats, indent=2)+"\n")
    print(json.dumps(stats))
    if not valid:
        raise RuntimeError("no valid annotations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--family", choices=["qwen", "gemma", "gptoss"], default="qwen")
    parser.add_argument("--port", type=int, required=True)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--reference", type=Path)
    inputs.add_argument("--suite", type=Path)
    parser.add_argument("--concurrency", type=int, default=32)
    asyncio.run(run(parser.parse_args()))
