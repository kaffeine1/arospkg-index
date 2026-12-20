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

**Download** nothing beyond the arospkg sources below: they hold
apkg-pack, the tool that writes manifests, and the channel tools. Your
programs are ZIP or LHA files at HTTPS addresses, here
`https://example.org/myapp.zip`.

**Do**

```sh
git clone https://github.com/tomaszstaniak/arospkg
make -C arospkg/engine build/apkg
mkdir -p myrepo/manifests
python3 arospkg/tools/apkg-pack init myapp.zip
python3 arospkg/tools/apkg-pack submit https://example.org/myapp.zip --manifest myapp.arospkg.toml --index myrepo
bash arospkg/tools/make-channel-keys.sh arospkg/engine mykeys > /dev/null
curl -L -o aros-packages.json https://apkg.cc/packages/policy-apps.json
python3 arospkg/tools/mkchannel.py --index myrepo --engine-source arospkg/engine \
    --keys mykeys --out mychannels --also-trust aros-packages.json \
    --name "My repository" --publisher "Your name"
```

`init` asks for what it cannot read from the archive. `submit --index`
downloads the archive, measures it and writes its manifest into
`myrepo/manifests/`; nothing is sent anywhere. For a first try you can
copy any manifest of [`manifests/`](../manifests) there instead.
`mykeys/` holds your private keys: keep it, back it up and never publish
it. To add a program or a new version later, run `submit --index` for it
and `mkchannel.py` again with the same `mykeys/` and `mychannels/`.
`--name` is the name users see for your repository (default "AROS
Packages") and `--publisher` says who publishes it; both go into
`mychannels/channels.json`.

**Publish** from `mychannels/` the drawer `x86_64-aros-v1-native/`,
`policy-apps.json` and `channels.json`, for example at
`https://example.org/myrepo/`. Upload the files first and the file
`current` last. With `channels.json` published, users add your repository
by the address `https://example.org/myrepo` alone.

**Check** that `https://example.org/myrepo/x86_64-aros-v1-native/current`
can be downloaded.

## Add it next to AROS Packages

`SYS:Packages`, as apkg 1.0's Install sets it up, trusts only AROS
Packages. apkg refuses a channel it does not trust (status 12), so first
give `SYS:Packages` the trust policy that names both:
`mychannels/policy-combined.json`, which `mkchannel.py --also-trust`
wrote.

Copy `policy-combined.json` to AROS, for example to `RAM:`, and in a Shell:

```text
apkg policy SYS:Packages RAM:policy-combined.json
```

It lists the keys it will trust and prints the command to confirm, with
`--confirm` and a long number. Type that command. Then add the repository
by its address:

```text
apkg source-add SYS:Packages https://example.org/myrepo --yes
apkg source-list SYS:Packages
```

Both sources are listed. Your programs appear in PkgManager after
**Refresh**. apkg reads `channels.json` at that address and adds the channel for this
system under the repository's own name. `apkg source-discover SYS:Packages
https://example.org/myrepo` shows what the address offers without
changing anything. In PkgManager, **Settings > Preferences > Add...**
takes the same address and shows the repository's name, publisher,
platform, address and channel id before **Add Source**. Adding a source
never grants trust: without the policy step, apkg refuses the repository
with status 12 and nothing changes.

The older form, with a name of your own choice and the channel id from
`mychannels/channels.json`, still works:
`apkg source-add SYS:Packages "My repository" https://example.org/myrepo/x86_64-aros-v1-native <channel id> --yes`.

Once the policy is changed, `apkg rollback` cannot go back to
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
