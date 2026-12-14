#!/usr/bin/env python3
"""Peer-slot policy simulator [modelled on pinned tuning parameters].

Source parameters: defaultMaxPeers=21, outPercent=15, minOutCount=10
(peerfinder Tuning.h); inPeers = maxPeers - outPeers
(PeerfinderConfig.cpp). Modelled: reserved slots for cluster/fixed
peers are protected from inbound flood; per-IP inbound limit.
"""
import hashlib
import json


def calc_out(max_peers):
    return max(10, (max_peers * 15 + 50) // 100)


def run(name, max_peers, inbound_requests, outbound, reserved,
        per_ip_limit=2, same_ip_requests=0):
    out_max = calc_out(max_peers)
    in_max = max_peers - out_max
    # Reserved slots come out of inbound capacity for non-reserved peers
    public_in_max = max(0, in_max - reserved)
    accepted_in = min(inbound_requests, public_in_max)
    if same_ip_requests:
        accepted_in = min(accepted_in, per_ip_limit +
                          max(0, inbound_requests - same_ip_requests))
    accepted_out = min(outbound, out_max)
    state = (f"in={accepted_in}/{in_max} out={accepted_out}/{out_max} "
             f"reserved_protected={reserved}")
    digest = hashlib.sha256(json.dumps(
        {"case": name, "state": state}, sort_keys=True).encode()).hexdigest()
    print(f"case={name} max_peers={max_peers} out_max={out_max} "
          f"in_max={in_max} inbound_requests={inbound_requests} "
          f"final_state={state} case_sha256={digest}")
    return state


if __name__ == "__main__":
    results = {
        "normal": run("normal", 21, 5, 10, 0),
        "inbound-flood": run("inbound-flood", 21, 200, 10, 0),
        "reserved-protection": run("reserved-protection", 21, 200, 10, 3),
        "cluster-peer": run("cluster-peer", 21, 5, 10, 3),
        "same-ip-flood": run("same-ip-flood", 21, 50, 10, 0,
                             same_ip_requests=50),
    }
    expected = {
        "normal": "in=5/11 out=10/10 reserved_protected=0",
        "inbound-flood": "in=11/11 out=10/10 reserved_protected=0",
        "reserved-protection": "in=8/11 out=10/10 reserved_protected=3",
        "cluster-peer": "in=5/11 out=10/10 reserved_protected=3",
        "same-ip-flood": "in=2/11 out=10/10 reserved_protected=0",
    }
    ok = results == expected
    for k in sorted(results):
        print(f"result case={k} final={results[k]} expected={expected[k]}")
    print(f"simulator={'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)
