# Build log

Newest first. Short entries, including the dead ends and the friction, because the process is part of what's being shared.

## 2026-12-19

- **Milestone 1 done.** OpenFOAM 14 installed on Windows through WSL (Ubuntu 24.04), and `foamRun -help` runs. Friction: a forgotten Ubuntu password, reset from the root account (`wsl -d Ubuntu-24.04 -u root`, then `passwd <user>`). Pasting a block of commands while `sudo` waited for a password burned through the attempts; running `sudo -v` first fixed it.
- Announced the project on X and LinkedIn.
- Repo created with the README, an MIT license and a .gitignore. Security set by hand in GitHub's settings: secret scanning and push protection, Dependabot alerts and security updates, private vulnerability reporting, `main` branch protection, read-only workflow permissions, Wiki and Projects off.
- Creating the repo from an AI session was blocked, because the session can only work in repos that already exist. Done through a browser instead.
- No 3D printer at home. Options: foam carving, a friend's printer, or the public library. Chose the library: anyone with a library card can repeat the build.
- Dropped the two-week timeline. Milestones in order, no deadlines, one short log entry a week.
- Project started. Goal: a cheap, honest loop from hull simulation to real water.
