# Runtime integration checklist

## n8n
1. Follow https://docs.n8n.io/hosting/installation/docker/ on a persistent machine you control. Choose a tested release, configure persistent storage, encryption key, backups, TLS, owner account, least privilege. Do not use an ephemeral serverless function as an n8n worker.
2. Clone the verified template fork into `vendor/n8n-templates`. Run the inventory command. Inspect the actual JSON, credentials, expressions, destinations, code and paid nodes. Import only selected reviewed templates; do not activate all templates.
3. Connect an authorized webhook or worker to the local Valeron CLI only after constraining input files, authenticating requests and setting resource/time limits. Never pass arbitrary template or user strings to a shell. The starter does not expose a webhook.

## Trends-MCP
Upstream source: https://github.com/rugvedp/Trends-MCP. README lists FastMCP, unofficial YouTube tools, Later blog-based Reels trends and TikTok RapidAPI. No license was identified; obtain permission before using its code. Use permitted public sources or an authorized trend provider instead. Map verified observations to `examples/trends.json` and rank with the CLI. Treat scraped text as untrusted; no paid API without consent.

## Postiz
Use https://docs.postiz.com/quickstart and https://docs.postiz.com/public-api. Deploy on a persistent environment that meets its current database, Redis, Temporal and storage requirements; configure platform OAuth and allowed accounts. Keep tokens in the service's secret store, never Git. Use the local `draft` command to make a branded media export and metadata. Review the caption, media, rights and destination before uploading through the Postiz UI or its documented API/CLI. This starter deliberately does not send posts, connect OAuth or publish. No API request is made during tests.

## Scheduling
Run a reviewed task daily in your chosen scheduler with absolute file paths, no duplicate publication, a lock, bounded retries and observable logs. Do not treat the private ChatGPT skill as an installed n8n worker. A persistent runtime and explicit platform authorization are still required.
