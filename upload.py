"""Uploads this whole folder (v1, v2, v3) to GitHub in one go.

Usage:   python upload.py
         python upload.py https://github.com/yourname/pothole-detection-lab.git
Create an EMPTY repository on github.com first (no README, no .gitignore).
"""
import shutil
import subprocess
import sys
from pathlib import Path


def git(*args, check=True):
    print("$ git", " ".join(args))
    result = subprocess.run(["git", *args])
    if check and result.returncode != 0:
        print("\nStopped: that git command failed (see the message above).")
        sys.exit(1)
    return result


def git_out(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()


def main():
    if not shutil.which("git"):
        sys.exit("Git is not installed. Install it from https://git-scm.com/downloads and run again.")

    here = Path(__file__).resolve().parent
    import os
    os.chdir(here)

    url = sys.argv[1] if len(sys.argv) > 1 else input("Paste your empty GitHub repository URL: ").strip()
    if not url:
        sys.exit("No repository URL given.")

    if not (here / ".git").exists():
        git("init")
    if not git_out("config", "user.name"):
        git("config", "user.name", input("Your name for commits: ").strip() or "Student")
    if not git_out("config", "user.email"):
        git("config", "user.email", input("Your email for commits: ").strip() or "student@example.com")

    git("branch", "-M", "main")
    git("add", ".")
    if git_out("status", "--porcelain"):
        git("commit", "-m", "Pothole Lab: v1 perceptron, v2 data explorer + ANN, v3 CNN models")
    else:
        print("Nothing new to commit.")

    if "origin" in git_out("remote").split():
        git("remote", "set-url", "origin", url)
    else:
        git("remote", "add", "origin", url)

    print("\nUploading... a browser window may open asking you to sign in to GitHub.")
    result = git("push", "-u", "origin", "main", check=False)
    if result.returncode != 0:
        sys.exit("\nPush failed. Check: the URL is right, the repository is EMPTY, and you are signed in to GitHub.")
    print("\nDone! Open", url.removesuffix(".git"), "to see v1, v2 and v3.")


if __name__ == "__main__":
    main()
