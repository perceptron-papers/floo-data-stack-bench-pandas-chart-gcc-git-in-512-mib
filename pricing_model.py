"""Price one data-stack run from listed rates read Dec 18, 2026.
Floo exec median is measured (results.json). Competitor figures are
listed/documented, never measured."""
T = 2.397  # measured median exec wall, 8 fresh small sandboxes

# Floo small (1 vCPU, 512 MiB), listed $0.045/vCPU-hour + $0.015/GiB-hour.
floo = T * (0.045 + 0.5 * 0.015) / 3600
# Daytona small (1 vCPU, 1 GiB, the documented memory minimum), listed
# $0.0504/vCPU-hour + $0.0162/GiB-hour, billed per second.
daytona = T * (0.0504 + 0.0162) / 3600
# Cloudflare standard-2 (1 vCPU, 6 GiB, 12 GB disk), listed: active CPU
# $0.000020/vCPU-second, provisioned memory $0.0000025/GiB-second,
# provisioned disk $0.00000007/GB-second, on the $5/month Workers Paid plan.
cloudflare = T * (1 * 0.000020 + 6 * 0.0000025 + 12 * 0.00000007)

if __name__ == "__main__":
    for name, v in (("Floo", floo), ("Daytona", daytona), ("Cloudflare", cloudflare)):
        print(f"{name:11s} ${v:.6f} per run   ${v*1000:.4f} per 1,000 runs")
    print(f"Daytona/Floo {daytona/floo:.2f}x   Cloudflare/Floo {cloudflare/floo:.2f}x")
