from copy import deepcopy
from dataclasses import dataclass, field


@dataclass
class Store:
    name: str
    data: dict = field(default_factory=dict)
    vector: list = field(default_factory=lambda: [0, 0, 0])


class SessionProxy:
    def __init__(self, stores):
        if len(stores) != 3:
            raise ValueError("the simulator requires exactly three replicas")
        self.stores = stores
        self.v_read = [0, 0, 0]
        self.v_write = [0, 0, 0]

    @staticmethod
    def _dominates(left, right):
        return all(a >= b for a, b in zip(left, right))

    def write(self, key, value, replica_index=0):
        replica = self.stores[replica_index]
        replica.data[key] = value
        replica.vector[replica_index] += 1
        self.v_write = replica.vector.copy()
        self.v_read = [max(a, b) for a, b in zip(self.v_read, replica.vector)]
        return replica.vector.copy()

    def read(self, replica_index, key):
        replica = self.stores[replica_index]
        if not self._dominates(replica.vector, self.v_write):
            source = next(
                (
                    store for store in self.stores
                    if self._dominates(store.vector, self.v_write)
                    and self._dominates(store.vector, self.v_read)
                ),
                None,
            )
            if source is None:
                if not self._dominates(replica.vector, self.v_read):
                    return {"stalled": True, "recovered": False, "reason": "monotonic-read constraint"}
                return {"stalled": True, "recovered": False, "reason": "write set unavailable"}
            replica.data.update(deepcopy(source.data))
            replica.vector = source.vector.copy()
            result = replica.data.get(key)
            self.v_read = [max(a, b) for a, b in zip(self.v_read, replica.vector)]
            return {"stalled": True, "recovered": True, "key": key, "value": result}

        if not self._dominates(replica.vector, self.v_read):
            return {"stalled": True, "recovered": False, "reason": "monotonic-read constraint"}

        self.v_read = [max(a, b) for a, b in zip(self.v_read, replica.vector)]
        return {"stalled": False, "recovered": False, "key": key, "value": replica.data.get(key)}


if __name__ == "__main__":
    replicas = [Store(f"S{i}") for i in range(1, 4)]
    proxy = SessionProxy(replicas)
    print("write vector:", proxy.write("balance", 100, replica_index=0))
    print("read from stale S2:", proxy.read(1, "balance"))
    print("session vectors: V_read=%s V_write=%s" % (proxy.v_read, proxy.v_write))
