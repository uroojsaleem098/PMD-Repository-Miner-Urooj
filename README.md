# PMD Repository Miner
**Author:** Urooj Saleem  
**Version:** 1.0  
**Description:**  
A Python-based tool that mines static analysis data using **PMD** from multiple commits in a Git repository.  
It automatically clones a repository, runs PMD analysis on each commit, and generates summary statistics about code quality issues over time.

---

## Requirements

### Software
- **Python 3.10+**
- **PMD 7.18.0** (Download from: [https://pmd.github.io](https://pmd.github.io))

### Python Libraries
Install dependencies using:
```bash
pip install -r requirements.txt

Project Structure
PMD-Repository-Miner-Urooj/
│
├── main.py                     # Main Python script for mining
├── ruleset.xml                 # PMD rules configuration file
├── requirements.txt            # Python dependency list
├── README.md                   # Project documentation
└── Output/                     # Folder where JSON reports and summary are saved

How to Run

1.Clone or download this project
Place all files in one folder, e.g., F:\PMD-Repository-Miner-Urooj

2.Run PMD manually (optional test):
"F:\Programming Test TOOLS\pmd\pmd-bin-7.18.0\bin\pmd.bat" check --dir "F:\PMD-Repository-Miner-Urooj\temp_repo\src\main\java" --rulesets "F:\PMD-Repository-Miner-Urooj\ruleset.xml" -f json -r "F:\PMD-Repository-Miner-Urooj\Output\test.json"

3.Run main.py script:
python main.py --repo "https://github.com/apache/commons-lang.git" --ruleset "F:\PMD-Repository-Miner-Urooj\ruleset.xml" --out "F:\PMD-Repository-Miner-Urooj\Output" --pmd "F:\Programming Test TOOLS\pmd\pmd-bin-7.18.0\bin\pmd.bat" --limit 10

4.The program will:
    *Clone the repository (if not already cloned)
    *Checkout commits one by one
    *Run PMD static analysis
    *Save results as individual commit_X.json files
    *Generate a summarized report: summary.json

📊 Output Files
*commit_X.json → Detailed PMD results for each commit
*summary.json → Final summary report containing:
     *Average number of Java files
     *Average warnings per commit
     *Estimated total warnings
     *Most frequent PMD rule violations

Example Output (summary.json)
{
    "location": "F:\\PMD-Repository-Miner-Urooj\\temp_repo",
    "stat_of_repository": {
        "number_of_commits": 899.0,
        "avg_of_num_java_files": 526.5,
        "avg_of_num_warnings": 899.0,
        "estimated_total_warnings": 8082010.0
    },
    "stat_of_warnings": {
        "AvoidDuplicateLiterals": 8100,
        "AvoidCatchingGenericException": 53
    }
}


Notes
*Ensure that your PMD path and output directory are correct before running.
*Use smaller commit limits (--limit 5) for faster testing.
*You can open summary.json in any text editor or use pandas in Python for further analysis.

Author
Urooj Saleem
Developed as part of the Programming Test - PMD Repository Miner Project (2025)