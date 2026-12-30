# Client-centric session proxy

The proxy tracks per-client `V_read` and `V_write` vectors across three replicas. A read from a replica behind `V_read` is stalled to preserve monotonic reads. If a replica does not include `V_write`, the proxy fetches the missing write set from a replica that dominates the session write vector before returning the value.

Run `python session_proxy.py`. Install pytest using `python -m pip install -r requirements.txt` and run `python -m pytest -q`.
