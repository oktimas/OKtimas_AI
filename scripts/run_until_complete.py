# -*- coding: utf-8 -*-
"""Run integration until every known repo has a verified card.

Loop:
  1. wait while another writer holds brain/data/repo_cards.lock
  2. build the missing list (union of all lists minus existing cards)
  3. integrate each missing repo (clone if space, else metadata-only card)
  4. repeat until nothing is missing (or no progress in a full pass)

Detached-safe: writes everything to disk, log at _run_until_complete.log.
Usage: python scripts/run_until_complete.py [--max-passes 50] [--batch 200]
"""
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

VERIFY = os.path.join(ROOT, "brain", "data", "repo_verify_all.json")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
LOCK = os.path.join(ROOT, "brain", "data", "repo_cards.lock")
RUNNER_LOCK = os.path.join(ROOT, "brain", "data", "run_until_complete.lock")
LOG = os.path.join(ROOT, "_run_until_complete.log")

import integrate_repo as ir  # noqa: E402


def say(msg):
    line = "%s %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def pid_alive(pid):
    if not pid:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False
    except Exception:
        return False


def wait_for_writer():
    while os.path.exists(LOCK):
        try:
            pid = int(open(LOCK, encoding="utf-8").read().strip() or 0)
        except Exception:
            pid = 0
        if pid and not pid_alive(pid):
            say("stale lock from dead pid %d — removing" % pid)
            try:
                os.remove(LOCK)
            except OSError:
                pass
            return
        age = 0.0
        try:
            age = time.time() - os.path.getmtime(LOCK)
        except OSError:
            pass
        if age > 3 * 3600:          # stale lock from a dead run
            try:
                os.remove(LOCK)
            except OSError:
                pass
            return
        time.sleep(60)


def missing_slugs():
    verify = json.load(open(VERIFY, encoding="utf-8"))
    cards = ir.load_cards()
    return [r["slug"] for r in verify if r["slug"] not in cards]


SNAP_DIR = os.path.join(ROOT, "brain", "data", "backups")


def snapshot():
    """Timestamped copy of the cards file after every pass (cheap insurance)."""
    try:
        os.makedirs(SNAP_DIR, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        shutil.copy2(CARDS, os.path.join(SNAP_DIR, "repo_cards_%s.json" % stamp))
        snaps = sorted(os.listdir(SNAP_DIR))
        for old in snaps[:-12]:
            try:
                os.remove(os.path.join(SNAP_DIR, old))
            except OSError:
                pass
    except Exception:
        pass


def main():
    max_passes = 50
    batch = 200
    workers = 6
    do_clone = True
    args = sys.argv[1:]
    if "--max-passes" in args:
        max_passes = int(args[args.index("--max-passes") + 1])
    if "--batch" in args:
        batch = int(args[args.index("--batch") + 1])
    if "--workers" in args:
        workers = int(args[args.index("--workers") + 1])
    if "--no-clone" in args:
        do_clone = False

    with open(RUNNER_LOCK, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))
    try:
        for p in range(1, max_passes + 1):
            wait_for_writer()
            todo = missing_slugs()
            say("pass %d: missing=%d (D free %.2f GB)"
                % (p, len(todo), ir.free_gb()))
            if not todo:
                say("COMPLETE: every known repo has a card")
                return 0
            chunk = todo[:batch]
            before = len(ir.load_cards())
            # own the writer lock for this pass (single-writer rule)
            with open(LOCK, "w", encoding="utf-8") as fh:
                fh.write(str(os.getpid()))
            try:
                from concurrent.futures import ThreadPoolExecutor
                pool = ThreadPoolExecutor(max_workers=workers)
                futures = {pool.submit(ir.integrate, slug, do_clone, True): slug
                           for slug in chunk}
                done = 0
                for fut, slug in futures.items():
                    try:
                        fut.result(timeout=120)
                    except TimeoutError:
                        say("  timeout %s (skipped)" % slug)
                    except Exception as exc:  # noqa: BLE001
                        say("  error %s: %s" % (slug, exc))
                    done += 1
                    if done % 25 == 0:
                        say("  %d/%d (cards=%d, free %.2f GB)"
                            % (done, len(chunk), len(ir.load_cards()),
                               ir.free_gb()))
                pool.shutdown(wait=False, cancel_futures=True)
            finally:
                try:
                    os.remove(LOCK)
                except OSError:
                    pass
            changed_q = ir.flush_queue()
            say("queue flushed: %d status rows updated" % changed_q)
            snapshot()
            after = len(ir.load_cards())
            say("pass %d done: cards %d -> %d (missing %d -> %d)"
                % (p, before, after, len(todo), len(missing_slugs())))
            if after == before and len(todo) <= len(chunk):
                say("no progress this pass (deferred/blocked) — sleeping 5 min")
                time.sleep(300)
    finally:
        try:
            os.remove(RUNNER_LOCK)
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
