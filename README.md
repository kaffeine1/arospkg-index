# arospkg-index

The catalogue of AROS Packages: one manifest per package build, and the catalogue files generated from them. apkg and PkgManager read it to find out which programs exist, for which systems, and where to download them.

This page is for application authors who want their program in AROS Packages, and for anyone who wants to know what the catalogue holds. To install programs, use [apkg 1.0 or arospkg 0.8.8](https://github.com/tomaszstaniak/arospkg#downloads).

## Which guide do I need?

| I want to | Guide |
|---|---|
| install programs on my AROS | [Install apkg](https://github.com/tomaszstaniak/arospkg#install) |
| add apkg to an AROS I build myself | [Add apkg to an existing AROS build](https://github.com/tomaszstaniak/arospkg/blob/main/docs/add-apkg-to-your-aros.md) |
| make a distribution from a snapshot | [Build a distribution](https://github.com/tomaszstaniak/aros-snapshots/blob/main/kit/README.md#quick-start) |
| ship updates of my distribution | [Publish an update](https://github.com/tomaszstaniak/aros-snapshots/blob/main/docs/publish-an-update.md) |
| get my program into AROS Packages | [Publish an application](#submitting-a-package) |
| run my own package repository | [Create a repository](docs/create-a-repository.md) |

## Two catalogues from the same manifests

After every merge, the publish workflow makes two catalogues from the manifests in `manifests/`:

- **For apkg 1.0** (AROS x86_64 ABIv1: mainline AROS and the AROS Snapshots): the signed AROS Packages channels on the branch [`channel`](https://github.com/tomaszstaniak/arospkg-index/tree/channel), one channel per AROS target, served at `https://apkg.cc/packages/<target>`.
- **For arospkg 0.8.x** (0.8.8, for ABIv11 distributions and the other targets it supports): `index-v3.json` on this branch, `main`. `index-v2.json` and `index.json` are reduced copies for older clients. They keep being published.

A package author submits one manifest and does not have to choose between them. The differences:

| | arospkg 0.8.x | apkg 1.0 |
|---|---|---|
| Reads | `index-v3.json` on `main` | the channel for its target on the branch `channel` |
| Integrity | size and SHA-256 of every archive | the same, plus a signed channel and signed packages |
| Applications | yes | yes |
| System packages (`kind = "system"`) | not listed | yes, after a separate review |

## Where the archives come from

No program is stored here. Each manifest names the address where the archive was published, such as [AROS Archives](https://archives.arosworld.org/) or the author's own release page, and records its size and SHA-256. The client downloads the archive from there and refuses a file that does not match both.

The archives therefore live on many servers, each run by whoever published the program. If a file changes or disappears at its address, that version cannot be installed until the manifest is updated with a new revision or a new address.

apkg 1.0 also downloads the author's ZIP or LHA file from that address. It turns it into its own signed package with a few small files kept on the branch `channel`, and checks the result against the signed channel entry before installing anything. Authors keep publishing ordinary archives and never sign anything themselves.

## Submitting a package

You don't need to be part of this project, and your source code can stay private. You publish the archive wherever you already do, write a short manifest that describes it, and submit the manifest here.

The tool for this is `apkg-pack`. Use the pre-release [apkg-pack 0.3.0-rc2](https://github.com/tomaszstaniak/arospkg/releases/tag/apkg-pack-v0.3.0-rc2): download `apkg-pack-0.3.0-rc2.pyz` and `SHA256SUMS` from that page, together with `example-app.toml` (an application) and `example-system.toml` (a system package) to start from. It needs Python 3.11 or later on macOS, Linux or Windows. `submit --dry-run` also needs Git, and `submit --pr` needs Git and the GitHub CLI (`gh`). The older stable apkg-pack 0.2.0 has neither `--manifest` nor `--screenshot`.

If you already publish a ZIP or LHA file, for example on AROS Archives or Aminet, keep it as it is and write the manifest as a separate file. Check the two together, preview the submission, then submit:

```sh
python3 apkg-pack-0.3.0-rc2.pyz check --manifest myapp.toml myapp.zip
python3 apkg-pack-0.3.0-rc2.pyz submit <archive-url> --manifest myapp.toml --dry-run
python3 apkg-pack-0.3.0-rc2.pyz submit <archive-url> --manifest myapp.toml --pr
```

`check` works offline and lists every problem with its fix. `submit` downloads the archive from its address and measures its size and SHA-256. With `--dry-run` it shows the catalogue entry and the pull request it would open, and writes and sends nothing. With `--pr` it opens that pull request from your GitHub account, through a fork if needed. If you don't use the GitHub CLI, open an issue in this repository and attach the output of `--dry-run`.

An archive made with `apkg-pack build` carries its manifest inside, and `submit` needs no `--manifest` for it.

Before you submit, you can try the whole way on your own machines, with your own copy of the catalogue, your own keys and a test machine: [Test your package before you submit it](docs/test-your-package.md).

[Publish an existing archive in AROS Packages](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/aros-packages.md) explains these steps and system packages in more detail. The [authoring guide](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/authoring.md) covers building a new package from a drawer.

### What happens to a pull request

Pull requests are checked automatically. The check downloads each changed archive, verifies its size and SHA-256, validates the manifest and the archive layout, and generates the catalogue files as a trial. A maintainer then reviews the submission. The merge is the approval: the apkg 1.0 channels and the catalogue for arospkg 0.8.x are published from it, and users see the package the next time they update.

Nobody has to run your program before it is listed. Reports that you installed and started a listed package, with the system and the date, are welcome, and so are corrections: a broken URL, a wrong dependency or a compatibility problem can be reported in an issue or fixed in a pull request.

## The manifest

`apkg-pack init` writes a manifest for a drawer and asks for what it cannot read from it. This is `example-app.toml` from the apkg-pack release, for an application in its own drawer:

```toml
# Archive layout: MyApp/MyApp and MyApp.info at the top level.
id              = "myapp"
version         = "1.2"
revision        = 1
summary         = "Display a short welcome message"
category        = "utility/misc"
# license       = "MIT"  # Set this to your project license if known.
kind            = "app"
arch            = "x86_64"
abi             = "v1"
subdir          = "MyApp"
icon            = "MyApp.info"
depends         = []
depends_checked = true
```

`license` is optional. Give it when you know it: people see it before they install, and distributions use it to decide what they may put on an installation image. Other optional fields include `requires_system` for what the system must already provide (a library, for example), `[launch]` for how the program starts, and `post_install_notes` for notes shown after installation.

Do not write `url`, `size`, `sha256` or `status`: `submit` fills them in from the uploaded archive, and the result is the file in `manifests/`. `apkg-pack check` tells you if anything else is missing.

The [metadata reference](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/metadata.md#the-fields-at-a-glance) describes every field and its limits, and the [packaging guide](https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/packaging.md#4-the-manifest) has a longer example.

## Screenshots

A package can have up to six screenshots. They belong to the application, not to one build of it, and live here as `gallery/<id>/1.png`, `2.png` and so on, with an optional `captions.txt` whose line N is the caption of `N.png`. `submit` in apkg-pack 0.3.0-rc2 puts them in place:

```sh
python3 apkg-pack-0.3.0-rc2.pyz submit <archive-url> --manifest myapp.toml --pr --screenshot main.png --caption "The main window" --screenshot prefs.png --caption "Settings"
```

Repeat `--screenshot` for each picture, in the order they are shown, and `--caption` for each caption, in the same order. The screenshots you give replace the ones the application already had. Each is a PNG of at most 1280 x 800 pixels and 512 KiB, showing the program running on AROS. A caption is plain ASCII of at most 120 characters, without `"` or `\`. `submit` and the check on the pull request apply the same rules. With an older apkg-pack, add the files to `gallery/<id>/` in a pull request by hand.

Icons need nothing from you. When the icon of the program that `[launch]` names, or else the drawer icon, is a PNG icon, the catalogue takes it from the archive.

After a merge the pictures are scaled and published on the branch `media`, and `index-v3.json` names them.

## System packages

A manifest with `kind = "system"` installs files into the system itself, for example commands, libraries or preferences, instead of a drawer of its own. `example-system.toml` in the apkg-pack release is a complete example. Only apkg 1.0 installs such a package. The catalogue for arospkg 0.8.x leaves it out, because those clients would unpack it into a drawer.

System packages are reviewed separately from applications, archive by archive:

1. The check on the pull request lists every path the package installs, and fails while the archive is not yet listed in `system-packages.toml`.
2. A maintainer reads every path and the configuration files the package keeps, then adds the archive to `system-packages.toml` with its exact SHA-256.
3. Only then does the publish workflow sign it with the system key, the only key with permission to write into the system. Applications are signed with a key that has no such permission, so apkg 1.0 never lets an application write outside its own drawer.

A new archive, including a new revision of the same version, is reviewed and listed again. Until then the channel keeps the previous one.

## Architecture and ABI

AROS has several incompatible binary targets. Every manifest names its target, and the package manager checks it before installation: an ABIv11 binary won't work on ABIv1, even if the archive extracts correctly.

| `arch` | `abi` | System |
|---|---|---|
| `x86_64` | `v11` | ABIv11 distributions |
| `x86_64` | `v1` | Mainline AROS x86_64 |
| `aarch64` | `v1` | AROS on Raspberry Pi |
| `i386` | `v0` | 32-bit ABIv0 distributions |

arospkg 0.7.8 is the last client built for i386. The i386 entries stay in the catalogue.

## Repository layout

- `manifests/`: reviewed package manifests, one per package build.
- `overrides/`: maintainer corrections to package metadata, where needed.
- `runtime-tests/`: records of who installed and started which archive, on which system and when.
- `gallery/`: screenshots, in one drawer per application id.
- `system-packages.toml`: the system packages a maintainer has reviewed, each for one archive.
- `aros-packages.toml`: what the apkg 1.0 channels leave out on purpose, and withdrawn packages.
- `review/` and `history.json`: results of the automatic review and first publication dates, written by the publish workflow.
- `index-v3.json`: the catalogue for arospkg 0.6 and later, including 0.8.x.
- `index-v2.json` and `index.json`: catalogues for older clients.
- `docs/`: how entries are verified, and how maintainers publish and roll back the channels.
- `tests/`: a check that the commands and links in this README still match apkg-pack and this repository.
- The branch `channel`: the signed AROS Packages channels for apkg 1.0.
- The branch `media`: scaled icons and screenshots.

The catalogue files, `review/` and `history.json` are generated. Don't edit them by hand.

## Verification

Before a package is listed, its archive is downloaded and inspected: contents, dependencies, file size and SHA-256. The client checks every download against the recorded size and hash and refuses a file that doesn't match.

Being listed doesn't mean a package has been run. Where someone has installed and started an archive, `runtime-tests/` says on which system and when.

Some packages need libraries that come with the system and not from another package. These are listed in `requires_system`; package dependencies use `depends`.

The details are in [docs/verification.md](docs/verification.md). For maintainers: [Publishing AROS Packages, and going back](docs/aros-packages-publication.md).
