# Publishing AROS Packages, and going back

For maintainers. How the publish workflow keeps the apkg 1.0 channels on the branch `channel` complete when something goes wrong, and how to return to an earlier catalogue or channel.

## What a publication run does with each package

After a merge, the workflow regenerates the arospkg 0.8 catalogue (`index-v3.json`, `index-v2.json`, `index.json`), then builds the channels from the same manifests with `tools/mkchannel.py` and `tools/publish_channel.py` of arospkg. A package that did not change is taken over from the branch as it is, without a download.

A package leaves a channel in two ways only: a newer build of it replaces it, or `aros-packages.toml` withdraws it. In every other case the entry published last stays, as long as its files in `<target>/upstream/` still describe exactly the signed archive.

| What happened | Channel | Run |
|---|---|---|
| The manifest and its archive are listed under `[[unsupported]]` in `aros-packages.toml` | not built; an earlier entry stays | warning |
| A catalogue rule keeps it out: a version apkg 1.0 cannot order and no `apkg_version` override, or a system package not yet in `system-packages.toml` | the earlier entry stays | warning |
| The author's server does not deliver the archive (three attempts) | the earlier entry stays | warning |
| The server delivers other bytes than the manifest names | nothing of them is used; the earlier entry stays if its parts are intact | error |
| `[[leave_out]]` names members of the manifest's archive | built without exactly those members; every other file keeps the author's bytes | note |
| Any other problem: an unreadable manifest, an archive that cannot be built or rebuilt, programs for another CPU or names apkg 1.0 cannot carry that are not left out, a `[[leave_out]]` path the archive does not hold | the earlier entry stays | error |
| A published package has no approved manifest any more and is not withdrawn | the entry stays | error |
| `[[withdrawn]]` names the package and target | the entry is removed | note |

Errors fail the step after the channels are published, so the run is red and its summary names them. Warnings are reported only. Each run's summary has a table with the number of packages per target before and after.

Nothing is pushed when a package would disappear from a channel without a withdrawal (for example because the entry to be kept has damaged parts), when a `current` would name a snapshot not signed with the channel key, or when an entry of a current snapshot has incomplete `upstream/` parts. The branch then stays as it was and the run fails.

When the author's file changed, apkg 1.0 checks the file it downloads against the SHA-256 the kept entry names and refuses other bytes, so nothing unreviewed is installed. The error says whether the server still delivers the archive the kept entry was built from. Ask the author to restore the file, or update the manifest to a new revision, or withdraw the entry.

## aros-packages.toml

```toml
[[unsupported]]
manifest = "potrace.x86_64.toml"
sha256 = "<the archive's SHA-256, as in the manifest>"
reason = "Potrace/mkbitmap is an i386 program in the x86_64 drawer; ..."

[[leave_out]]
manifest = "sploiner.i386.toml"
sha256 = "<the archive's SHA-256, as in the manifest>"
paths = ["sploiner/sploiner.amiga", "sploiner/sploiner.morphos"]
reason = "the AmigaOS m68k and MorphOS PowerPC builds beside the AROS program sploiner.aros"

[[withdrawn]]
id = "example"
target = "x86_64-aros-v11-native"
reason = "The author asked for it to be removed"
```

`[[leave_out]]` applies to one archive too. Use it when apkg 1.0 refuses a few members and the program works without them: a build for another CPU beside the AROS one, original Amiga files the port never runs, a name that is not printable ASCII. Each path is exact, from the archive's top; a drawer takes everything in it. A name that is not UTF-8 is read as Latin-1, the AROS character set, so the byte E0 is written `\u00e0` (or `à`) and a backslash in a name `\\`. apkg 1.0 carries printable ASCII names only, so such a member can be left out but not renamed. When the program needs the members, as an emulator needs the Amiga programs it runs, list the archive as unsupported instead. The reason says what is left out and what stays.

`[[leave_out]]` is an exception, not the goal. A later apkg is meant to carry such archives whole: files for another CPU that a program keeps but never runs as an AROS program, and names that are not ASCII. Until then, leave out as little as the program can do without.

`[[unsupported]]` applies to one archive: a new archive for the same manifest is tried again, and fails the run until it is listed again or the problem is gone. `[[withdrawn]]` removes the package from one target's channel and keeps its manifest from being built there while the line stays. To remove a package from the catalogue, delete or exclude its manifest and add the `[[withdrawn]]` lines in the same pull request. The check on pull requests verifies the file's format.

## Going back

The branch `channel` holds one commit, replaced at every publication. Each target keeps its last eight snapshots in `<target>/snapshots/<sha256>/`, with the `upstream/` parts their entries need. apkg 1.0 never accepts a lower sequence than one it has seen, so pointing `current` at an older snapshot does not help: going back means signing the earlier entries again under a new sequence.

### A bad change on main

Revert the commit on main and push the revert. Do not force-push main or `published`. The publish workflow then reviews the reverted manifests and regenerates the arospkg 0.8 catalogue. For the channels it finds the earlier builds in the kept snapshots and publishes them again without downloading anything, as long as they are among the last eight publications; older ones are built again from the authors' archives.

### A bad channel, at once

In Actions, run the publish workflow by hand with `restore_channel` set to `TARGET=SNAPSHOT`, for example `x86_64-aros-v11-native=6f0c...`, several separated by spaces. The snapshot is a directory name under `<target>/snapshots/` on the branch `channel`; its `channel.json` has the sequence and the entries. To list them:

```sh
git fetch origin channel
git ls-tree --name-only origin/channel x86_64-aros-v11-native/snapshots/
git show origin/channel:x86_64-aros-v11-native/current
```

The entries of that snapshot are signed again as the next sequence; a snapshot whose parts are damaged is refused. The next ordinary run builds the channels from the manifests again, so fix main as well, before the next merge.

### Review dates

A review that passes again for the same archive and metadata keeps its first date. If a run rewrote dates without any change, run the publish workflow by hand with `review_dates_from` set to the last published commit that still had the earlier dates (a commit of the branch `published`). Records that describe the same bytes, metadata and review suite get their date from there; nothing else changes.
