# Test your package before you submit it

You can try the whole way of your package on your own machines first: the
manifest, the checks this repository runs on a pull request, the signed
channel that apkg 1.0 reads, and the installation and update on AROS.
Nothing is sent to this repository, and nothing needs an account here.

The steps below use only published tools. They are the same steps the
catalogue runs, with your own copy of the catalogue and your own keys in
place of ours.

## What you need

- Linux with Python 3.11 or later, git, make, a C compiler and zlib (on
  Debian or Ubuntu: `apt install python3 git build-essential zlib1g-dev`).
  The channel tools do not work on macOS: the package builder refuses the
  extended attributes macOS adds to files.
- [apkg-pack 0.3.0-rc2](https://github.com/tomaszstaniak/arospkg/releases/tag/apkg-pack-v0.3.0-rc2),
  the author's tool (`apkg-pack-0.3.0-rc2.pyz`, checksums in `SHA256SUMS`).
- The catalogue's tools at the commit the catalogue uses: the file
  `.github/workflows/check.yml` of this repository names it as `TOOLS_REF`.
- The apkg engine the catalogue signs with, to sign a channel on Linux:
  `.github/workflows/publish.yml` of this repository names its repository
  as `ENGINE_REPO` and its commit as `ENGINE_REF`. When `ENGINE_REPO` is
  `tomaszstaniak/arospkg`, the engine is the drawer `engine/` of that
  checkout: use it wherever `engine` appears below.
- A place that serves files over HTTPS, or a drawer the test machine can
  read (a CD image or a shared disk is enough for a first test).
- A test machine with AROS x86_64 ABIv1 and apkg 1.0 on it: an AROS
  Snapshot that comes with apkg set up, or a mainline nightly with the
  [apkg 1.0 standalone archive](https://github.com/tomaszstaniak/arospkg#downloads)
  installed. `apkg --version` says `apkg 1.0.0`. The `C:apkg` of the
  snapshots up to 20261213 is an earlier engine; do not use it for these
  tests.

## 1. The tools

```sh
git clone https://github.com/tomaszstaniak/arospkg
git -C arospkg checkout <TOOLS_REF>
git clone https://github.com/<ENGINE_REPO> engine
git -C engine checkout <ENGINE_REF>
make -C engine build/apkg
```

## 2. Your own copy of the catalogue

```sh
git clone https://github.com/tomaszstaniak/arospkg-index myindex
git -C myindex checkout -b my-test
```

## 3. The manifest, checked and submitted to your copy

```sh
python3 apkg-pack-0.3.0-rc2.pyz init myapp.zip
python3 apkg-pack-0.3.0-rc2.pyz check --manifest myapp.arospkg.toml myapp.zip
python3 apkg-pack-0.3.0-rc2.pyz submit https://example.org/myapp.zip --manifest myapp.arospkg.toml --index myindex
```

`init` reads the archive you already publish, asks for what it cannot
read from it and writes `myapp.arospkg.toml`. `submit` downloads the archive from its address, measures it
and writes `myindex/manifests/<id>.<arch>.<abi>.toml`. Without `--pr`
nothing leaves your machine.

Then run the check a pull request gets. It compares commits, so commit
first:

```sh
git -C myindex add manifests
git -C myindex commit -m "myapp"
python3 arospkg/tools/ci_check_index.py myindex --base origin/main
```

It ends with "all checks pass" and status 0, or lists each problem.

### A system package

A manifest with `kind = "system"` fails this check until it is reviewed:
the message says the archive must be listed in `system-packages.toml`.
That is expected. Read the paths it installs
(`apkg-pack check --manifest ... --list`), then list the archive as a
reviewer would:

```toml
[[package]]
id = "mysystemtool"
arch = "x86_64"
abi = "v1"
sha256 = "<the SHA-256 that submit recorded in the manifest>"
```

Commit and run the check again.

## 4. Keys and a signed channel

```sh
bash arospkg/tools/make-channel-keys.sh engine mykeys > /dev/null
python3 arospkg/tools/mkchannel.py --index myindex --engine-source engine --keys mykeys \
    --out mychannels --only myapp
```

`mykeys/` holds private keys: keep it on your machine and never publish
it. `make-channel-keys.sh` also prints them as one string, hence
`> /dev/null`. `mkchannel.py` downloads your archive, turns it into a
signed package and writes the channel; `--only` leaves the rest of the
catalogue out. The channel does not hold your archive: apkg on AROS
downloads it from your address and checks its SHA-256.

Publish from `mychannels/` the drawer of your target
(`x86_64-aros-v1-native/`), `policy.json` and `channels.json`, and nothing
else. The id of your channel:

```sh
python3 -c "import json;print(json.load(open('mychannels/channels.json'))['channels']['x86_64-aros-v1-native'])"
```

## 5. On AROS: an application

An application goes into an applications root and can be installed into
the running system. Use a root of its own for the test, so the
applications you already have are not touched:

```text
apkg init SYS:TestApps x86_64-aros-v1-native policy.json --yes
apkg source-add SYS:TestApps "My test" https://example.org/mychannels/x86_64-aros-v1-native <channel id> --yes
apkg source-install SYS:TestApps myapp --yes
apkg verify SYS:TestApps myapp --strict
```

`policy.json` is the one from `mychannels/`. To try an update, raise
`revision` (or the version) in your manifest, publish the new archive at a
new address, repeat steps 3 and 4 with the same `mykeys/` and
`mychannels/`, and on AROS:

```text
apkg source-refresh SYS:TestApps
apkg source-install SYS:TestApps myapp --yes
```

## 6. On AROS: a system package

apkg installs a system package only into a system that is not running:
start the machine from a boot ISO, with the installed disk beside it
(`AROS:` below). First, on the running system, copy your package from the
channel to the disk; apkg downloads your archive while doing it:

```text
apkg init RAM:mirror-root x86_64-aros-v1-native policy.json --yes
apkg channel-mirror RAM:mirror-root https://example.org/mychannels/x86_64-aros-v1-native <channel id> mysystemtool SYS:mysystemtool-mirror
Copy apkg SYS:apkg-test
Copy policy.json SYS:policy-test.json
```

Then, started from the ISO:

```text
AROS:apkg-test channel-update AROS: AROS:mysystemtool-mirror <channel id> mysystemtool --policy AROS:policy-test.json --target x86_64-aros-v1-native --yes
AROS:apkg-test verify AROS: mysystemtool --strict
```

`--target` sets the trust policy only on a disk apkg does not manage yet,
such as a fresh installation of a snapshot up to 20261213. A system that
already has its own policy (a distribution, or a snapshot that comes with
apkg set up) keeps it, and refuses a package its policy does not trust:
test on a fresh installation instead of replacing that policy.

## 7. Submit

When it works, submit to the public catalogue with
`submit ... --pr`, as the [README](../README.md#submitting-a-package)
describes. Keep `mykeys/`, `mychannels/` and `myindex/` to yourself; the
catalogue signs with its own keys after its review.
