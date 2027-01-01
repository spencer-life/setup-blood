# setup-blood

Build all 24 [Blood v0.0.28 applications](https://github.com/anomalyco/blood/tree/v0.0.28/apps)
and the compiler for Linux x86-64. The installer verifies the pinned archives,
tests the tools in a private staging directory and publishes a versioned prefix
under `~/.local/share/setup-blood/`. Existing executables and shell profiles stay intact.

| Profile | Commands on PATH |
| --- | --- |
| `tools` | Native Blood names only. Default for GitHub Actions. |
| `ready` | Native names and upstream shims for `rg` and `fd`. |
| `agent` | Upstream ready and preview shims plus local compatibility wrappers. Default for the CLI. |

## Prepare a Linux environment

Use Python 3.11+, Clang and LLD 19+, a glibc development toolchain and Vulkan.
The terminal test renders a real PNG. For a clean Ubuntu 24.04 image, provision
the following packages before running setup. Package installation needs admin access.
Run the installer itself as the agent user.

```sh
sudo apt-get update
sudo apt-get install -y clang-19 lld-19 build-essential python3 curl unzip \
  libwayland-dev libxcb1-dev libxcb-randr0-dev libxkbcommon-dev libfreetype-dev \
  libharfbuzz-dev libfontconfig-dev mesa-vulkan-drivers fonts-dejavu-core \
  ripgrep fd-find jq gawk bat fzf hyperfine sd
export PATH="/usr/lib/llvm-19/bin:$PATH"
```

Ubuntu calls the `fd` and `bat` executables `fdfind` and `batcat`. If needed, expose
those names as `fd` and `bat` in a user-owned PATH directory before setup. Install
`tokei` separately for its optional shim. Missing originals disable their wrappers.

From a reviewed checkout, run the following commands.

```sh
python3 -I scripts/setup_blood.py setup
python3 -I scripts/setup_blood.py env > "$HOME/.setup-blood-env"
. "$HOME/.setup-blood-env"
python3 -I scripts/setup_blood.py doctor
python3 -I scripts/setup_blood.py verify
```

The equivalent mise tasks are `blood:setup`, `blood:doctor` and `blood:verify`.
Use the same `--profile` with every CLI command. The program checks an existing
installation against its manifest before reuse. Build inputs and profile determine
the prefix. Changing which original programs are installed requires a fresh setup
in a clean prefix. Offline setup accepts `--archives DIRECTORY` containing files
named by the keys in [the lock file](scripts/blood-lock.json).

### Codex Cloud and Codespaces

In a trusted image install script or dev container creation hook, keep the existing
project setup. Install once and source the generated environment file in the
environment inherited by **noninteractive** agent commands. An export in the
install subprocess alone will disappear. Keep the reviewed checkout available
for diagnostics. Verify `command -v rg`, the doctor and the suite in a fresh task
before relying on it. Republish a tested Codex Cloud environment for new tasks.

### GitHub Actions

Use the action in a separate Linux job after the prerequisites above. Replace
`REVIEWED_COMMIT_SHA` with a full reviewed commit from this repository.

```yaml
- uses: spencer-life/setup-blood@REVIEWED_COMMIT_SHA
  with:
    profile: agent
- run: blood-tools status
```

The action writes to `GITHUB_PATH` and `GITHUB_ENV` for subsequent steps in the
same job. Keep baseline benchmarks, security scans and compatibility gates on the
originals. To remove the setup, drop the action or stop sourcing the environment
file and start a fresh shell. Older prefixes remain available for rollback.

## Routing and limits

The [upstream manager](https://github.com/anomalyco/blood/tree/v0.0.28/apps/blood-tools)
handles `rg`, `fd` and preview `du`, `jq` and `awk`. Preview output can differ,
particularly for disk usage. Use `BLOOD_SHIM_OFF=1` for exact upstream behavior.

[Local wrappers](scripts/compat.sh) route simple line selections, byte and
newline counts, basic sorting, regular-file diffs, plain file display, literal
stdin replacement and unranked filtering to Blood. They also support plain
`tokei` summaries, explicit-count `hyperfine` runs and interactive `ps aux`.
They decide before consuming input. They do not retry a failed command.
Use native tools directly for other tasks, including `bcsv`, `btoml`, `bmd`,
`bproto`, `bsqlite` on disposable databases, `bterm` and `blood-dev`.
Use trusted system checksums for security work. Search caching stays off.

## Contributing

Read [project instructions](AGENTS.md) and [development setup](docs/environments.md).
Run `mise run ci`, `mise run security`, and the installer smoke tests for changes to
the suite. The [workflow](.github/workflows/blood.yml) checks a cold install and reuse.
