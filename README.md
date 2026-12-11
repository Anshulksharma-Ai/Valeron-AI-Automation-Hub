# Valeron AI Automation Hub

**Research → workflows → branded media → approved publishing**

An original Valeron Group orchestration starter for Valeron Group, GenZKart and founder content. The project provides working local image/video watermarking, a safe read-only n8n template inventory, trend scoring and publish-ready draft packaging. It references existing external services without claiming authorship of their code. It does not generate videos from text or automatically post to social platforms yet.

## Quick start

Python 3.10+, Pillow, FFmpeg with libx264 and FFprobe, and DejaVu Sans fonts (or set VALERON_FONT / VALERON_FONT_BOLD to installed font paths).

```sh
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
python -m valeron.hub status
python -m valeron.hub watermark input.mp4 output/branded.mp4
python -m valeron.hub watermark input.jpg output/branded.png
python -m valeron.hub draft input.mp4 output/draft-001 --channel instagram --caption 'Your reviewed caption'
python -m unittest discover -s tests -v
```

## Complete upstream source dependencies

All three projects are pinned as Git submodules rather than rewritten or flattened into Valeron source. A GitHub ZIP of the parent repository does not include submodule files. To fetch the complete n8n library and Postiz source:

```sh
git clone https://github.com/Anshulksharma-Ai/Valeron-AI-Automation-Hub.git
cd Valeron-AI-Automation-Hub
git submodule update --init integrations/n8n-templates integrations/postiz
python -m valeron.hub inventory integrations/n8n-templates output/inventory.json
```

Trends-MCP is linked at the original upstream revision for source inspection; no redistribution license was identified. Obtain applicable permission before copying, modifying or deploying its code. Do not blindly run upstream workflows. Submodule checkout is not server installation, authenticated integration, or activation. Review the pinned versions, notices and service prerequisites before runtime use.

## Trend intake and scoring

Use a JSON list of observations with `title`, `source_url`, `observed_at` (ISO 8601 with timezone), `relevance` and `evidence` (0–5). Rank via `python -m valeron.hub rank-trends examples/trends.json output/trends.json`. Input scores are supplied estimates, not verified social metrics. Example is empty so it cannot be mistaken for real trends.

## Brand watermark

A compact gold V and white Valeron Group / valerongroup.in wordmark on a translucent dark panel. Applied to the actual pixels, proportionally scaled; portrait media uses the upper-left safe area and landscape uses the lower-left. Original input is not overwritten. Export images/videos that you own or have permission to brand. Preview the placement for each destination before publishing; no watermark is guaranteed removal-proof.

## Runtime and publishing

Read [integration guide](docs/INTEGRATIONS.md) for n8n, Trends-MCP and Postiz. Live runtimes, scheduled jobs, authentication, AI media generation and publishing are not included in the local starter. The `draft` command creates a watermarked export and draft metadata; it does not publish. No subscriptions or tokens are required for local features. See [third-party notices](THIRD_PARTY.md).

## Persistent deployment

The private-by-default Docker host setup is documented in [deploy/README.md](deploy/README.md). Configuration is prepared; a dedicated persistent host and social account authorization are required. No production server has been provisioned.

## Cloud-only scheduled drafts

See [cloud-only setup](docs/CLOUD_ONLY.md) and [daily media runs](https://github.com/Anshulksharma-Ai/Valeron-AI-Automation-Hub/actions/workflows/daily-media.yml). Daily research and watermarked video drafts use a reviewed original n8n template subset. No social publishing, paid APIs or private data. The static dashboard is in `dashboard/`.
