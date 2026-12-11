# Cloudflare Tunnel (free-plan path)

This is a private-access deployment option for the existing original n8n and Postiz Docker services. Cloudflare Tunnel is a reverse proxy, not a Docker host. Cloudflare Containers requires Workers Paid and is deliberately not enabled. No new billing, public DNS records, or Cloudflare resources are created by this repository.

## Prerequisites

- A dedicated persistent Linux Docker host, with sufficient RAM and storage.
- Authorized access to the Cloudflare zone for valerongroup.in and Zero Trust dashboard.
- Run the existing deploy/bootstrap.py and verify both services locally. Keep the Docker ports bound to 127.0.0.1. Create initial owner accounts privately; disable Postiz registration afterwards.
- Install cloudflared on that same host using the official instructions. Use a remotely managed named tunnel and install its connector using the dashboard's operating-system-specific service command. Never put the tunnel token in Git or chat.

## Proposed protected hostnames (not yet configured)

| Hostname | Origin service |
| --- | --- |
| n8n.valerongroup.in | http://127.0.0.1:5678 |
| postiz.valerongroup.in | http://127.0.0.1:4007 |

These are proposed names only. Check DNS conflicts before creating routes. Do not change the main site or images subdomain.

1. In Cloudflare Zero Trust, configure a self-hosted Access application for each proposed hostname with a default-deny policy and explicit authorized owner identities. Do this BEFORE publishing DNS routes; do not use bypass rules for admin UI. Require MFA where available.
2. In the Tunnel dashboard add each published application route to the local origin above. Run the connector on the host itself so loopback resolves to the intended Docker ports. Keep firewall inbound ports closed.
3. Use the upstream official reverse-proxy configuration: for n8n set N8N_HOST, N8N_PROTOCOL=https, WEBHOOK_URL, N8N_EDITOR_BASE_URL, N8N_PROXY_HOPS=1 (adjust if another proxy is actually present); for Postiz set MAIN_URL, FRONTEND_URL and NEXT_PUBLIC_BACKEND_URL to the verified HTTPS domain with /api for the last variable. The supplied overlay files are opt-in examples; they are not applied by the bootstrap automatically. Review the current compose environment before applying them. Ensure cookie/security settings match TLS.
4. Verify an anonymous browser receives an Access login/denial; confirm the authorized owner can log in. Verify persistent data after a controlled restart. Do not expose PostgreSQL, Redis or Temporal. Do not set up anonymous webhook or OAuth callback bypasses until exact endpoints, signature validation and account authorization have been reviewed.

## Apply optional hostname overlays

After creating the private Access policy and owner accounts, use the following on the dedicated host, from the repository root. Do not run down -v on persistent services.

```sh
docker compose -p valeron-n8n --env-file deploy/.runtime/n8n.env -f deploy/compose.n8n.yaml -f deploy/cloudflare/n8n-https.yaml config --quiet
docker compose -p valeron-n8n --env-file deploy/.runtime/n8n.env -f deploy/compose.n8n.yaml -f deploy/cloudflare/n8n-https.yaml up -d

docker compose -p valeron-postiz -f integrations/postiz/docker-compose.yaml -f deploy/.runtime/postiz.yaml -f deploy/cloudflare/postiz-https.yaml config --quiet
docker compose -p valeron-postiz -f integrations/postiz/docker-compose.yaml -f deploy/.runtime/postiz.yaml -f deploy/cloudflare/postiz-https.yaml up -d postiz temporal
```

These overlays assume the proposed domains have been approved and configured. Subsequent operations must use the same compose file order; rerunning the base bootstrap alone can remove the HTTPS overrides. Keep the local secrets/volumes backed up securely.

Trends-MCP is not deployed here: its upstream license permission and authenticated MCP configuration are separate prerequisites. Do not publish any account content or expose an unauthenticated MCP endpoint.

## References

- https://developers.cloudflare.com/tunnel/get-started/
- https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/
- https://docs.n8n.io/hosting/configuration/configuration-examples/webhook-url/
- https://docs.postiz.com/quickstart
- https://developers.cloudflare.com/containers/platform/pricing/

Status: configuration prepared; no Cloudflare access, tunnel, DNS record or persistent host provisioned. These overlays have not been tested on a live origin.
