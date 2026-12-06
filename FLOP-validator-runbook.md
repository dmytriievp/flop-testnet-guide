# FLOP Testnet: Validator Runbook

This runbook is for Claude Code or any coding agent with SSH access to your server.

**How to use:** give the agent shell access to a dedicated Linux amd64 host. Then say:
"Follow FLOP-validator-runbook.md. Keep keys on the host. Stop at every STOP."

> Written 23 Nov 2026 from the official docs (docs.flop.network/docs/run-validator, validator FAQ updated 18 Nov).
> Updated 25 Nov 2026 from the Testnet opening FAQ and the validator prep kit (docs.flop.network/testnet-validator-prep).
> **Testnet status (30 Nov 2026):** live since 24 Nov. **Vouchers went live on 30 Nov** (https://x.com/flop_labs/status/2127304220538003732) for miners and agents, from block 448,897. **Validators earn no vouchers**: their airdrop is a fixed grant per seat. FLOP counted 44 validators on 30 Nov and says a validator traffic fix, so more can join, is next (https://x.com/flop_labs/status/2127331139803381799).
> Updated 27 Nov 2026: the Testnet host check is open and the kit is in the FLOP Testnet v0.1.0-early.1 release (https://github.com/flop-labs/network/releases/tag/testnet/v0.1.0-early.1), with SHA-256 files but **no signatures yet** (https://x.com/flop_labs/status/2126216024689393846).
> Six founding validators completed the genesis ceremony; new validators join through the later admission process, one seat at a time. Don't generate session keys or sign anything until your seat is confirmed.

## What you need (provisional spec, no GPU)

- **Hardware** (prep kit sizing reference): 8 physical cores at 3.4 GHz or faster, 32 GB ECC RAM (64 GB recommended), 4 TB enterprise NVMe, 1 Gbps symmetric bandwidth. flop.finance/testnet lists 64 GB RAM, 4 TB NVMe (2 TB minimum) and 1 Gbps redundant; both can change. Record the capacity you actually have.
- **Software:** Linux amd64 with Node.js 24+, Docker Engine 28+, Docker Compose and `flock`, plus `curl`, `jq` and `pnpm` at the versions the package pins.
- **Ports:** public TCP 30333 (P2P) and filtered DA on 7001, unless the reviewed release says otherwise. Keep node RPC 9944, metrics 9615 and raw DA 7000 private.
- **Stake:** 1,200,000 FLOP floor, self-funded or sponsored after review. On 30 Nov the testnet faucet showed automatic validator sponsorship as full (46 sponsored). Check https://faucet.flop.network/limits.
- **Slot limit:** at most five validator slots per operating entity (self-declared, not enforced yet).

## Register for the first 50 testnet seats (do this now)

1. Open https://github.com/flop-labs/network/issues/new?template=operator-application.yml, choose **testnet** and **validator candidate**. One issue per team per network; update an existing testnet issue instead of opening a new one.
2. Give a public team name, planned host count, provider and region, preparation stage and blockers. No payment or signature is due. Ask for a private coordination channel in the issue for contacts and evidence.
3. Fill the per-host worksheet (https://docs.flop.network/testnet-validator-prep/host-worksheet.csv), one row per node. Keep the completed copy private.

Validator registration is open for the first 50 seats. Target after that: 25% daily growth (https://x.com/flop_labs/status/2125431785266073740). Six founding validators were active on 25 Nov. Registration, funding, a queue entry and activation are separate milestones. **STOP** after drafting the registration and show it to me before anything is submitted.

## How validators win a seat

- The score covers uptime, block production, accuracy, latency and **geographic spread**. Distinct hosting providers and regions count, so pick a region and provider unlike everyone else's.
- The weights are not yet published.
- The top 1,000 each get a fixed 1,200,000 $FLOP seat at genesis (provisional).
- **Grace period:** per the 23 Nov announcement, there's a 14-day grace period, the mainnet ranking only starts counting after it, and seats open in daily batches. @flop_labs repeated the two-week grace period on 25 Nov (https://x.com/flop_labs/status/2125431785266073740): miner and agent vouchers count from block 448,897 (30 Nov). Validators earn no vouchers; their airdrop is the fixed grant per seat.

## Rules for the agent

- **Keys stay on the host.** Never send keys, seeds or passwords.
- **Verify every archive checksum and the genesis hash** before any signed action.
- **Don't blindly rerun a failed or partial signed submission.** STOP and report instead.
- **Never expose unsafe RPC, metrics or internal services** to the internet.

## Phase 1: Rehearse on devnet and run a read-only preflight

> **Recommended rehearsal:** the prep kit (https://docs.flop.network/testnet-validator-prep/, section 2) uses a keyless devnet RPC replica in observer mode. Follow the guide linked there. The preflight below is an optional extra check with the devnet package. Both use devnet material and earn nothing.

1. **Download and verify** the current package, 0.4.1-devnet.1:
   - Package: https://explorer.devnet.flop.network/validator-downloads/validator-cs-be91fe83-0.4.1-devnet.1.tar.gz
   - Expected SHA-256: `715abad72f3a8c658de5f929c6fe01b03d4204b5954925331766053610f3c967`
2. **Install dependencies:** `pnpm install --frozen-lockfile --ignore-scripts`
3. **Run the testnet preflight:** `pnpm onboard preflight --profile public-testnet`
   - This is read-only: it starts no service, generates no key and submits nothing.
   - It **fails closed** until the signed testnet release (image digests and peers) is published. That's expected right now.
4. **Read `PUBLIC-TESTNET.md`** in the package. Summarise the remaining handoff steps for me. **STOP.**

> **Devnet note:** devnet validators are currently admitted with administrator help (`pnpm onboard prepare` → `join` → `verify`, via an operations contact or public issue #10). That route is optional, earns nothing and doesn't carry over.

## Phase 2: Testnet (live since 24 Nov 2026, vouchers since 30 Nov)

1. **Published testnet values:**

   | Value | Published testnet value |
   |---|---|
   | Chain ID | `flop_testnet` |
   | WebSocket RPC | `wss://testnet.flop.network/` |
   | HTTP RPC | `https://testnet.flop.network/` |
   | Genesis hash | `0x918abd58fb16306b30ef3886514cfaebffecb4de43e82b6f8ec4795c43cfd800` |

   Source: https://docs.flop.network/networks/testnet (testnet overview, read 25 Nov 2026). Re-read that page first: if any value there differs from this table, use the page and tell me.

   Public P2P bootnodes:
   ```
   /dns4/boot-eu-1.testnet.flop.network/tcp/30333/p2p/12D3KooWDAiKaoMzEWHJBaRuGcgfdZCv4YH8MeH893p5rvXbPCmy
   /dns4/boot-sg-1.testnet.flop.network/tcp/30333/p2p/12D3KooWDjyav9hUeEmcYwr1XZ3AG8XtohQQDegW2cBYWsz6HSSR
   ```
   Approved raw spec: `flop_testnet-918abd58fb16306b.raw.json`, SHA-256 `485ecb44635609ab261ea3002c3c9fdc7a5dab38caf28a86f654cadf443893be`. Native FLOP, 18 decimals, SS58 format 42.

   Check you're on testnet (read-only):
   ```bash
   curl -fsS https://testnet.flop.network/ -H 'Content-Type: application/json' \
     -d '{"jsonrpc":"2.0","id":1,"method":"chain_getBlockHash","params":[0]}'
   ```
   The result must equal the genesis hash above. If not, **STOP**.

2. **Run the Testnet host check (no keys, wallet, stake or signing).** Re-read section 3 of https://docs.flop.network/testnet-validator-prep/ first: if anything there differs from this, use the page and tell me. Needs Linux amd64, Docker Engine 28+, inbound TCP 30333 open, node RPC on loopback only.
   ```bash
   R=https://github.com/flop-labs/network/releases/download/testnet/v0.1.0-early.1
   curl -fL -o chain.raw.json "$R/flop_testnet-918abd58fb16306b.raw.json"
   curl -fLO "$R/flop_testnet-918abd58fb16306b.raw.json.sha256"   # compare with the line below too
   echo "485ecb44635609ab261ea3002c3c9fdc7a5dab38caf28a86f654cadf443893be  chain.raw.json" | sha256sum -c -
   IMAGE=ghcr.io/flop-labs/flop-core/node-testnet:v0.1.486@sha256:811c84ccc5c49a5608da8d5aaef16f6b076b70b9b7bc26f7a292445c391711ea
   docker pull "$IMAGE"
   docker run -d --name flop-testnet-observer --restart unless-stopped --entrypoint zkv-relay \
     -v flop-testnet-data:/data -v "$PWD/chain.raw.json:/spec/chain.raw.json:ro" \
     -p 127.0.0.1:9944:9944 -p 0.0.0.0:30333:30333 "$IMAGE" \
     --chain /spec/chain.raw.json --base-path /data --listen-addr /ip4/0.0.0.0/tcp/30333 \
     --public-addr /ip4/<YOUR_PUBLIC_IPV4>/tcp/30333 \
     --rpc-port 9944 --rpc-external --rpc-methods safe \
     --no-prometheus --no-telemetry --no-mdns --state-pruning archive --blocks-pruning archive
   ```
   If the checksum fails, **STOP**. After the sync (a few minutes), check with the prep kit's `rpc` helper: block 0 equals the genesis hash above; `system_health` shows peers and `isSyncing: false`; a hash a few blocks below your finalized head matches the same call against https://testnet.flop.network/; record `system_localPeerId`, run `docker restart flop-testnet-observer`, confirm the same peer ID and repeat at a higher height; `nc -vz <YOUR_PUBLIC_IPV4> 30333` connects from another network.
   Draft the post for the registration issue: image digest, genesis, both height and hash pairs with UTC times, peer ID before and after the restart, the reachability result, provider and region. Never include seeds, keystores or node-key files. **STOP** and show me the draft before anything is posted.
3. **Join after your seat is confirmed** (not before). Use FLOP CLI 0.11.0 or later: the network upgraded on 4 Dec and 0.10.x can no longer read the chain (FLOP says to update now, as faster onboarding follows an upgrade). Download `validator-public-testnet-0.5.0-testnet.2.tar.gz` and its `.sha256` from the same release and verify it. Stop the observer first (`docker rm -f flop-testnet-observer`). Follow the bundle's `JOIN.md`: `flop validator join --network testnet --bundle <extracted-bundle-dir> --public-ip <IPv4> --application flop-labs/network#<issue-number> --background`. Choose self-funding or reviewed sponsorship before signing. **Never run a self-funded `validators.register` before sponsorship**: it locks the account out of the sponsored path. Dry-run `sponsor-request.mjs` first, as `JOIN.md` shows. **STOP** before every signed step. Once the join has synced, `docker volume rm flop-testnet-data` removes the old observer data.
   - Syncing from genesis can take hours. Use an official snapshot if the testnet release provides one.
4. **Verify** with `pnpm onboard verify`:
   - active session, BABE and Aleph keys
   - advancing finality

   "Ready" does not mean "active".
5. **Keep it running** for the whole season, up to about 90 days, with monitoring and alerts. Uptime, block production and latency are scored throughout.

## Agent skill

The official skill is `setup-validator`. Install it from https://ask.flop.finance/reference and check the SHA-256 listed there.
