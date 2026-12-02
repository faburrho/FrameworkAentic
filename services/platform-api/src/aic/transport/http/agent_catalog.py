"""Versioned role and skill metadata shipped with Platform API."""

import json
import os
import re
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def roles():
    directory = os.getenv("AGENT_CATALOG_DIR")
    if not directory:
        raise RuntimeError("AGENT_CATALOG_DIR must point to the central agent catalog")
    root = Path(directory)
    definitions = json.loads((root / "registry" / "agents.json").read_bytes())
    shared = json.loads((root / "registry" / "shared-skills.json").read_bytes())
    common = [{"name": skill["name"], "version": skill["version"]} for skill in shared]
    versions = {}
    for name in sorted({skill for role in definitions for skill in role["skills"]}):
        _, metadata, _ = (root / "skills" / name / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
        version = re.search(r'^\s*version:\s*"([^"\n]+)"\s*$', metadata, flags=re.MULTILINE)
        if version is None:
            raise ValueError(f"Missing skill version: {name}")
        versions[name] = version.group(1)
    return {
        role["id"]: {
            "role_id": role["id"],
            "title": role["title"],
            "version": role["version"],
            "default_skills": [{"name": name, "version": versions[name]} for name in role["skills"]],
            "shared_skills": common,
        }
        for role in definitions
    }
