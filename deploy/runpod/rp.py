"""Small RunPod + R2 client for testing the GPU endpoint by hand (the VPS orchestrator does this in production).

    python3 deploy/runpod/rp.py bench <source.mp4> [--seconds 60]   upload a real source, run bench.sh on a 5090, print the table
    python3 deploy/runpod/rp.py sample                               the 10 s caption sample (deploy/runpod/sample) on the endpoint
    python3 deploy/runpod/rp.py push <bundle_dir> <job.json>         tar the bundle -> R2 bundles/<job_id>.tar.gz
    python3 deploy/runpod/rp.py submit <job.json> [--wait]           POST /run, print the RunPod id (and the result with --wait)
    python3 deploy/runpod/rp.py status <runpod_id>                   GET /status
    python3 deploy/runpod/rp.py health                               workers idle/running, jobs in queue

Cost controls (RunPod REST v2, docs checked 2026-11-20; v1 rest.runpod.io was retired 2026-11-15):
    python3 deploy/runpod/rp.py configure [--max 10]   the zero-idle settings: workers min 0 / max 10, idle timeout 5 s,
                                                       FlashBoot, 3900 s backstop timeout (PATCH /v2/serverless/{id})
    python3 deploy/runpod/rp.py settings               what the endpoint is set to now (GET /v2/serverless/{id})
    python3 deploy/runpod/rp.py stop                   KILL SWITCH: max workers 0 (running workers are stopped) + purge the queue
    python3 deploy/runpod/rp.py start                  restore max workers (the value saved by stop, else RUNPOD_MAX_WORKERS or 10)
    python3 deploy/runpod/rp.py cost --day [--date YYYY-MM-DD]
        estimate = (executionTime + delayTime) x GPU_PRICE_PER_S from the endpoint's request metrics
        (GET /v2/serverless/{id}/metrics/requests, ms), plus what RunPod actually billed that day
        (GET /v2/billing/serverless?serverlessId=..&bucketSize=day). RunPod has no API that lists past jobs.

Keys come from deploy/.env only (RUNPOD_API_KEY, RUNPOD_ENDPOINT_ID; R2_ACCOUNT_ID, R2_ACCESS_KEY_ID,
R2_SECRET_ACCESS_KEY, R2_BUCKET for push/sample/bench), typed there by the user. Nothing here prints a key.
GPU_PRICE_PER_S (optional in deploy/.env) defaults to 0.000525 = the $1.89/h serverless 5090 list price (Nov 2026).
Needs boto3 only for push/sample/bench.
"""
import io
import json
import os
import sys
import tarfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
CTRL = os.environ.get("RUNPOD_CTRL_URL", "https://api.runpod.io/v2")    # control plane: settings, metrics, billing
DATA = os.environ.get("RUNPOD_DATA_URL", "https://api.runpod.ai/v2")     # queue: run, status, health, purge (tests point both at a mock)
STATE = HERE / ".rp_state.json"            # max workers saved by `stop`, restored by `start` (no secrets)
RUNPOD_KEYS = ("RUNPOD_API_KEY", "RUNPOD_ENDPOINT_ID")
R2_KEYS = ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET")


def load_env(need=RUNPOD_KEYS + R2_KEYS):
    """deploy/.env is the only source of keys (it overrides anything in the shell environment)"""
    f = Path(os.environ.get("RP_ENV_FILE", HERE.parent / ".env"))
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ[k.strip().removeprefix("export ").strip()] = v.strip().strip('"').strip("'")
    missing = [k for k in need if not os.environ.get(k)]
    if missing:
        sys.exit(f"missing in deploy/.env: {', '.join(missing)} (type them in your own terminal, never in a chat)")


def ctrl(method, path, body=None, query=None):
    """RunPod REST v2 control plane (Bearer auth). Errors show the status and RunPod's message, never the key."""
    from urllib.parse import urlencode
    url = f"{CTRL}{path}" + (f"?{urlencode(query)}" if query else "")
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"Authorization": f"Bearer {os.environ['RUNPOD_API_KEY']}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"RunPod {method} {path}: HTTP {e.code} {e.read()[:300].decode(errors='replace')}")


