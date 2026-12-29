"""Run only repository-authored exercises, in disposable working directories."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import select
import shutil
import subprocess
import tempfile
import time

LABS = Path(__file__).resolve().parent
FIXTURES = LABS / "fixtures"
VERSION = "1.17.3"


def records(path):
    counts = Counter(path.read_bytes().removesuffix(b"\n").split(b"\n"))
    return counts == Counter({b"101": 1, b"102": 1, b"103": 1})


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class Lab:
    def __init__(self, path):
        self.path = path
        self.env = {
            "PATH": os.environ["PATH"], "HOME": str(path), "LANG": "C",
            "TF_IN_AUTOMATION": "1", "CHECKPOINT_DISABLE": "1", "TF_INPUT": "0",
        }

    def tf(self, *args, status=0, quiet=False):
        args = ["terraform", *args]
        if not quiet:
            print("+", " ".join(args), flush=True)
        result = subprocess.run(args, cwd=self.path, env=self.env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        if not quiet or result.returncode != status:
            print(result.stdout, end="")
        require(result.returncode == status,
                f"{args[1]}: expected exit {status}, got {result.returncode}")
        return result.stdout

    def copy(self, name):
        shutil.copytree(LABS / name, self.path, dirs_exist_ok=True, ignore=shutil.ignore_patterns(
            ".terraform", "*.tfstate", "*.tfstate.*", "*.tfplan", "*.tfvars*"))

    def edit(self, name, before, after):
        path = self.path / name
        source = path.read_text()
        require(source.count(before) == 1, f"expected one occurrence in {name}: {before}")
        path.write_text(source.replace(before, after))

    def seed(self):
        self.tf("init", "-no-color")
        self.tf("apply", "-no-color", "-auto-approve")

    def plan(self, status, *args):
        return self.tf("plan", "-no-color", "-detailed-exitcode", *args, status=status)

    def saved(self, name="change.tfplan"):
        return json.loads(self.tf("show", "-json", name, quiet=True))

    def state(self):
        return json.loads(self.tf("show", "-json", quiet=True))


def tf01(lab):
    lab.copy("tf01")
    lab.seed()
    address = "terraform_data.delivery"
    state = lab.state()["values"]["root_module"]["resources"][0]
    require(state["address"] == address and state["values"]["input"] == "101,102,103",
            "unexpected record of intent")
    actual = lab.path / "delivery.txt"
    shutil.copyfile(FIXTURES / "duplicate.txt", actual)
    print(f"Recorded address: {address}; id: {state['values']['id']} (generated)")
    lab.plan(0)
    require(not records(actual), "duplicate control was incorrectly accepted")
    print("No infrastructure changes; delivery rejected: duplicate 102, missing 103")
    shutil.copyfile(FIXTURES / "records.txt", actual)
    require(records(actual), "repaired delivery did not pass")
    lab.plan(0)
    print("Repaired delivery: exactly one of each ID; interval freshness not established")


def tf02(lab):
    lab.copy("tf01")
    lab.tf("init", "-no-color")
    lab.tf("validate", "-no-color")
    lab.edit("main.tf", '"101,102,103"', 'terraform_data.missing.output')
    invalid = lab.tf("validate", "-no-color", status=1)
    require("Reference to undeclared resource" in invalid, "expected undeclared reference")
    lab.edit("main.tf", "terraform_data.missing.output", '"101,102,103"')
    lab.tf("validate", "-no-color")
    lab.plan(2, "-out=change.tfplan")
    require(actions(lab.saved()) == {"terraform_data.delivery": ["create"]}, "wrong initial actions")
    require(not (lab.path / "terraform.tfstate").exists(), "plan unexpectedly wrote state")
    lab.tf("apply", "-no-color", "change.tfplan")
    lab.plan(0)


def local_files(lab):
    lab.copy("tf03")
    shutil.copyfile(FIXTURES / "records.txt", lab.path / "source.txt")
    lab.tf("init", "-no-color", "-lockfile=readonly")


def tf03(lab):
    local_files(lab)
    lock = (lab.path / ".terraform.lock.hcl").read_text()
    require('version     = "2.5.3"' in lock and "hashes" in lock, "unexpected provider lock")
    print(lock)
    lab.tf("validate", "-no-color")
    (lab.path / "source.txt").rename(lab.path / "withheld.txt")
    missing = lab.plan(1)
    require("Read local file data source error" in missing, "expected a failed data read")
    (lab.path / "withheld.txt").rename(lab.path / "source.txt")
    lab.plan(2, "-out=change.tfplan")
    require(actions(lab.saved()) == {"local_file.delivery": ["create"]}, "data read is not a create")
    require(not (lab.path / "delivery.txt").exists(), "plan wrote the managed file")


def actions(plan):
    return {r["address"]: r["change"]["actions"] for r in plan.get("resource_changes", [])
            if r["change"]["actions"] != ["no-op"]}


def tf04(lab):
    lab.copy("tf04")
    lab.tf("init", "-no-color")
    lab.plan(2, "-out=change.tfplan")
    require(actions(lab.saved()) == {
        'terraform_data.feed["orders"]': ["create"], 'terraform_data.feed["stock"]': ["create"],
    }, "wrong enabled identities")
    lab.edit("main.tf", '"Stock"', '"ORDERS"')
    result = lab.plan(1)
    require("Duplicate object key" in result, "normalization collision was missed")
    lab.edit("main.tf", '"ORDERS"', '"Stock"')
    lab.plan(2)


def tf05(lab):
    lab.copy("tf05")
    lab.tf("init", "-no-color")
    graph = lab.tf("graph")
    edges = (("reader", "manifest"), ("metric", "manifest"),
             ("acceptance", "reader"), ("acceptance", "metric"))
    require(all(f'"terraform_data.{consumer}" -> "terraform_data.{producer}"' in graph
                for consumer, producer in edges), "dependency edges were not present")
    lab.plan(2, "-out=change.tfplan")
    reader = next(r for r in lab.saved()["resource_changes"] if r["name"] == "reader")
    require(reader["change"]["after_unknown"]["input"], "expected input to be unknown")
    lab.edit("main.tf", '"orders/12:00Z"', "terraform_data.acceptance.output")
    cycle = lab.tf("validate", "-no-color", status=1)
    require("Cycle:" in cycle, "unexpected validation failure")
    lab.edit("main.tf", "terraform_data.acceptance.output", '"orders/12:00Z"')
    lab.tf("validate", "-no-color")
    lab.tf("apply", "-no-color", "change.tfplan")
    lab.plan(0)


def tf06(lab):
    lab.copy("tf06")
    lab.tf("init", "-no-color")
    bad = lab.plan(1, '-var=feed={source="orders",prefix="deliveries/stock/"}')
    require("Prefix must match" in bad, "wrong rejection")
    lab.tf("test", "-no-color")
    lab.plan(2)


def tf07(lab):
    lab.copy("tf04")
    lab.seed()
    before = lab.tf("state", "list")
    require('terraform_data.feed["orders"]' in before, "wrong initial address")
    lab.edit("main.tf", '"Orders"', '"Sales"')
    lab.plan(2, "-out=change.tfplan")
    require(actions(lab.saved()) == {
        'terraform_data.feed["orders"]': ["delete"], 'terraform_data.feed["sales"]': ["create"],
    }, "address change should propose delete and create")
    lab.edit("main.tf", '"Sales"', '"Orders"')
    lab.plan(0)


def tf08(lab):
    lab.copy("tf01")
    lab.seed()
    lab.edit("main.tf", '"101,102,103"', '"manifest-v2"')
    # Hold Terraform's own lock at its approval prompt; never approve the change.
    with subprocess.Popen(
        ["terraform", "apply", "-no-color", "-input=true"], cwd=lab.path, env=lab.env,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    ) as writer:
        try:
            end = time.monotonic() + 20
            output = b""
            while b"Enter a value:" not in output and time.monotonic() < end:
                if select.select([writer.stdout], [], [], 1)[0]:
                    chunk = os.read(writer.stdout.fileno(), 4096)
                    if not chunk:
                        break
                    output += chunk
            require(b"Enter a value:" in output, "writer never reached approval")
            print("Writer A holds the local state lock at its approval prompt")
            blocked = lab.plan(1, "-lock-timeout=1s")
            require("Error acquiring the state lock" in blocked, "writer B failed for the wrong reason")
            cancelled, _ = writer.communicate(b"no\n", timeout=5)
            require(b"Apply cancelled" in cancelled, "writer A did not cancel")
        finally:
            if writer.poll() is None:
                writer.kill()
                writer.communicate()
    lab.edit("main.tf", '"manifest-v2"', '"101,102,103"')
    lab.plan(0)


def storage(lab):
    lab.copy("tf09")
    lab.tf("init", "-no-color", "-lockfile=readonly")
    lab.tf("validate", "-no-color")


def tf09(lab):
    storage(lab)
    lab.edit("main.tf", "bucket       = module.storage.bucket", 'bucket       = "wrong-bucket"')
    failure = lab.tf("test", "-no-color", status=1)
    require("delivery and observer interfaces disagree" in failure, "wrong composition failure")
    lab.edit("main.tf", 'bucket       = "wrong-bucket"', "bucket       = module.storage.bucket")
    lab.tf("test", "-no-color")


def tf10(lab):
    roots = {}
    for environment in ("dev", "prod"):
        path = lab.path / environment
        path.mkdir()
        unit = Lab(path)
        unit.copy("tf10")
        (path / "env.auto.tfvars").write_text(f'environment = "{environment}"\n')
        unit.seed()
        roots[environment] = unit
    dev, prod = roots["dev"], roots["prod"]
    dev_record = dev.state()["values"]["root_module"]["resources"][0]
    prod_record = prod.state()["values"]["root_module"]["resources"][0]
    require(dev_record["address"] == prod_record["address"] and
            dev_record["values"]["id"] != prod_record["values"]["id"], "environments are not isolated")
    protected_copy = (prod.path / "terraform.tfstate").read_bytes()
    dev.plan(2, "-var=environment=prod", "-out=change.tfplan")
    require(actions(dev.saved()) == {"terraform_data.delivery": ["update"]}, "expected DEV input update")
    dev.plan(0)
    prod.plan(0)
    require((prod.path / "terraform.tfstate").read_bytes() == protected_copy, "PROD state changed")


def tf11(lab):
    lab.copy("tf11")
    lab.seed()
    lab.edit("main.tf", "triggers_replace = 1", "triggers_replace = 2")
    address = "terraform_data.delivery"
    lab.plan(2, "-out=change.tfplan")
    require(actions(lab.saved()) == {address: ["delete", "create"]}, "wrong default order")
    rule = lab.path / "main.tf"
    original = rule.read_text()
    rule.write_text(original.rstrip()[:-1] + "  lifecycle { prevent_destroy = true }\n}\n")
    denied = lab.plan(1)
    require("Instance cannot be destroyed" in denied, "replacement guard did not fire")
    lab.edit("main.tf", "prevent_destroy = true", "create_before_destroy = true")
    lab.plan(2, "-out=change.tfplan")
    require(actions(lab.saved()) == {address: ["create", "delete"]}, "wrong overlap order")
    rule.write_text(original)
    lab.edit("main.tf", "triggers_replace = 2", "triggers_replace = 1")
    lab.plan(0)


def delivery_id(lab, *, moved=False):
    root = lab.state()["values"]["root_module"]
    resources = root["child_modules"][0]["resources"] if moved else root["resources"]
    expected = ("module.delivery." if moved else "") + "terraform_data.delivery"
    require([r["address"] for r in resources] == [expected], "incorrect delivery address")
    return resources[0]["values"]["id"]


def moved_plan(lab):
    (lab.path / "child").mkdir()
    shutil.copyfile(LABS / "tf12" / "child" / "main.tf", lab.path / "child" / "main.tf")
    before = (LABS / "tf12" / "after.tf.txt").read_text()
    (lab.path / "main.tf").write_text(before.split("\nmoved {")[0])
    lab.tf("init", "-no-color")
    lab.plan(2, "-out=change.tfplan")
    source, dest = "terraform_data.delivery", "module.delivery.terraform_data.delivery"
    require(actions(lab.saved()) == {source: ["delete"], dest: ["create"]}, "missing unsafe baseline")
    (lab.path / "main.tf").write_text(before)
    lab.plan(2, "-out=change.tfplan")
    plan = lab.saved()
    require(not actions(plan) and any(r.get("previous_address") == source and r["address"] == dest
                                      for r in plan["resource_changes"]), "expected an address-only move")
    lab.tf("apply", "-no-color", "change.tfplan")
    lab.plan(0)


def tf12(lab):
    lab.copy("tf01")
    lab.seed()
    baseline = delivery_id(lab)
    moved_plan(lab)
    require(delivery_id(lab, moved=True) == baseline, "object identity changed after move")
    print(f"Preserved delivery ID: {baseline}")
    isolated = lab.path / "import-only"
    isolated.mkdir()
    adoption = Lab(isolated)
    adoption.copy("tf01")
    shutil.copyfile(LABS / "tf12" / "import.tf.txt", isolated / "import.tf")
    adoption.tf("init", "-no-color")
    adoption.plan(2, "-out=change.tfplan")
    changes = adoption.saved()["resource_changes"]
    require(len(changes) == 1 and changes[0]["change"]["importing"]["id"] == "synthetic-existing"
            and changes[0]["change"]["actions"] == ["update"], "expected import followed by convergence")
    adoption.tf("apply", "-no-color", "change.tfplan")
    require(delivery_id(adoption) == "synthetic-existing", "adopted the wrong synthetic ID")
    adoption.plan(0)


def tf13(lab):
    local_files(lab)
    lab.tf("apply", "-no-color", "-auto-approve")
    path = lab.path / "delivery.txt"
    require(records(path), "initial delivery invalid")
    shutil.copyfile(FIXTURES / "duplicate.txt", path)
    require(not records(path), "unmanaged edit failed")
    lab.plan(0, "-refresh=false")
    drift = lab.plan(2, "-refresh-only")
    require("local_file.delivery has been deleted" in drift, "unexpected refresh observation")
    lab.plan(2, "-out=change.tfplan")
    require(actions(lab.saved()) == {"local_file.delivery": ["create"]}, "expected file repair")
    lab.tf("apply", "-no-color", "change.tfplan")
    require(records(path), "apply did not repair the file")
    lab.plan(0)


def tf14(lab):
    storage(lab)
    test = "tests/storage.tftest.hcl"
    storage_tf = "modules/storage/main.tf"
    expected = "  expect_failures = [var.prefix]"
    lab.edit(test, expected, "  # expose the validation failure")
    rejected = lab.tf("test", "-no-color", status=1)
    require("Prefix must be deliveries/<source>/" in rejected, "expected prefix diagnostic")
    lab.edit(test, "  # expose the validation failure", expected)
    lab.edit(storage_tf, '"s3:PutObject"', '"s3:*"')
    broad = lab.tf("test", "-no-color", status=1)
    require("Writer action must be exactly s3:PutObject." in broad, "expected permission assertion")
    lab.edit(storage_tf, '"s3:*"', '"s3:PutObject"')
    lab.tf("test", "-no-color")


def tf15(lab):
    lab.copy("tf15")
    dummy = "dummy-learn-not-a-secret"
    lab.tf("init", "-no-color")
    human = lab.plan(2, "-out=change.tfplan")
    require(dummy not in human and "(sensitive value)" in human, "expected redacted plan")
    require(dummy in json.dumps(lab.saved()), "dummy missing from plan JSON")
    lab.tf("apply", "-no-color", "change.tfplan")
    require(dummy in (lab.path / "terraform.tfstate").read_text(), "dummy missing from state")
    require(dummy not in lab.tf("output", "-no-color"), "human output leaked dummy")
    sink = lab.path / "stdout.log"
    sink.write_text(lab.tf("output", "-json", quiet=True))
    require(dummy in sink.read_text(), "expected JSON output exposure")
    sink.unlink()
    require(not sink.exists(), "dummy log cleanup failed")
    print("Human output redacted; plan JSON, state and captured output JSON contained the dummy")


def tf16(lab):
    lab.copy("tf01")
    lab.seed()
    lab.edit("main.tf", '"101,102,103"', '"approved-v2"')
    plan = lab.path / "reviewed.tfplan"
    lab.plan(2, "-out=reviewed.tfplan")
    show = lab.saved(plan.name)
    require(actions(show) == {"terraform_data.delivery": ["update"]}
            and show["resource_changes"][0]["change"]["after"]["input"] == "approved-v2",
            "review rejects wrong actions or inputs")
    reviewed = hashlib.sha256(plan.read_bytes()).digest()
    original = plan.read_bytes()
    plan.write_bytes(original + b"changed")
    require(hashlib.sha256(plan.read_bytes()).digest() != reviewed, "modified artifact passed approval gate")
    print("Changed artifact rejected before apply")
    plan.write_bytes(original)
    lab.edit("main.tf", '"approved-v2"', '"competing-v3"')
    lab.tf("apply", "-no-color", "-auto-approve")
    require(hashlib.sha256(plan.read_bytes()).digest() == reviewed, "wrong reviewed artifact")
    stale = lab.tf("apply", "-no-color", plan.name, status=1)
    require("Saved plan is stale" in stale, "expected stale plan rejection")
    lab.edit("main.tf", '"competing-v3"', '"approved-v2"')
    lab.plan(2, "-out=reviewed.tfplan")
    renewed = lab.saved(plan.name)
    require(actions(renewed) == actions(show) and renewed["resource_changes"][0]["change"]["after"]["input"]
            == show["resource_changes"][0]["change"]["after"]["input"], "re-review failed")
    lab.tf("apply", "-no-color", plan.name)
    lab.plan(0)


def tf17(lab):
    lab.copy("tf17")
    lab.tf("init", "-no-color", "-lockfile=readonly")
    lab.tf("validate", "-no-color")
    mapping = "aws.workload = aws.workload"
    lab.edit("main.tf", mapping, "aws.workload = aws.platform")
    wrong = lab.tf("test", "-no-color", status=1)
    require("Aliases route to the wrong synthetic account." in wrong, "wrong alias failure")
    lab.edit("main.tf", "aws.workload = aws.platform", mapping)
    lab.tf("test", "-no-color")


def tf18(lab):
    lab.copy("tf01")
    lab.seed()
    baseline = delivery_id(lab)
    moved_plan(lab)
    source = lab.path / "terraform.tfstate"
    snapshot = source.read_bytes()
    prior = json.loads(snapshot)
    copy = lab.path / "isolated"
    copy.mkdir()
    shutil.copyfile(lab.path / "main.tf", copy / "main.tf")
    shutil.copytree(lab.path / "child", copy / "child")
    drill = Lab(copy)
    drill.tf("init", "-no-color")
    drill.plan(2, "-out=change.tfplan")
    require(actions(drill.saved()) == {"module.delivery.terraform_data.delivery": ["create"]},
            "expected identity loss without snapshot")
    (copy / "terraform.tfstate").write_bytes(snapshot)
    require(delivery_id(drill, moved=True) == baseline, "restored object identity was wrong")
    drill.plan(0)
    require(source.read_bytes() == snapshot, "source was modified during the drill")
    print(f"Recovered lineage {prior['lineage']}, serial {prior['serial']}, address "
          f"module.delivery.terraform_data.delivery and ID {baseline}; source unchanged")


PROVIDER_LABS = {"tf03", "tf09", "tf13", "tf14", "tf17"}
LABS_BY_ID = {f"tf{i:02}": lab for i, lab in enumerate(
    (tf01, tf02, tf03, tf04, tf05, tf06, tf07, tf08, tf09, tf10, tf11, tf12,
     tf13, tf14, tf15, tf16, tf17, tf18), 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lessons", nargs="+", choices=sorted(LABS_BY_ID))
    parser.add_argument("--providers", action="store_true", help="allow pinned provider initialization")
    args = parser.parse_args()
    if not args.providers and PROVIDER_LABS.intersection(args.lessons):
        parser.error("provider labs require --providers to initialize pinned dependencies")
    with tempfile.TemporaryDirectory(prefix="terraform-learn-") as directory:
        root = Path(directory)
        cache = root / "provider-cache"
        if args.providers:
            cache.mkdir()
        for name in args.lessons:
            path = root / name
            path.mkdir()
            print(f"Working directory: {path} (removed on exit)", flush=True)
            lab = Lab(path)
            if name in PROVIDER_LABS:
                lab.env["TF_PLUGIN_CACHE_DIR"] = str(cache)
            installed = json.loads(lab.tf("version", "-json", quiet=True))["terraform_version"]
            require(installed == VERSION, f"use Terraform {VERSION}, got {installed}")
            LABS_BY_ID[name](lab)
            print(f"PASS {name}", flush=True)


if __name__ == "__main__":
    main()
