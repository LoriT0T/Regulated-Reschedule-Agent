"""audit_modularity — the COMPARTMENTALIZATION §5 check, run as part of verify.

Flags: (a) any component importing a SIBLING component (horizontal import, rule 2),
(b) any component lacking an isolated test (rule 4). Exit non-zero on any violation.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
COMPONENTS = os.path.join(ROOT, "src", "components")
TESTS = os.path.join(ROOT, "tests")

HORIZONTAL = re.compile(r"^\s*(from\s+components\.(\w+)\s+import|import\s+components\.(\w+))", re.M)


def main() -> int:
    violations = []
    comp_files = [f for f in os.listdir(COMPONENTS)
                  if f.endswith(".py") and f != "__init__.py"]

    for f in sorted(comp_files):
        name = f[:-3]
        src = open(os.path.join(COMPONENTS, f), encoding="utf-8").read()
        for m in HORIZONTAL.finditer(src):
            sibling = m.group(2) or m.group(3)
            if sibling and sibling != name:
                violations.append(f"[horizontal-import] {f} imports sibling components.{sibling}")
        test_path = os.path.join(TESTS, f"test_{name}.py")
        if not os.path.exists(test_path):
            violations.append(f"[no-isolated-test] {f} has no tests/test_{name}.py")

    if violations:
        print("MODULARITY AUDIT: FAIL")
        for v in violations:
            print("  -", v)
        return 1
    print(f"MODULARITY AUDIT: PASS ({len(comp_files)} components, no horizontal imports, all tested)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
