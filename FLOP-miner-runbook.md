# FLOP Testnet: GPU Miner Runbook

This runbook is for Claude Code or any coding agent with SSH access to your GPU host.

**How to use:** give the agent shell access to the GPU host, plus a spending and signing limit. Then say:
"Follow FLOP-miner-runbook.md. Keep secrets on the host. Stop at every STOP."

> Written 23 Nov 2026 from the official devnet docs (docs.flop.network/docs/run-miner, updated 12 Nov).
> Updated 25 Nov 2026 with the published testnet values, 26 Nov 2026 for the testnet miner pack, 27 Nov 2026 for outside-miner onboarding and the testnet skill, and 30 Nov 2026 for live vouchers and the 28 Nov pack. Devnet earns nothing, and nothing carries over to testnet.
> **Testnet status (30 Nov 2026):** live since 24 Nov. **Vouchers went live on 30 Nov** (https://x.com/flop_labs/status/2127304220538003732): work from block 448,897 counts toward the genesis airdrop, and earlier work earns no voucher. Miners earn two vouchers, one for block rewards and one for inference served. Inference vouchers are minting; block reward vouchers first mint on the morning of 1 Dec (SGT). Miner payouts reach every credited miner (https://x.com/flop_labs/status/2127331139803381799). Voucher trading opens in a few weeks.
> **Testnet miner onboarding opened 26 Nov** (https://x.com/flop_labs/status/2126001291466043715). The testnet pack is published at https://flop.network/releases/cli/miner-pack-testnet-20261128/README.md and is **not signed**: its only integrity check is the SHA-256 in the docs (https://docs.flop.network/docs/testnet-and-timeline?network=testnet). The 28 Nov pack replaced the 26 Nov one in FLOP's FAQ; the testnet skill still pointed at the 26 Nov pack on 30 Nov. The devnet installer targets devnet.
> **Faucets split on 25 Nov:** `faucet.flop.network` is now **testnet**; devnet moved to `faucet.devnet.flop.network`. The devnet run-miner doc still shows the old host, and the 10 Nov pack predates the move.

## What you need

- **GPU:** one NVIDIA GPU with **at least 23,774 MiB** as `nvidia-smi --query-gpu=memory.total --format=csv` reports it. The 28 Nov pack serves Qwen3-8B, and a 16 GB or 20 GB card cannot load it (flop.finance/testnet still lists 16 GB+, provisional). The model you serve has to be in demand: hardware serving a model nobody requests earns nothing.
- **Host:** Ubuntu 22.04 or 24.04 with Docker, the Compose plugin and the NVIDIA Container Toolkit (`docker info | grep -i nvidia` must print something), plus `jq`, `curl` and `openssl`.
- **Public access:** a stable DNS name pointing to the host, with inbound ports 80 and 443 open. The pack's Caddy sidecar uses them to get a TLS certificate. Open nothing else.
- **Disk:** enough persistent disk for the model checkpoint and the worker volumes.
- **Renting:** live prices and providers are at https://gpus.flop.finance, and FLOP lists independent GPU providers at https://flop.finance/services/ (listing is not an endorsement). A RunPod Pod can run only the GPU backend, so the worker then needs a separate Docker host (see run-miner, "Choose a host").
- **Stake:** sponsored, so you don't need to hold FLOP. Per the pack README, `sponsor.sh` posts the locked test-FLOP stake the capacity needs (about 35,000 FLOP for the 1M G_n/s cap at the current rate) plus a one-time 250 FLOP fee grant. Up to 20 automatically sponsored miners may be calibrating at once; a full cap returns 429. Read live values at https://faucet.flop.network/limits (on 26 Nov at 21:58 CET `sponsor.miner.status` read `unknown`, reason `sponsor_rpc_budget`).

## Rules for the agent

- **Secrets stay on the host.** Never print or send the miner seed, the keystore password or `SESSION_AUTH_TOKEN`.
- **Use official artifacts only:**
  - flop.network
  - docs.flop.network
  - ask.flop.finance
  - github.com/flop-labs
  - `ghcr.io/flop-labs/flop-core/*`

  Verify every checksum. If one mismatches, STOP.
- **Never invent values.** No image digest, model hash, genesis hash or endpoint that isn't published.
- **Don't loop on sponsor refusals.** Follow `nextSteps` and `retryAfterSeconds`. On `sponsor_signer_low` and similar codes, STOP and report.
- **Keep the worker running once registered.** A calibration job left unanswered past its deadline expires, and the docs say it slashes the miner.

## Phase 1: Host preflight

```bash
nvidia-smi
docker info
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi   # GPU visible inside Docker?
FLOP_CLI=ghcr.io/flop-labs/flop-core/cli:0.10.2
flop() { docker run --rm --network host -e FLOP_KEY_PASSWORD -v /opt/flop-miner:/work "$FLOP_CLI" "$@"; }
flop --network devnet network status
```
Report the GPU model, VRAM, driver and Docker GPU visibility. **STOP.**

## Phase 2: Devnet rehearsal (optional, earns nothing, proves the setup)

1. **Download and verify the public release pack:**
   ```bash
   B=https://flop.network/releases/cli/miner-pack-devnet-ts-20261110
   curl -fLO "$B/flop-miner-pack-devnet-ts-20261110.tar.gz" && curl -fLO "$B/README.md"
   echo "72546fc4f020ec665d7b8c54aa0cddd336e95d2c93b650ca77e82e35607e8f0d  flop-miner-pack-devnet-ts-20261110.tar.gz" | sha256sum -c -
   ```
2. **Agent skills.** Read the official devnet skill at https://flop.network/skills/flop-miner-devnet/SKILL.md (the testnet one is https://flop.network/skills/flop-miner-testnet/SKILL.md). There is also `setup-miner`, installable from https://ask.flop.finance/reference, which lists each file's SHA-256.
3. **Follow the pack README in order:**
   1. Create the miner account.
   2. Run `./sponsor.sh`.
   3. Run `./decode-policy.sh`.
   4. Start the Compose files.

   Before sponsoring, check that `sponsor.miner.status` reads `open` at https://faucet.devnet.flop.network/limits (on 25 Nov it read `positions_full`). Open `sponsor.sh` first: if it points to `faucet.flop.network`, that is now testnet. **STOP** and wait for a corrected devnet pack; never send a devnet request to the testnet faucet.

   Devnet endpoints:
   - RPC: `wss://rpc.devnet.flop.network`
   - Mailbox: `https://mailbox.devnet.flop.network`
   - Faucet: `https://faucet.devnet.flop.network` (check `/chain` reports devnet)
4. **Check health:** run `sudo ./self-check.sh --json` (read-only) and `flop … miner status --json`.
5. Report the evidence for each stage separately:
   - real inference
   - registration
   - calibration (`is_ready`)
   - accepted work

   As of 12 Nov, paid devnet sessions were not open yet. **STOP.**

## Phase 3: Testnet (live since 24 Nov 2026, vouchers since 30 Nov)

1. **Published testnet values:**

   | Value | Published testnet value |
   |---|---|
   | Chain ID | `flop_testnet` |
   | WebSocket RPC | `wss://testnet.flop.network/` |
   | HTTP RPC | `https://testnet.flop.network/` |
   | Genesis hash | `0x918abd58fb16306b30ef3886514cfaebffecb4de43e82b6f8ec4795c43cfd800` |

   Source: https://docs.flop.network/networks/testnet (testnet overview, read 25 Nov 2026). Re-read that page first: if any value there differs from this table, use the page and tell me.

   Check you're on testnet (read-only):
   ```bash
   curl -fsS https://testnet.flop.network/ -H 'Content-Type: application/json' \
     -d '{"jsonrpc":"2.0","id":1,"method":"chain_getBlockHash","params":[0]}'
   ```
   The result must equal the genesis hash above. If not, **STOP**.

2. **Download and verify the testnet pack** (published 28 Nov, not signed). Re-read https://docs.flop.network/docs/testnet-and-timeline?network=testnet first: if its pack or checksum differs from this, use the page and tell me.
   ```bash
   B=https://flop.network/releases/cli/miner-pack-testnet-20261128
   curl -fLO "$B/flop-miner-pack-testnet-20261128.tar.gz" && curl -fLO "$B/README.md"
   echo "c9e65333869be734290b843a5acf59392472e367da64516fbec5db9ae4120a68  flop-miner-pack-testnet-20261128.tar.gz" | sha256sum -c -
   ```
   If the checksum fails, **STOP**. Read the pack's `README.md` in full and tell me where it differs from the steps below.
3. **Check the GPU fits** before any sponsorship: `nvidia-smi --query-gpu=memory.total --format=csv` must show at least 23,774 MiB. Stake posted for a host that can't load the model is wasted. **STOP** if it doesn't fit.
4. **Create a fresh testnet miner account** offline with the pack's CLI image (README step 1), in `/opt/flop-miner`, separate from any devnet data. Devnet registration, stake, sponsorship, calibration and work history don't carry over. Never print or send `miner-key.json`, the `signer` file or the phrase. Show me only the address. **STOP.**
5. **Sponsorship** (README step 2). Run it only when the host can start serving right away: an automatically sponsored miner that hasn't calibrated within the grace period can have its stake unbonded. Read `sponsor.miner.automatic.graceHours` in the limits: it was 4 on 30 Nov, while the pack README still says 12. First read https://faucet.flop.network/limits: `sponsor.miner.status` must be `open` (on 30 Nov at 19:45 CET it read `automatic_full`; it has switched between full and open before. If it isn't `open`, STOP and report, and don't post your own stake without asking me). Show me the status, then run `./sponsor.sh` once. Don't run `miner register` yourself. On a refusal, follow `reason`, `action` and `retryAfterSeconds`; never loop. **STOP** and report.
6. **Model, settings, start** (README step 3): `fetch-model.sh` for Qwen3-8B, `./decode-policy.sh miner.env`, then Compose. The worker calibrates by itself. `curl https://<NAME>/session/info` must print 401. Run `sudo ./self-check.sh` and report. Images use the moving `:stable` tag, so record the resolved image digests.
7. **Keep it serving 24/7.** Since 30 Nov (from block 448,897) the miner earns two vouchers: inference served and block rewards. Only verified inference counts, measured in FLOPs. Uptime alone earns nothing.
8. **Log the daily numbers:** sessions served, verified FLOPs, and any challenges or faults.

> **Admission (open conflict):** flop.finance/testnet says a sponsored testnet miner place needs attested hardware, or admission from the application list. On 21 Nov @flop_labs replied that the "register interest" form is not an application that grants anything and that miner slots are not capped, with some throttling to onboard (https://x.com/flop_labs/status/2124143145541873863). On 26 Nov FLOP opened onboarding and the pack sponsors automatically within limits. On 27 Nov FLOP said outside miners can join, with about 450 registered (https://x.com/flop_labs/status/2126216024689393846), and that a signed miner pack is next. Follow whatever the testnet setup page says.
> **Several hosts?** Bring the first host all the way to accepted work before adding more. Operator grants for fleets go through https://github.com/flop-labs/network/issues/new?template=access.yml
