import os
import json
import subprocess
import argparse
import time
from git import Repo
import tempfile

# ---------------------------
# Step 1: Parse Command Line Arguments
# ---------------------------
parser = argparse.ArgumentParser(description="PMD Repository Miner by Urooj Saleem")
parser.add_argument("--repo", required=True, help="Git repository URL or local path")
parser.add_argument("--ruleset", required=True, help="Path to PMD ruleset XML file")
parser.add_argument("--out", required=True, help="Output directory for results")
parser.add_argument("--pmd", required=True, help="Path to PMD executable (pmd.bat)")
parser.add_argument("--limit", type=int, default=10, help="Number of commits to analyze (for testing)")

args = parser.parse_args()

# ---------------------------
# Step 2: Configuration
# ---------------------------
REPO_URL = args.repo
RULESET_PATH = args.ruleset
OUTPUT_DIR = args.out
PMD_PATH = args.pmd
LIMIT_COMMITS = args.limit
TEMP_REPO_PATH = os.path.join(tempfile.gettempdir(), "PMD_temp_repo")
SUMMARY_FILE = os.path.join(OUTPUT_DIR, "summary.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------
# Step 3: Clone or Load Repository
# ---------------------------
if not os.path.exists(TEMP_REPO_PATH):
    print(f"\nCloning repository from {REPO_URL} ...")
    Repo.clone_from(REPO_URL, TEMP_REPO_PATH)
else:
    print("\nRepository already exists, skipping clone...")

repo = Repo(TEMP_REPO_PATH)

# ---------------------------
# Step 3a: Get the default branch dynamically
# ---------------------------
try:
    default_branch = repo.active_branch.name
except TypeError:
    default_branch = repo.branches[0].name

commits = list(repo.iter_commits(default_branch))
print(f"Total commits found on branch '{default_branch}': {len(commits)}")

# ---------------------------
# Step 4: Initialize Tracking
# ---------------------------
results_warnings = []
results_java_counts = []
warning_stats = {}
start_time = time.time()

# ---------------------------
# Step 5: Process Each Commit
# ---------------------------
for i, commit in enumerate(commits[:LIMIT_COMMITS]):
    print(f"\n[{i+1}/{LIMIT_COMMITS}] Checking out commit: {commit.hexsha[:7]}")
    repo.git.checkout(commit)

    # Count Java files
    java_files = [
        os.path.join(dp, f)
        for dp, dn, fn in os.walk(TEMP_REPO_PATH)
        for f in fn if f.endswith(".java")
    ]
    results_java_counts.append(len(java_files))

    # Run PMD
    output_json = os.path.join(OUTPUT_DIR, f"commit_{i+1}.json")
    cmd = [
        PMD_PATH,
        "check",
        "-d", TEMP_REPO_PATH,
        "-R", RULESET_PATH,
        "-f", "json",
        "-r", output_json
    ]

    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode == 1 or result.returncode == 2:
            print(f"❌ PMD failed for commit {commit.hexsha[:7]}: {result.stderr}")
            continue
        elif result.returncode == 4:
            pass  # PMD found violations, we record them but do not print a warning
        else:
            print(f"✅ PMD ran successfully for commit {commit.hexsha[:7]}")

    except Exception as e:
        print(f"❌ PMD execution error for commit {commit.hexsha[:7]}: {e}")
        continue

    # Parse PMD result
    if not os.path.exists(output_json) or os.path.getsize(output_json) == 0:
       continue  # silently skip commits with empty/missing output

    try:
        with open(output_json, "r", encoding="utf-8") as f:
            data = json.load(f)

        warnings = data.get("files", [])
        total_warnings = sum(len(file["violations"]) for file in warnings)
        results_warnings.append(total_warnings)

        for file_data in warnings:
            for v in file_data["violations"]:
                rule = v["rule"]
                warning_stats[rule] = warning_stats.get(rule, 0) + 1

    except Exception as e:
        print(f"Error reading PMD output for commit {commit.hexsha[:7]}: {e}")

# ---------------------------
# Step 6: Summary Computation
# ---------------------------
avg_java_files = round(sum(results_java_counts) / len(results_java_counts), 2) if results_java_counts else 0
avg_warnings = round(sum(results_warnings) / len(results_warnings), 2) if results_warnings else 0
estimated_total_warnings = round(avg_warnings * len(commits), 2)

summary = {
    "location": TEMP_REPO_PATH,
    "stat_of_repository": {
        "number_of_commits": len(commits),
        "avg_of_num_java_files": avg_java_files,
        "avg_of_num_warnings": avg_warnings,
        "estimated_total_warnings": estimated_total_warnings
    },
    "stat_of_warnings": warning_stats
}

# ---------------------------
# Step 7: Save Results
# ---------------------------
with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=4)

end_time = time.time()

# ---------------------------
# Step 8: Display Final Report
# ---------------------------
print("\n--- Analysis Complete ---")
print(f"Average Java Files per Commit: {avg_java_files}")
print(f"Average Warnings per Commit: {avg_warnings}")
print(f"Estimated Total Warnings: {estimated_total_warnings}")
print(f"Runtime: {round(end_time - start_time, 2)} seconds")

print("\nTop 5 Most Common PMD Rules:")
top_rules = sorted(warning_stats.items(), key=lambda x: x[1], reverse=True)[:5]
for rule, count in top_rules:
    print(f" - {rule}: {count}")

print(f"\n✅ Summary saved to: {SUMMARY_FILE}")