def api(path, body=None):
    url = f"{DATA}/{os.environ['RUNPOD_ENDPOINT_ID']}/{path}"
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {os.environ['RUNPOD_API_KEY']}",
                                          "Content-Type": "application/json"}, method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def s3():
    import boto3
    return boto3.client("s3", endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
                        region_name="auto", aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
                        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"])


def push(bundle_dir, job, extra=None):
    """bundle_dir files (+ extra {arcname: path}) + job.json -> bundles/<job_id>.tar.gz"""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for p in sorted(Path(bundle_dir).rglob("*")):
            if p.is_file() and p.name != "job.json":
                t.add(p, arcname=str(p.relative_to(bundle_dir)))
        for arc, p in (extra or {}).items():
            t.add(p, arcname=arc)
        data = json.dumps(job, indent=1).encode()
        ti = tarfile.TarInfo("job.json"); ti.size = len(data); ti.mtime = int(time.time())
        t.addfile(ti, io.BytesIO(data))
    key = f"bundles/{job['job_id']}.tar.gz"
    s3().put_object(Bucket=os.environ["R2_BUCKET"], Key=key, Body=buf.getvalue())
    print(f"pushed {key} ({len(buf.getvalue()) / 1e3:.0f} kB)")


def submit(job, wait=False):
    rid = api("run", {"input": job, "policy": {"executionTimeout": (int(job.get("timeout_s", 3600)) + 300) * 1000}})["id"]
    print("runpod id", rid)
    if not wait:
        return rid, None
    t0, last = time.time(), None
    while True:
        st = api(f"status/{rid}")
        if st["status"] != last:
            print(f"[{time.time() - t0:6.0f}s] {st['status']}", flush=True); last = st["status"]
        if st["status"] in ("COMPLETED", "FAILED", "CANCELLED", "TIMED_OUT"):
            return rid, st
        time.sleep(5)


def upload_source(path, key):
    s3().upload_file(str(path), os.environ["R2_BUCKET"], key)
    print(f"uploaded {path} -> {key}")


def run_bundle(bundle_dir, job, extra=None):
    push(bundle_dir, job, extra)
    _, st = submit(job, wait=True)
    out = st.get("output") or {}
    print(out.get("log_tail", "")[-3000:])
    print(json.dumps({k: out.get(k) for k in ("ok", "seconds", "timing", "stages", "error")}, indent=1))
    return out


def ep_path():
    return f"/serverless/{os.environ['RUNPOD_ENDPOINT_ID']}"


def show_settings(e):
    w = e.get("workers", {}); m = e.get("mounts") or {}
    print(f"endpoint {e.get('id')} {e.get('name', '')}: workers min {w.get('min')} max {w.get('max')} idleTimeout {w.get('idleTimeout')} s, "
          f"flashboot {e.get('flashboot')}, timeout {int(e.get('timeout') or 0) / 1000:.0f} s, scaling {e.get('scaling')}")
    if m.get("network") or e.get("networkVolumes"):
        print("WARNING: a network volume is attached. It bills every month even with 0 workers; detach it (assets are baked in the image).")
    if (w.get("min") or 0) > 0:
        print(f"WARNING: {w.get('min')} active worker(s) bill around the clock. Set min 0: rp.py configure")


def cmd_configure(argv):
    mx = int(argv[argv.index("--max") + 1]) if "--max" in argv else int(os.environ.get("RUNPOD_MAX_WORKERS", 10))
    body = {"workers": {"min": 0, "max": mx, "idleTimeout": 5}, "flashboot": "FLASHBOOT", "timeout": 3900 * 1000}
    show_settings(ctrl("PATCH", ep_path(), body))


def cmd_stop():
    e = ctrl("GET", ep_path()); mx = (e.get("workers") or {}).get("max") or 0
    if mx > 0:
        STATE.write_text(json.dumps({"max": mx, "stopped_at": time.time()}))
    ctrl("PATCH", ep_path(), {"workers": {"max": 0}})
    print(f"max workers {mx} -> 0: running workers are being stopped, nothing new starts")
    try:
        print("queue purged:", api("purge-queue", {}))         # removes queued jobs; in-progress ones end when RunPod stops their workers
    except urllib.error.HTTPError as e:
        print(f"purge-queue: HTTP {e.code} (RunPod allows 2 purges per 10 s)")
    print("health:", api("health"))


def cmd_start():
    mx = json.loads(STATE.read_text()).get("max") if STATE.exists() else None
    mx = mx or int(os.environ.get("RUNPOD_MAX_WORKERS", 10))
    show_settings(ctrl("PATCH", ep_path(), {"workers": {"max": mx}}))
    STATE.unlink(missing_ok=True)


def cmd_cost(argv):
    import datetime as dt
    day = dt.date.fromisoformat(argv[argv.index("--date") + 1]) if "--date" in argv else dt.datetime.now(dt.timezone.utc).date()
    t0 = dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc); t1 = t0 + dt.timedelta(days=1)
    iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
    price = float(os.environ.get("GPU_PRICE_PER_S", "0.000525"))
    ex = de = req = done = failed = 0; cursor = None
    while True:
        q = {"startTime": iso(t0), "endTime": iso(t1), "interval": "1h", "limit": 1000}
        if cursor: q["cursor"] = cursor
        r = ctrl("GET", f"{ep_path()}/metrics/requests", query=q)
        for rec in r.get("records", []):
            ex += (rec.get("executionTimeMs") or {}).get("total") or 0
            de += (rec.get("delayTimeMs") or {}).get("total") or 0
            req += rec.get("requests") or 0; done += rec.get("completed") or 0; failed += rec.get("failed") or 0
        pg = r.get("pagination") or {}
        if not pg.get("hasNextPage"): break
        cursor = pg.get("nextCursor")
    est = (ex + de) / 1000 * price
    print(f"{day} (UTC)  jobs {req} (completed {done}, failed {failed})")
    print(f"  execution {ex / 1000:,.0f} s + delay {de / 1000:,.0f} s at ${price}/s  ->  estimate ${est:,.2f}")
    print(f"  (delayTime includes queue wait while no worker was up, which is not billed: the estimate is an upper bound)")
    try:
        b = ctrl("GET", "/billing/serverless", query={"bucketSize": "day", "startTime": iso(t0), "endTime": iso(t1),
                                                      "serverlessId": os.environ["RUNPOD_ENDPOINT_ID"]})
        tot = (b.get("metadata") or {}).get("totals") or {}
        print(f"  RunPod billed: ${float(tot.get('totalAmount') or 0):,.2f} (gpu ${float(tot.get('gpuAmount') or 0):,.2f}, "
              f"disk ${float(tot.get('diskAmount') or 0):,.2f}); billing can lag by an hour or so")
    except SystemExit as e:
        print(f"  billed amount unavailable ({e}); the API key needs the billing:read scope")
    budget = os.environ.get("RUNPOD_DAILY_BUDGET_USD")
    if budget:
        print(f"  daily budget ${float(budget):.2f}: {'OVER' if est > float(budget) else 'ok'} by the estimate")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    cmd = argv[0]
    if cmd in ("configure", "settings", "stop", "start", "cost"):
        load_env(RUNPOD_KEYS)
        if cmd == "configure": cmd_configure(argv)
        elif cmd == "settings": show_settings(ctrl("GET", ep_path()))
        elif cmd == "stop": cmd_stop()
        elif cmd == "start": cmd_start()
        else: cmd_cost(argv)
        return 0
    load_env(RUNPOD_KEYS if cmd in ("health", "status", "submit") else RUNPOD_KEYS + R2_KEYS)
    if cmd == "health":
        print(json.dumps(api("health"), indent=1)); return 0
    if cmd == "status":
        print(json.dumps(api(f"status/{argv[1]}"), indent=1)); return 0
    if cmd == "push":
        push(argv[1], json.loads(Path(argv[2]).read_text())); return 0
    if cmd == "submit":
        _, st = submit(json.loads(Path(argv[1]).read_text()), wait="--wait" in argv)
        if st:
            print(json.dumps(st, indent=1))
        return 0
    if cmd == "sample":
        job = json.loads((HERE / "sample/job.json").read_text())
        job["job_id"] = str(uuid.uuid4())
        src = Path(os.environ.get("SAMPLE_SOURCE", ""))
        if not src.is_file():
            sys.exit("set SAMPLE_SOURCE=<a 10+ s 9:16 clip> (it is uploaded to the sample's source key)")
        upload_source(src, job["inputs"][0]["r2_key"])
        return 0 if run_bundle(HERE / "sample/bundle", job).get("ok") else 1
    if cmd == "bench":
        src = Path(argv[1]); sec = argv[argv.index("--seconds") + 1] if "--seconds" in argv else "60"
        jid = str(uuid.uuid4())
        key = f"bench/{jid}/source{src.suffix}"
        upload_source(src, key)
        job = {"job_id": jid, "kind": "render", "piece_id": None, "source_id": None,
               "inputs": [{"r2_key": key, "path": "in/original.mp4"}], "entry": "bench.sh",
               "outputs": [{"path": "out/bench.json", "r2_key": f"bench/{jid}/bench.json"},
                           {"path": "out/short.mp4", "r2_key": f"bench/{jid}/short.mp4"}],
               "env": {"DAN_VENC": "h264_nvenc", "BENCH_SECONDS": sec}, "timeout_s": 1800}
        out = run_bundle(HERE / "sample/bundle", job, extra={"bench.sh": HERE / "bench.sh"})
        if out.get("ok"):
            b = s3().get_object(Bucket=os.environ["R2_BUCKET"], Key=f"bench/{jid}/bench.json")["Body"].read()
            print(json.dumps(json.loads(b), indent=1))
        return 0 if out.get("ok") else 1
    print(f"unknown command {cmd}"); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
