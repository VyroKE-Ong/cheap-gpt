#!/usr/bin/env python3
"""Make pro/gpt-6.3-astra behave like native gpt-6.3-astra in Codex (incl. real Persistent mode),
and give DeepSeek flash the Persistent mode only (needed for /goal).

Copies the native Astra catalog entry (instructions template, model_messages with the
persistent instructions, reasoning levels incl. persistent, tools, context window) onto the
pro entry, keeping pro's own name/routing and leaving out native-only transport features.
opencodex rewrites these files on catalog refresh; a launchd agent
(com.user.codex-pro-persistent) reruns this script whenever they change.
Writes only when something differs, so it does not retrigger itself. Safe to rerun.
Backups: ~/.codex/backup-before-pro-persistent/
"""
import copy, json, os

SOURCE, TARGET = "gpt-6.3-astra", "pro/gpt-6.3-astra"
KEEP_FROM_TARGET = {"slug", "display_name", "description", "priority",
                    "opencodex_capability_provenance", "opencodex_native_source_priority",
                    "opencodex_multi_agent_version_origin",
                    # native-only transport/billing features the relay may not support
                    "service_tiers", "additional_speed_tiers", "use_responses_lite", "comp_hash"}
FILES = ["opencodex-catalog.json", "models_cache.json"]
# Models that get only Persistent (level + instructions + clock), not the whole Astra entry.
# Matched on the model name after the provider prefix, so renaming the provider doesn't break it.
PERSISTENT_ONLY_PREFIXES = ["deepseek-v4.1-flash", "deepseek-v4-pro"]


def patch(path):
    with open(path) as f:
        data = json.load(f)
    models = data.get("models", [])
    by = {m.get("slug"): i for i, m in enumerate(models)}
    if SOURCE not in by or TARGET not in by:
        return f"{os.path.basename(path)}: skipped (missing {SOURCE if SOURCE not in by else TARGET})"
    old = models[by[TARGET]]
    new = copy.deepcopy(models[by[SOURCE]])
    for k in KEEP_FROM_TARGET:
        if k in old: new[k] = old[k]
        else: new.pop(k, None)
    if new == old:
        return f"{os.path.basename(path)}: already up to date"
    models[by[TARGET]] = new
    return _write(path, data, f"patched {TARGET}")


def add_persistent_only(models, source):
    """Give persistent-capable models (e.g. DeepSeek flash) only the Persistent pieces of native
    Astra: the persistent reasoning level, the persistent instructions and the clock tool. Their
    own instructions, context window and tools stay as they are. Returns slugs changed."""
    level = next(l for l in source["supported_reasoning_levels"] if l.get("effort") == "persistent")
    src_msgs = source.get("model_messages") or {}
    changed = []
    for m in models:
        name = m.get("slug", "").split("/", 1)[-1]
        if "/" not in m.get("slug", "") or not any(name.startswith(p) for p in PERSISTENT_ONLY_PREFIXES):
            continue
        before = json.dumps(m, sort_keys=True)
        levels = m.setdefault("supported_reasoning_levels", [])
        if not any(l.get("effort") == "persistent" for l in levels):
            levels.append(copy.deepcopy(level))
        msgs = m.get("model_messages") or {}
        for k in ("persistent_turn_budget", "persistent_instructions"):
            if k in src_msgs:
                msgs[k] = copy.deepcopy(src_msgs[k])
        m["model_messages"] = msgs
        tools = m.get("experimental_supported_tools") or []
        if "clock" not in tools:
            tools.append("clock")
        m["experimental_supported_tools"] = tools
        if json.dumps(m, sort_keys=True) != before:
            changed.append(m["slug"])
    return changed


def patch_persistent_only(path):
    with open(path) as f:
        data = json.load(f)
    models = data.get("models", [])
    source = next((m for m in models if m.get("slug") == SOURCE), None)
    if source is None:
        return f"{os.path.basename(path)}: skipped persistent-only (missing {SOURCE})"
    changed = add_persistent_only(models, source)
    if not changed:
        return f"{os.path.basename(path)}: persistent-only already up to date"
    return _write(path, data, "added persistent to " + ", ".join(changed))


def _write(path, data, msg):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, ensure_ascii=False)
    os.chmod(tmp, os.stat(path).st_mode & 0o777)
    os.replace(tmp, path)
    return f"{os.path.basename(path)}: {msg}"


if __name__ == "__main__":
    home = os.path.expanduser("~/.codex")
    for name in FILES:
        print(patch(os.path.join(home, name)))
        print(patch_persistent_only(os.path.join(home, name)))
