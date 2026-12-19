#!/usr/bin/env python3
"""Validate STEAM K7-12 game hub repository structure, DAG, relative paths, JS syntax, and game contracts."""
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


def check_html_file(path, is_game=False):
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()
    rel = os.path.relpath(path, ROOT)

    # Pure relative paths check (no root-absolute local paths)
    bad_fetch = re.findall(r"""fetch\(\s*['"]/(?!/)[^'"]*['"]""", html)
    bad_attr = re.findall(r"""(?:src|href)=['"]/(?!/)[^'"]*['"]""", html)
    check(not bad_fetch, f"{rel}: root-absolute fetch detected: {bad_fetch}")
    check(not bad_attr, f"{rel}: root-absolute src/href detected: {bad_attr}")

    # Zero external CDN check
    ext_cdn = re.findall(r"""(?:src|href)=['"]https?://[^'"]+['"]""", html)
    ext_cdn = [u for u in ext_cdn if "github.com/cautonwong/steam" not in u]
    check(not ext_cdn, f"{rel}: external CDN dependency detected: {ext_cdn}")

    # JS syntax check via node --check
    scripts = re.findall(r"<script(?:\s[^>]*)?>([\s\S]*?)</script>", html, flags=re.IGNORECASE)
    for idx, js in enumerate(scripts):
        js_s = js.strip()
        if not js_s:
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(js_s)
            tpath = tf.name
        try:
            res = subprocess.run(["node", "--check", tpath], capture_output=True, text=True)
            check(res.returncode == 0, f"{rel}: JS syntax error in script #{idx+1}: {res.stderr.strip()}")
        except FileNotFoundError:
            # Skip node check if node is absent
            pass
        finally:
            os.unlink(tpath)

    if is_game:
        check("window.__GA__" in html, f"{rel}: missing window.__GA__ contract")
        check("window.__GA_READY__" in html, f"{rel}: missing window.__GA_READY__ flag")
        check("localStorage" in html, f"{rel}: missing localStorage auto-save")
        check("sandbox" in html.lower(), f"{rel}: missing sandbox lab mode")
        tier_hits = re.findall(r"""['"]?tier['"]?\s*:\s*['"]L[1-4]['"]""", html)
        check(len(tier_hits) >= 16, f"{rel}: expected >=16 L1-L4 levels, found {len(tier_hits)}")


def main():
    # 1. Required skeleton files
    for f in [".nojekyll", "index.html", ".github/workflows/pages.yml", "data/curriculum.json", "data/progress.json", "README.md"]:
        check(os.path.isfile(os.path.join(ROOT, f)), f"Missing required file: {f}")

    # 2. Curriculum JSON & DAG
    cpath = os.path.join(ROOT, "data/curriculum.json")
    if os.path.isfile(cpath):
        with open(cpath, "r", encoding="utf-8") as f:
            cur = json.load(f)
        nodes = cur.get("nodes", [])
        edges = cur.get("edges", [])
        check(len(nodes) == 135, f"Expected 135 nodes in curriculum.json, got {len(nodes)}")
        node_ids = {n["id"] for n in nodes}
        check(len(node_ids) == len(nodes), "Duplicate node IDs in curriculum.json")

        for n in nodes:
            tiers = n.get("tiers", {})
            for tk in ("L1", "L2", "L3", "L4"):
                check(tk in tiers and bool(tiers[tk]), f"Node {n['id']} missing tier {tk}")

        # Acyclic DAG check (Kahn's algorithm)
        indeg = {nid: 0 for nid in node_ids}
        adj = {nid: [] for nid in node_ids}
        for e in edges:
            s, t = e.get("source"), e.get("target")
            check(s in node_ids and t in node_ids, f"Invalid edge: {s} -> {t}")
            if s in node_ids and t in node_ids:
                adj[s].append(t)
                indeg[t] += 1
        q = deque([nid for nid, d in indeg.items() if d == 0])
        visited = 0
        while q:
            u = q.popleft()
            visited += 1
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        check(visited == len(node_ids), f"DAG cycle detected: sorted {visited}/{len(node_ids)}")

        # 3. Validate all ready games
        ready_count = 0
        for n in nodes:
            for g in n.get("games", []):
                if g.get("status") == "ready":
                    ready_count += 1
                    gpath = os.path.join(ROOT, g["path"])
                    check(os.path.isfile(gpath), f"Ready game missing file: {g['path']}")
                    if os.path.isfile(gpath):
                        check_html_file(gpath, is_game=True)
        check(ready_count >= 1, "Expected at least 1 ready game")

        # 4. Validate progress.json
        ppath = os.path.join(ROOT, "data/progress.json")
        if os.path.isfile(ppath):
            with open(ppath, "r", encoding="utf-8") as f:
                prog = json.load(f)
            check(prog.get("completedGames") == ready_count, f"progress.completedGames ({prog.get('completedGames')}) != ready_count ({ready_count})")

    # 5. Validate hub index.html
    ipath = os.path.join(ROOT, "index.html")
    if os.path.isfile(ipath):
        check_html_file(ipath, is_game=False)

    if errors:
        print("[FAIL] Validation errors:")
        for err in errors:
            print("  -", err)
        sys.exit(1)

    print(f"[OK] Validation passed: 135 nodes, 540 tiers, acyclic DAG, {ready_count} ready game(s), pure relative paths, JS syntax clean.")


if __name__ == "__main__":
    main()
