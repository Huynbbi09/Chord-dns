import hashlib
import random
import statistics
import math


# -----------------------------
# Helpers
# -----------------------------


def sha1_hash(value: str, m: int) -> int:
    """Băm giá trị bằng SHA-1 rồi lấy mod 2^m"""
    return int(hashlib.sha1(value.encode()).hexdigest(), 16) % (2 ** m)


def in_interval(key: int, start: int, end: int, inclusive_end=False) -> bool:
    """Kiểm tra key có nằm trong khoảng (start, end) trên vòng hay không"""
    if start < end:
        return start < key <= end if inclusive_end else start < key < end
    else:
        if inclusive_end:
            return key > start or key <= end
        else:
            return key > start or key < end


# -----------------------------
# Node: represents one Chord node
# -----------------------------


class Node:
    def __init__(self, node_id: int, m: int, succ_list_len: int = 5):
        self.id = node_id
        self.m = m
        self.successor = self
        self.predecessor = None
        self.finger = [self] * m
        self.successor_list = [self] * succ_list_len
        self.dns_table = {}

    def __repr__(self):
        return f"Node({self.id})"

    def closest_preceding_finger(self, key: int):
        for i in reversed(range(self.m)):
            f = self.finger[i]
            if in_interval(f.id, self.id, key):
                return f
        return self

    def find_predecessor(self, key: int, hop_counter):
        node = self
        while not in_interval(key, node.id, node.successor.id, inclusive_end=True):
            prev = node
            node = node.closest_preceding_finger(key)
            if node is prev:
                break
            hop_counter[0] += 1
        return node

    def find_successor(self, key: int, hop_counter):
        pred = self.find_predecessor(key, hop_counter)
        if pred.successor is not pred:
            hop_counter[0] += 1
        return pred.successor

    def get_successor_list(self, n: int):
        """Trả về danh sách n kế nhiệm liên tiếp"""
        res = []
        cur = self.successor
        while len(res) < n and cur is not None:
            if cur in res:
                break
            res.append(cur)
            cur = cur.successor
        return res
