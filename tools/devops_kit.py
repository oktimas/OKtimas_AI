"""DevOps Kit — docker/k8s/terraform/ansible.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'docker': {'install': 'Docker Desktop', 'run': 'docker compose up', 'best': ['multi-stage builds', '.dockerignore', 'pin base tags']}, 'k8s': {'install': 'minikube/kind', 'run': 'kubectl apply -f k8s/', 'best': ['labels/selectors', 'readiness probes', 'HPA']}, 'terraform': {'install': 'terraform binary', 'run': 'terraform plan', 'best': ['remote state', 'modules', 'plan before apply']}, 'ansible': {'install': 'pip install ansible', 'run': 'ansible-playbook site.yml', 'best': ['idempotent tasks', 'roles structure', 'vault for secrets']}}


def list_items():
    return sorted(RECIPES)


def recipe(name: str) -> str:
    r = RECIPES.get(name.lower())
    if not r:
        return "❌ Unknown. Have: " + ", ".join(list_items())
    out = ["⚡ " + name.upper()]
    for k, v in r.items():
        out.append("%s: %s" % (k, v))
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    print(recipe(sys.argv[1]) if len(sys.argv) > 1
          else "Items: " + ", ".join(list_items()))
