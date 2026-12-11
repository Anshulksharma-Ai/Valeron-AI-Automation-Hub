# Pinned upstream sources

- n8n-templates: https://github.com/Anshulksharma-Ai/Valeron-n8n-templates.git — `827110332c21cbe000ab13f6d292d5adb1f1f8db` (checkout: `integrations/n8n-templates`)
- trends-mcp: https://github.com/rugvedp/Trends-MCP.git — `65c2e63412858744a7e7645d7b12cd054c000571` (checkout: `integrations/trends-mcp`)
- postiz: https://github.com/gitroomhq/postiz-app.git — `9e77f126677cbd5cb103d6a006382fcc11a373f2` (checkout: `integrations/postiz`)

These links preserve the full source at the pinned revisions. No upstream source is claimed as Valeron-authored. The Trends-MCP link is for inspection until permission is established. n8n runtime is a separate service; the n8n submodule is the template library. Postiz and Trends-MCP are not deployed by this commit. See THIRD_PARTY.md for licensing.

- Instagram agent skill: https://github.com/Jakeschincariol/instagram-agent-skill — `d03c56bb598be770c60b201f94237e5d1a4268a6` (MIT; original author Jake Schincariol). Full source pinned as fourth submodule. No account permissions or posting code granted by this addition.

- OpenWhispr: https://github.com/OpenWhispr/openwhispr — `b881e309aa0727fabb75f7761fbca50b4ed88e89` (MIT, OpenWhispr Team). Pinned fifth integration; local speech recognition reference, not a deployed desktop application or video renderer.

- VoiceStudio: https://github.com/debpalash/VoiceStudio at f4f2213d6759eb8656e23923286bed0ed65ab2f7, AGPL-3.0, separate model licenses. Local API adapter only; no running server verified.
- OpenFlow: https://github.com/ibuildstuffwithai/openflow at ae7b217ed93e60b5305c15d40da7c68397e7b406, AGPL-3.0; selected exact-name matching visual workflow builder provisionally; fal.ai generation is paid usage, disabled. Not a self-contained video model.

- OpenX Flow: https://github.com/OpenX-Inc/flow at 19a73be7a86bbdf7c1b0d2f271e8d14fcc608136, MIT. Correct Google Flow alternative per user clarification; scene chaining and postproduction reference, GPU runtime not deployed. Supersedes ibuildstuffwithai/openflow as preferred video generation source; retain old source only for provenance, inactive.
- givemotion: https://github.com/givemotion/givemotion at 0be281c8ddf0f9e3822f16cb6a9f6cae965369e4, MIT. CPU/browser motion graphics candidate, no paid inference API required by engine. Not yet executed.
