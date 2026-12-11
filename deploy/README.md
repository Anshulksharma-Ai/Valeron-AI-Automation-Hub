# Persistent deployment — dedicated Docker host

This deployment configuration is prepared, not deployed or validated on a persistent machine. GitHub smoke tests passed on an isolated x86-64 Ubuntu runner: n8n health, 361 recognized workflows, Postiz HTTP response, Trends-MCP discovery of six tools. No social accounts were linked.

## Host

Prefer a dedicated x86-64 Linux machine with Docker Engine and Compose >= 2.24.4, Git, Python 3, roughly 8–12 GB RAM and adequate SSD storage for the full stack and media (planning estimate, not a guarantee). ARM machines require verification of every upstream container image architecture before use. Use an existing host or a cost-approved cloud VM. Docker needs to start on host boot. Do not use an ephemeral CI runner or Vercel Functions.

## Private initial launch

Clone the Valeron repository on the machine; from the root run:

```sh
python3 deploy/bootstrap.py
curl -fsS http://127.0.0.1:5678/healthz
curl -fsSL http://127.0.0.1:4007/ -o /dev/null
```

The script initializes original n8n and Postiz submodules, generates random secrets locally (never print or commit them), validates Compose, creates named persistent volumes and starts n8n and Postiz. Postiz uses its original upstream Compose; the main image tag in that file is mutable. Review and pin a tested digest before production upgrades. Use a dedicated clean host: upstream Compose has fixed container/network names. Do not run on a machine with an existing Postiz stack without reviewing conflicts.

Both UI ports bind to loopback. From an authorized workstation use an SSH tunnel, for example `ssh -L 5678:127.0.0.1:5678 -L 4007:127.0.0.1:4007 user@your-host`. Create first owner accounts over the private connection; then change DISABLE_REGISTRATION to 'true' in deploy/.runtime/postiz.yaml and rerun bootstrap to apply. Never open public port access before authentication, TLS, reverse proxy, and firewall review.

For external OAuth callbacks/webhooks set verified public HTTPS URLs using official service docs, and authorize each social account. Do not publish until the destination, account and content have been reviewed. The watermark CLI can prepare media on the host after installing Python dependencies, FFmpeg and fonts; it is not yet connected to a live publishing workflow.

## Trends-MCP

The pinned original is discoverable through its six MCP tools in the isolated smoke test. No license was identified. Obtain appropriate permission before permanent deployment, and use the startup wrapper technique in .github/workflows/trends-smoke.yml with a compatible authorized MCP client. Do not expose an unauthenticated MCP endpoint or enter a paid TikTok key without approval. A tool discovery test does not prove the upstream trend feeds work.

## Operations

Keep deploy/.runtime/ and service data volumes backed up with access control; losing encryption keys can make credentials unreadable. Back up PostgreSQL and n8n data using consistent documented procedures. Never use compose down -v on production. Monitor disk usage, health, logs, and restore testing. No automated import, external publishing, or unreviewed upstream updates are enabled.

Official references: https://docs.n8n.io/hosting/installation/docker/ and https://docs.postiz.com/quickstart .

## Cloudflare private access

See [Cloudflare Tunnel setup](cloudflare/README.md) for optional protected hostnames and HTTPS overlays. A persistent Docker host is still required. No Cloudflare resources have been provisioned.
