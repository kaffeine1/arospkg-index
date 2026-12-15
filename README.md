# arospkg-index

Package index for [arospkg](https://github.com/tomaszstaniak/arospkg), the AROS package manager.

This repository contains package manifests and the indexes generated from them. It doesn't host any software. Each archive is downloaded from where its author published it, usually [AROS Archives](https://archives.arosworld.org/) or a GitHub release.

The index lists 130 programs (2026-11-22). AROS Archives holds far more than that, and the index grows as packages are submitted. If you write or port AROS software, you can add yours.

## Submitting a package

You don't need to be part of this project, and your source code can stay private. Pack your program with `apkg-pack` (Python 3.11 or later, on macOS, Linux or Windows), upload the ZIP wherever you publish your releases, then run:

```sh
python3 apkg-pack.pyz submit <archive-url> --pr
```

This downloads the archive, measures its size and SHA-256 and opens a pull request here from your GitHub account. It needs Git and the GitHub CLI. If you don't use the GitHub CLI, `submit --index <clone of this repository> --dry-run` writes the same entry to a file, which you can attach to an issue.

The [authoring guide](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/authoring.md) explains how to install `apkg-pack` and describe a package.

If you already publish a ZIP, for example on AROS Archives or Aminet, keep it as it is. Write the manifest as a separate file, check the two together and submit them:

```sh
python3 apkg-pack.pyz check --manifest myapp.toml myapp.zip
python3 apkg-pack.pyz submit <archive-url> --manifest myapp.toml --dry-run
python3 apkg-pack.pyz submit <archive-url> --manifest myapp.toml --pr
```

[Publish an existing archive in AROS Packages](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/aros-packages.md) explains this, and system packages.

Pull requests are checked automatically. The CI downloads the archive, verifies its size and SHA-256, validates the manifest and the archive layout, and checks that the indexes can be regenerated. A maintainer reviews the submission before merging, and users see the package the next time they update their index.

We don't have to run your program before it is listed.

Corrections to existing packages are welcome too. If you find a broken URL, an incorrect dependency or a compatibility problem, open an issue or a pull request. So are reports that you installed and started a listed package, with the system and the date.

## Screenshots

A package can have up to six screenshots. They belong to the application, not to one build of it, and live here as `gallery/<id>/1.png`, `2.png` and so on, with an optional `captions.txt` whose line N is the caption of `N.png`. `submit` puts them in place:

```sh
python3 apkg-pack.pyz submit <archive-url> --pr --screenshot main.png --caption "The main window"
```

`--screenshot` needs an apkg-pack newer than 0.2.0. Until it is released, add the files to `gallery/<id>/` in a pull request by hand.

Repeat `--screenshot` and `--caption` for more; the screenshots you give replace the ones the application had. Each is a PNG of at most 1280 x 800 pixels and 512 KiB, showing the program running on AROS; a caption is plain ASCII of at most 120 characters, without `"` or `\`. The check on the pull request applies these rules.

Icons need nothing from you. When the icon of the program that `[launch]` names, or else the drawer icon, is a PNG icon, the catalogue takes it from the archive.

After a merge the pictures are scaled and published on the branch `media`, and `index-v3.json` names them.

## AROS Packages for apkg 0.9

apkg 0.9 reads signed channels instead of `index-v3.json`. The publish workflow makes them from the same manifests, one channel per target, under the name AROS Packages. Each archive is built into apkg 0.9's package format and signed by this repository: authors keep publishing ZIP files and never sign anything. The channel metadata is on the branch `channel`, with the trust policy and the channel ids in `policy.json` and `channels.json`.

No package archive is stored here. apkg 0.9 downloads the author's ZIP or LHA from the address in the manifest, as apkg 0.8 does, and builds the signed package from it with the small files in `<target>/upstream/` on the branch `channel`. If the author's file changes or disappears, that version cannot be installed until the manifest is updated.

`apkg_version` in `overrides/` gives apkg 0.9 a version it can order (dotted numbers, optionally `-rcN`, `-testN` or `-previewN`, then `-rN`) when the manifest's `version` is not one, for example `0.9.0-preview1` for `v0.9.0b1`. apkg 0.8 keeps showing `version`.

Applications are signed with a key that has no system permission, so apkg 0.9 never lets one write outside its own folder.

If a new archive cannot be downloaded or built, the channel keeps the version it already has. A version leaves the channel only when a newer one replaces it or a maintainer withdraws it in `aros-packages.toml`, which also lists the few manifests apkg 0.9 cannot carry as they are, with the reasons. [Publishing AROS Packages, and going back](docs/aros-packages-publication.md) explains this for maintainers.

## System packages

A manifest with `kind = "system"` installs files into the system itself, for example libraries or preferences, and only apkg 0.9 installs it. Such a package is signed with the system key, the only one with that permission. The check on the pull request prints every path it installs. A maintainer reads them and lists the exact archive, by its SHA-256, in `system-packages.toml`. Only then is it signed and published. A new version is reviewed again, and until then the channel keeps the previous one. System packages are not listed for apkg 0.8.

## The package description

`apkg-pack init` writes the description for you and asks for what it cannot read from the drawer. This is a complete one, for a Shell program:

```toml
id              = "fastfetch"
version         = "2.70.0"
revision        = 4
summary         = "System information in the Shell, with the AROS logo"
category        = "utility/misc"
license         = "MIT"
kind            = "app"
arch            = "aarch64"
abi             = "v1"
subdir          = "Fastfetch"
depends         = []
depends_checked = true

[[requires_system]]
type = "library"
id   = "stdc.library"

[launch]
executable = "fastfetch"
mode       = "shell"
```

`id`, `version`, `summary`, `kind`, `arch`, `abi` and `subdir` are always needed, and so is an answer about `depends` and `requires_system`, even when it is "none". `revision`, `category`, `license`, `icon`, `post_install_notes` and `[launch]` are optional. `submit` adds `url`, `size`, `sha256` and `status` when it measures the uploaded archive, and the result is the file in `manifests/`.

The [metadata reference](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/metadata.md#the-fields-at-a-glance) describes every field and its limits. An archive that is already public and has no description inside can be listed with a hand-written manifest; the [packaging guide](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/packaging.md#4-the-manifest) has a complete example.

## Architecture and ABI support

AROS has several incompatible binary targets:

| `arch` | `abi` | System | Builds listed |
|---|---|---|---|
| `x86_64` | `v11` | ABIv11 distributions | 130 |
| `x86_64` | `v1` | Mainline AROS | 18 |
| `aarch64` | `v1` | AROS on Raspberry Pi | 20 |
| `i386` | `v0` | 32-bit ABIv0 distributions | 41 |

Every manifest names its target, so the package manager can check it before installation. An ABIv11 binary won't work on ABIv1, even if the archive extracts correctly.

arospkg 0.7.8 is the last client built for i386. The i386 entries stay in the index.

## Repository structure

- `manifests/`: reviewed package manifests, one per package build.
- `overrides/`: maintainer corrections to package metadata, where needed.
- `runtime-tests/`: records of who installed and started which archive, on which system and when.
- `gallery/`: screenshots, in one drawer per application id.
- `system-packages.toml`: the system packages a maintainer has reviewed, each for one archive.
- `aros-packages.toml`: what the AROS Packages channels leave out on purpose, and withdrawn packages.
- `review/` and `history.json`: results of the automatic review and first publication dates, written by the publish workflow.
- `index-v3.json`: generated catalogue for apkg 0.6 and later.
- `index-v2.json` and `index.json`: generated catalogues for older clients.
- The branch `channel`: the generated AROS Packages channels for apkg 0.9.

The indexes are generated from the manifests. Don't edit them, `review/` or `history.json` manually.

## Package verification

Before a package is added, its archive is downloaded and inspected: contents, dependencies, file size and SHA-256. The client checks every download against the recorded size and hash and refuses a file that doesn't match.

Being listed doesn't mean a package has been run. Where someone has installed and started an archive, `runtime-tests/` says on which system and when.

Some packages need libraries that come with the system and not from another package. These are listed in `requires_system`; package dependencies use `depends`.

The details are in [docs/verification.md](docs/verification.md).
