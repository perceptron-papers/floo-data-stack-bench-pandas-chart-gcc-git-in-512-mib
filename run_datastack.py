"""8 fresh small Floo sandboxes: default image data stack, no image build, no pip install.
Each run: numpy 200k rows, pandas groupby, matplotlib chart PNG, gcc compile, git commit.
Requires floo CLI, active org floo-org. Zero model calls."""
import json, os, statistics, subprocess, time
FLOO = os.path.expanduser("~/.local/bin/floo")
APP = "perceptron-comparisons-1218"
N = 8

def run(args, timeout=180):
    t0 = time.perf_counter()
    p = subprocess.run([FLOO, "--json"] + args, capture_output=True, text=True, timeout=timeout)
    return round(time.perf_counter() - t0, 3), p

CODE = r"""
import json, os, resource, subprocess, time
t0 = time.time()
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import_s = time.time() - t0
rng = np.random.default_rng(7)
df = pd.DataFrame({"city": rng.integers(0, 50, 200_000),
                   "sales": rng.normal(100, 25, 200_000)})
agg = df.groupby("city")["sales"].agg(["sum", "mean", "count"])
os.makedirs("/work", exist_ok=True)
agg.to_csv("/work/agg.csv")
plt.figure(figsize=(6, 3)); agg["sum"].plot(kind="bar"); plt.tight_layout()
plt.savefig("/work/chart.png")
analysis_s = time.time() - t0 - import_s
open("/work/hello.c", "w").write('#include <stdio.h>\nint main(){printf("hi\\n");return 0;}\n')
subprocess.run(["gcc", "-O2", "/work/hello.c", "-o", "/work/hello"], check=True)
hi = subprocess.run(["/work/hello"], capture_output=True, text=True).stdout.strip()
subprocess.run(["git", "init", "-q", "/work/repo"], check=True)
subprocess.run(["git", "-C", "/work/repo", "config", "user.email", "desk@example.com"], check=True)
subprocess.run(["git", "-C", "/work/repo", "config", "user.name", "Desk"], check=True)
open("/work/repo/agg.csv", "w").write(open("/work/agg.csv").read())
subprocess.run(["git", "-C", "/work/repo", "add", "."], check=True)
subprocess.run(["git", "-C", "/work/repo", "commit", "-qm", "agg"], check=True)
print(json.dumps({
  "import_s": round(import_s, 3), "analysis_s": round(analysis_s, 3),
  "rows": len(df), "groups": len(agg), "top_city_sum": round(float(agg["sum"].max()), 1),
  "chart_bytes": os.path.getsize("/work/chart.png"), "gcc_out": hi,
  "peak_rss_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
  "versions": {"numpy": np.__version__, "pandas": pd.__version__,
               "matplotlib": matplotlib.__version__}}))
"""

def main():
    _, p = run(["orgs", "list"])
    cur = [o for o in json.loads(p.stdout)["data"]["orgs"] if o["current"]][0]
    assert cur["slug"] == "floo-org", cur["slug"]
    rows = []
    for i in range(N):
        dt_c, p = run(["sandboxes", "create", "--app", APP, "--size", "small",
                       "--timeout", "600", "--keep-warm", "0", "--tag", "task=datastack-1218"])
        data = json.loads(p.stdout); assert data.get("success"), data
        sb = data["data"]["id"]
        dt_e, p = run(["sandboxes", "exec", sb, "--", "python3", "-c", CODE])
        out = json.loads(p.stdout)
        inner = json.loads(out["data"]["stdout"].strip().splitlines()[-1])
        dt_t, _ = run(["sandboxes", "terminate", "--yes-i-know-this-destroys-data", sb])
        row = {"i": i, "create_s": dt_c, "exec_wall_s": dt_e, "terminate_s": dt_t, **inner}
        rows.append(row); print(json.dumps(row), flush=True)
    walls = [r["exec_wall_s"] for r in rows]
    out = {"org": "floo-org", "app": APP, "size": "small (1 vCPU, 512 MiB)", "n": N,
           "exec_walls_s": walls, "exec_median_s": round(statistics.median(walls), 3),
           "exec_min_s": min(walls), "exec_max_s": max(walls),
           "create_median_s": round(statistics.median([r["create_s"] for r in rows]), 3),
           "peak_rss_mib_max": max(r["peak_rss_mib"] for r in rows), "rows": rows}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(out, open(os.path.join(here, "results.json"), "w"), indent=2)
    print(json.dumps({k: out[k] for k in ("exec_median_s","exec_min_s","exec_max_s","create_median_s","peak_rss_mib_max")}, indent=2))

if __name__ == "__main__":
    main()
