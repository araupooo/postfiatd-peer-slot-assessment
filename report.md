# Postfiatd peer-slot and connection-limit assessment

Pinned upstream postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`. [source]/[modelled].

## Inventory [source]

| Element | Evidence |
|---|---|
| Tuning: outPercent=15, minOutCount=10, defaultMaxPeers=21 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/peerfinder/detail/Tuning.h#L52-L63 |
| Config defaults from tuning; inPeers starts 0 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/peerfinder/detail/PeerfinderConfig.cpp#L27-L29 |
| outPeers calculation | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/peerfinder/detail/PeerfinderConfig.cpp#L41 |
| Per-IP inbound limit clamped | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/peerfinder/detail/PeerfinderConfig.cpp#L55-L62 |
| PEERS_MAX config, floor at minOutCount | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/peerfinder/detail/PeerfinderConfig.cpp#L96-L100 |
| inPeers = maxPeers - outPeers | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/peerfinder/detail/PeerfinderConfig.cpp#L109-L112 |
| Cluster membership handling | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/overlay/Cluster.h#L71-L102 |
| Resource charging for RPC/peer load | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/rpc/detail/ServerHandler.cpp#L467-L519 |

Default arithmetic [source-derived]: maxPeers 21, outPeers
max(10, (21*15+50)//100=3) = 10, inPeers = 11.

## Simulator [modelled]

Cases in evidence/sim.log: normal (in 5/11), inbound-flood capped
11/11 with outbound unaffected 10/10, reserved-protection (3 slots
withheld from public inbound, cap 8/11), cluster-peer, same-IP flood
capped by per-IP limit 2/11.

## Findings

1. **MEDIUM** [source] Default maxPeers=21 is small; eclipse cost is
   bounded by inbound slot count (11) — raising PEERS_MAX and
   diversifying outbound peers matters for validators.
2. **MEDIUM** [modelled] Inbound flood cannot starve outbound slots
   in the model (separate in/out budgets) — good design, verify
   reserved/fixed peers get the same protection in deployment.
3. **MEDIUM** [source] Per-IP limit exists but is clamped relative
   to inPeers (PeerfinderConfig.cpp#L62); botnet-distributed floods
   still fill inbound slots.
4. **LOW** [source] Cluster peers share fate with slot policy;
   misconfigured cluster lists can crowd public slots.
5. **LOW** [modelled] Reserved-slot protection is modelled, not
   source-verified as a distinct reservation mechanism in the
   pinned tree — labelled limitation.

Remediation: monitor peer counts by direction, alert on inbound
saturation, keep fixed/cluster peers reserved, consider higher
PEERS_MAX for validators, per-IP + per-subnet limits.

Claim index: inventory→permalinks, cases→sim.log, digests→SHA256SUMS.
