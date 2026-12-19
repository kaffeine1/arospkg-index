# Create a repository

Your own signed repository of AROS programs for apkg 1.0, built with the
same tools as AROS Packages: you write one manifest per program, the tools
download each archive from its address and sign a channel with your keys.
You publish the channel on any HTTPS server. Users add it next to AROS
Packages.

You do not need our snapshots or the Distribution Kit for this. If you
build a distribution with the kit, its `[repository]` section can make a
repository for you instead
([kit guide](https://github.com/tomaszstaniak/aros-snapshots/blob/main/kit/README.md)).

## Quick start

**You need** Python 3.11 or later, git, make, a C compiler and zlib, and
an HTTPS server for the result. The commands below were run on Linux and
macOS.

**Download**
[apkg-pack-0.3.0-rc2.pyz](https://github.com/tomaszstaniak/arospkg/releases/download/apkg-pack-v0.3.0-rc2/apkg-pack-0.3.0-rc2.pyz),
the tool that writes manifests. Your programs are ZIP or LHA files at
HTTPS addresses, here `https://example.org/myapp.zip`.

**Do**

```sh
git clone https://github.com/tomaszstaniak/arospkg
make -C arospkg/engine build/apkg
mkdir -p myrepo/manifests
python3 apkg-pack-0.3.0-rc2.pyz init myapp.zip
python3 apkg-pack-0.3.0-rc2.pyz submit https://example.org/myapp.zip --manifest myapp.arospkg.toml --index myrepo
bash arospkg/tools/make-channel-keys.sh arospkg/engine mykeys > /dev/null
python3 arospkg/tools/mkchannel.py --index myrepo --engine-source arospkg/engine \
    --keys mykeys --out mychannels
```

`init` asks for what it cannot read from the archive. `submit --index`
downloads the archive, measures it and writes its manifest into
`myrepo/manifests/`; nothing is sent anywhere. For a first try you can
copy any manifest of [`manifests/`](../manifests) there instead.
`mykeys/` holds your private keys: keep it, back it up and never publish
it. To add a program or a new version later, run `submit --index` for it
and `mkchannel.py` again with the same `mykeys/` and `mychannels/`.

**Publish** from `mychannels/` the drawer `x86_64-aros-v1-native/` and
`policy-apps.json`, for example at
`https://example.org/myrepo/`. Upload the files first and the file
`current` last. Your channel id is

```sh
python3 -c "import json;print(json.load(open('mychannels/channels.json'))['channels']['x86_64-aros-v1-native'])"
```

**Check** that `https://example.org/myrepo/x86_64-aros-v1-native/current`
can be downloaded.

## Add it next to AROS Packages

`SYS:Packages`, as apkg 1.0's Install sets it up, trusts only AROS
Packages. apkg refuses a channel it does not trust (status 12), so first
give `SYS:Packages` a trust policy that names both. On your computer, in
the drawer with `mychannels/`:

```sh
curl -L -o aros-packages.json https://apkg.cc/packages/policy-apps.json
python3 - aros-packages.json mychannels/policy-apps.json > policy-both.json <<'PY'
import json, sys
merged = json.load(open(sys.argv[1]))
for f in sys.argv[2:]:
    for kind in ('authorities', 'channels'):
        have = {e['id'] for e in merged['body'][kind]}
        merged['body'][kind] += [e for e in json.load(open(f))['body'][kind] if e['id'] not in have]
for kind in ('authorities', 'channels'):
    merged['body'][kind].sort(key=lambda e: e['id'])
sys.stdout.write(json.dumps(merged, sort_keys=True, separators=(',', ':')))
PY
```

Copy `policy-both.json` to AROS, for example to `RAM:`, and in a Shell:

```text
apkg policy SYS:Packages RAM:policy-both.json
```

It lists the keys it will trust and prints the command to confirm, with
`--confirm` and a long number. Type that command. Then:

```text
apkg source-add SYS:Packages "My repository" https://example.org/myrepo/x86_64-aros-v1-native <channel id> --yes
apkg source-list SYS:Packages
```

Both sources are listed. Your programs appear in PkgManager after
**Refresh**. Once the policy is changed, `apkg rollback` cannot go back to
changes made before it.

A distribution built with the kit gets this policy at build time: list
your repository in `distribution.toml` and nothing has to be typed on the
installed systems.

## More

- [Test your package before you submit it](test-your-package.md): the
  same tools, step by step, with the checks AROS Packages runs and a
  system package.
- [Publishing in AROS Packages](aros-packages-publication.md): how the
  public catalogue is built.
