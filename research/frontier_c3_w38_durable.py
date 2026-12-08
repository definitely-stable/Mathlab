"""W38-only durable, independently verified prefix checkpoints (POSIX, single writer)."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
from math import comb
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory

from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text
from frontier_c3_w38_progressive import frozen, extend, compile_native
from frontier_c3_w38_verifier import native as verify, compile_native as compile_verify

SCHEMA = "frontier-c3-w38-durable-v1"
MAX_BYTES = 65536
MAX_TARGET = 1024  # deliberately bounded first experiment; not full W38
ANCHOR = 768


def digest(s):
    return sha256(s.encode("ascii")).hexdigest()


def encode(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n").encode("ascii")


def record(model, anchor, indices):
    I = tuple(indices)
    if (len(anchor) != ANCHOR or not ANCHOR <= len(I) <= MAX_TARGET
            or I[:ANCHOR] != tuple(anchor)
            or any(type(i) is not int or not 0 <= i < 51 for i in I)):
        raise ValueError("invalid frozen W38 contiguous prefix")
    return dict(schema=SCHEMA, scope="FIRST_ORIGINAL_FLAGS_ONLY",
                full_source_sha256=digest(geometry_text(model)),
                source_sha256=digest(geometry_text(model, range(len(I)))),
                anchor_assignment_sha256=digest(assignment_text(anchor)),
                assignment_sha256=digest(assignment_text(I)),
                indices=list(I), prefix_length=len(I),
                sum_counts=[comb(len(I), k) for k in (1, 2, 3)])


def load(path, model, anchor):
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("checkpoint too large")
    obj = json.loads(raw)
    if not isinstance(obj, dict) or not isinstance(obj.get("indices"), list):
        raise ValueError("invalid checkpoint schema")
    expected = record(model, anchor, obj["indices"])
    if raw != encode(expected):
        raise ValueError("checkpoint identity, counts or canonical encoding mismatch")
    return tuple(expected["indices"])


@contextmanager
def writer_lock(path):
    # POSIX local filesystem contract: all writers must use this lock.
    # Never unlink the lock inode, even after a crash.
    import fcntl
    lock = Path(path).with_name(Path(path).name + ".lock")
    with lock.open("a+b") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def atomic_write(path, data):
    """Same-directory temp, file fsync, atomic replace, directory fsync."""
    path = Path(path)
    tmp = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix="." + path.name + ".",
                                delete=False) as f:
            tmp = Path(f.name)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def verify_prefix(program, model, indices, directory, timeout):
    n = len(indices)
    z = verify(program, geometry_text(model, range(n)), indices, directory,
               h=4, bucket_cap=500_000, sum_cap=200_000_000,
               pair_cap=comb(MAX_TARGET, 2), plan_cap=625*MAX_TARGET,
               timeout=timeout)
    expected = tuple(comb(n, k) for k in (1, 2, 3))
    if z["status"] != "VERIFIED" or z["checked"] != expected:
        raise ArithmeticError("independent full-prefix verification failed: " + z["status"])
    return z


def run(path, search, oracle, directory, target, chunk=32, budget=200_000_000,
        max_segments=8, search_timeout=120, verify_timeout=180):
    """One bounded invocation; no skip or mutation; each completed chunk is durable.

    Budget is per search segment, not a bound on rebuilding or verification.
    On search/verification timeout keep the previous verified checkpoint.
    A corrupt checkpoint fails closed; no automatic reset or downgrade.
    """
    if (type(target) is not int or not ANCHOR <= target <= MAX_TARGET
            or type(chunk) is not int or not 1 <= chunk <= 64
            or type(budget) is not int or not 0 <= budget < 2**64
            or type(max_segments) is not int or not 1 <= max_segments <= 256
            or any(type(t) is not int or t <= 0 for t in (search_timeout, verify_timeout))):
        raise ValueError("invalid bounded continuation policy")
    path = Path(path)
    model, anchor = frozen()
    with writer_lock(path):
        existed = path.exists()
        I = load(path, model, anchor) if existed else tuple(anchor)
        if target < len(I):
            raise ValueError("target would roll back certified prefix")
        # Never trust stored digests as proof of uniqueness.
        verify_prefix(oracle, model, I, directory, verify_timeout)
        if not existed:
            atomic_write(path, encode(record(model, anchor, I)))
        ledger = []
        status = "COMPLETE" if len(I) == target else "SEGMENT_LIMIT"
        for _ in range(max_segments):
            if len(I) == target:
                break
            stop = min(target, len(I) + chunk)
            start = len(I)
            try:
                z = extend(search, model, I, stop, budget=budget, timeout=search_timeout)
            except subprocess.TimeoutExpired:
                status = "TIMEOUT_SEARCH"
                ledger.append(dict(start=start, target=stop, status=status, committed=start))
                break
            candidate = tuple(z["indices"])
            state = z["status"]
            if (state not in ("COMPLETE", "UNKNOWN", "BLOCKED")
                    or not start <= len(candidate) <= stop
                    or candidate[:start] != I or (state == "COMPLETE") != (len(candidate) == stop)):
                raise ArithmeticError("invalid continuation result")
            entry = dict(start=start, target=stop, status=state, work=z["work"],
                         committed=start)
            if len(candidate) > start:
                payload = encode(record(model, anchor, candidate))
                try:
                    verify_prefix(oracle, model, candidate, directory, verify_timeout)
                except subprocess.TimeoutExpired:
                    status = "TIMEOUT_VERIFY"
                    entry["status"] = status
                    ledger.append(entry)
                    break
                atomic_write(path, payload)
                I = candidate
                entry["committed"] = len(I)
            ledger.append(entry)
            if state != "COMPLETE":
                status = state
                break
            status = "COMPLETE" if len(I) == target else "SEGMENT_LIMIT"
        return dict(status=status, prefix_length=len(I), target=target,
                    assignment_sha256=digest(assignment_text(I)), segments=ledger,
                    reported_work=sum(e.get("work", 0) for e in ledger))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint", type=Path, required=True)
    p.add_argument("--target", type=int, required=True)
    p.add_argument("--chunk", type=int, default=32)
    p.add_argument("--budget", type=int, default=200_000_000)
    p.add_argument("--max-segments", type=int, default=8)
    p.add_argument("--search-timeout", type=int, default=120)
    p.add_argument("--verify-timeout", type=int, default=180)
    a = p.parse_args()
    with TemporaryDirectory() as work:
        search = compile_native(work)
        oracle = compile_verify(work)
        z = run(a.checkpoint, search, oracle, work, a.target, a.chunk, a.budget,
                a.max_segments, a.search_timeout, a.verify_timeout)
    print(json.dumps(z, sort_keys=True))


if __name__ == "__main__":
    main()
