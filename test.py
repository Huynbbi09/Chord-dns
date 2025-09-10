import random
import statistics
import math
from chord import ChordRing

def test_basic(N=8, K=50, replication=1, seed=1):
    random.seed(seed)
    ring = ChordRing(m=6)
    for _ in range(N):
        ring.add_node()
    nodes = ring.nodes
    keys = [f"host{i}.lab" for i in range(K)]
    put_hops, get_hops, ok = [], [], 0
    for h in keys:
        starter = random.choice(nodes)
        hops = starter.put(h, f"192.168.1.{random.randint(2,250)}", replication=replication)
        put_hops.append(hops)
    for h in keys:
        starter = random.choice(nodes)
        val, hops = starter.get(h, replication=replication)
        get_hops.append(hops)
        if val is not None:
            ok += 1
    return {
        'avg_put_hops': statistics.mean(put_hops),
        'avg_get_hops': statistics.mean(get_hops),
        'log2N': math.log2(len(nodes)),
        'ok': ok,
        'total': K
    }

def test_churn(N=8, K=50, replication=2, seed=1):
    random.seed(seed)
    ring = ChordRing(m=6)
    for _ in range(N):
        ring.add_node()
    nodes = ring.nodes
    keys = [f"churn{i}.lab" for i in range(K)]
    for h in keys:
        starter = random.choice(nodes)
        starter.put(h, f"10.0.0.{random.randint(2,250)}", replication=replication)

    # chọn một node rời mạng (graceful)
    leave_node = random.choice(nodes)
    ring.remove_node(leave_node, graceful=True, replication=replication)

    ok = 0
    for h in keys:
        starter = random.choice(ring.nodes)
        val, _ = starter.get(h, replication=replication)
        if val is not None:
            ok += 1
    return {
        'after_leave_ok': ok,
        'total': K,
        'node_left': leave_node.id
    }

def test_crash(N=8, K=50, replication=3, seed=1):
    random.seed(seed)
    ring = ChordRing(m=6)
    for _ in range(N):
        ring.add_node()
    nodes = ring.nodes
    keys = [f"crash{i}.lab" for i in range(K)]
    for h in keys:
        starter = random.choice(nodes)
        starter.put(h, f"172.16.0.{random.randint(2,250)}", replication=replication)

    # node crash đột ngột (không kịp chuyển dữ liệu)
    crash_node = random.choice(nodes)
    ring.remove_node(crash_node, graceful=False, replication=replication)

    ok = 0
    for h in keys:
        starter = random.choice(ring.nodes)
        val, _ = starter.get(h, replication=replication)
        if val is not None:
            ok += 1
    return {
        'after_crash_ok': ok,
        'total': K,
        'node_crashed': crash_node.id
    }

if __name__ == "__main__":
    print("--- BASIC test ---")
    print(test_basic())
    print("--- CHURN test ---")
    print(test_churn())
    print("--- CRASH test ---")
    print(test_crash())
