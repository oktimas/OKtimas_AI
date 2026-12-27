# Ray Layer — docs/ray_layer.md

**Repo adopted:** ray-project/ray (repo #25 / #40-nayi, Wave 37)
**License:** **Apache-2.0** — LICENSE verbatim in `external/ray/LICENSE`
**Provenance:** `external/ray/ORIGIN.md`
**Layer file:** `brain/ray_layer.py`
**Tests:** `tests/test_ray_layer.py` — **55/55 OK** (py3.10, offline, deterministic)
**Registry tool:** `ray` (26 params)
**Route:** `^(ray)\b` → `handle_ray_command`

## 1. Kya hai ye layer?

Ray ek **Python-based** distributed computing framework hai ML aur AI workloads ke liye.
Yeh distributed actors, tasks, object store, autoscaling, Ray Serve (model serving),
Ray Tune (hyperparameter tuning), Ray RLlib (reinforcement learning), aur Ray Data
(data processing) provide karta hai. Hamara yeh ek **native Python port** hai — zero
external deps (no distributed system), deterministic, offline simulation.

## 2. Supported resources

| Resource | Description |
|----------|-------------|
| **cpu** | CPU resources |
| **gpu** | GPU resources |
| **memory** | Memory resources |

## 3. Commands (`ray ...`)

```
ray check | version | tasks | actors | objects | cluster | serve | tune | rllib | data
ray task add <name> <func> <num_cpus> <num_gpus> [memory]
ray task show <name> | task remove <name>
ray actor add <name> <class> <num_cpus> <num_gpus> [memory]
ray actor show <name> | actor remove <name>
ray object put <object_id> <size_mb> [ttl]
ray object get <object_id> | object list | object remove <object_id>
ray cluster add <node_id> <cpus> <gpus> <memory> | cluster remove <node_id>
ray serve add <deployment> <route> [num_replicas]
ray tune add <experiment> <search_space> [num_samples]
ray rllib add <algorithm> <env> [num_workers]
ray data add <dataset> <path> [format]
ray report [n] | stats | clean
```

### Examples

```bash
# Layer status
ray check

# Version
ray version

# List tasks
ray tasks

# Add a task
ray task add train_model train_fn 2 1 4096

# Show task details
ray task show train_model

# Remove a task
ray task remove train_model

# Add an actor
ray actor add model_actor ModelActor 2 1 8192

# List actors
ray actors

# Put object in store
ray object put obj-1 100 3600

# Get object
ray object get obj-1

# Add cluster node
ray cluster add node-1 8 2 32768

# List cluster
ray cluster

# Add serve deployment
ray serve add my-deploy /predict 3

# Add tune experiment
ray tune add exp-1 '{"lr": [0.01, 0.001]}' 50

# Add RLlib algorithm
ray rllib add PPO CartPole-v1 4

# Add data dataset
ray data add train-ds /data/train.parquet parquet

# Stats
ray stats

# Report (last N tasks)
ray report 5

# Clean (confirm-gated)
ray clean confirm=yes
```

## 4. Registry tool `ray` (26 params)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Operation: check, version, tasks, actors, objects, cluster, serve, tune, rllib, data, task_add, task_show, task_remove, actor_add, actor_show, actor_remove, object_put, object_get, object_remove, cluster_add, cluster_remove, serve_add, tune_add, rllib_add, data_add, report, stats, clean |
| name | str | "" | Task/actor name |
| func | str | "" | Task function |
| num_cpus | float | 1.0 | CPU resources |
| num_gpus | float | 0.0 | GPU resources |
| memory | int | 0 | Memory in MB |
| class_name | str | "" | Actor class name |
| object_id | str | "" | Object store ID |
| size_mb | int | 0 | Object size in MB |
| ttl | int | 0 | Object TTL in seconds |
| node_id | str | "" | Cluster node ID |
| cpus | int | 0 | Node CPUs |
| gpus | int | 0 | Node GPUs |
| deployment | str | "" | Serve deployment name |
| route | str | "/" | Serve route |
| num_replicas | int | 1 | Serve replicas |
| experiment | str | "" | Tune experiment name |
| search_space | str | "{}" | Tune search space JSON |
| num_samples | int | 10 | Tune num samples |
| algorithm | str | "" | RLlib algorithm |
| env | str | "" | RLlib environment |
| num_workers | int | 1 | RLlib workers |
| dataset | str | "" | Data dataset name |
| path | str | "" | Data path |
| fmt | str | "parquet" | Data format |
| port | int | 8000 | Reserved port |
| limit | int | 5 | Report limit |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |

## 5. Master brain route

Pattern: `^(ray)\b` → `handle_ray_command(text, user_input)`

## 6. Safety / Privacy

- **Sab local:** JSON state file (`ray_state.json`), koi network nahi
- **Cluster:** simulation only, koi network binding nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `ray clean` needs `confirm=yes` ya `confirm=confirm`
- **Tool kabhi raise nahi karta:** sab errors caught, string response mein return

## 7. Testing + proof

- `tests/test_ray_layer.py` — **55/55 OK** (py3.10, 2026-11-18)
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, tasks, actors, objects, cluster, serve, tune, rllib, data, task_add/show/remove, actor_add/show/remove, object_put/get/remove, cluster_add/remove, serve_add, tune_add, rllib_add, data_add, report, stats, clean

## 8. License obligations

- `external/ray/LICENSE` verbatim (Apache-2.0).
- Attribution: OKTIMAS Ray Layer = ray-project/ray (Apache-2.0)
  ke concept ka native Python port. Apache notice preserved.
