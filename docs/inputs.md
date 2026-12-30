# image-builder input record

The starting point is the [Trisquel Ecne](https://trisquel.info/en/wiki/ecne)
12.0 amd64 live desktop, built on 7 April 2026. The detached ISO signature
dated 8 April verified under the installed Trisquel archive keyring. image-builder
pins the image, signature, GNU Linux-libre source archive and Debian source
descriptor in [sources.py](../image_builder/sources.py). Use a separately trusted
[Trisquel keyring](https://trisquel.info/en/wiki/verify-trisquel-download).
Never install a new key supplied alongside an image to make a check pass.

| Purpose | Signing fingerprint |
| --- | --- |
| Control ISO | `D24DDAC9226D5BA5E9F3BED3F5DAAAF74AD4C938` |
| Ecne archive | `60364C9869F92450421F0C22B138CA450C05112F` |
| Hurd worker archive | `5FFACC4B97F15BF3636639EBC6894E6BB25B9C99` |

The original archive resolution used the University of Waterloo Trisquel
mirror over HTTPS. Only Trisquel main was enabled. These are the signed
InRelease records used to review the pins.

| Suite | UTC | SHA-256 |
| --- | --- | --- |
| ecne | 2026-12-23 18:30:19 | `8a6e1b4ee6dd3a96e5ad935f4d8fae35177c2f313a5566a5dfade810935fc0bc` |
| ecne-updates | 2026-12-23 18:32:58 | `a81a9857cbb57f83967d4ebe3b28b3eb1031129e854cc78aebc9d5aab3b516c9` |
| ecne-security | 2026-12-24 11:05:24 | `5eca0a9dc8034817f47a8181aff6b5750526b0953ca93113515f8cf202176b7d` |

[ecne.lock](../image_builder/ecne.lock) records the K0 build dependencies (K),
live updates and additions (L), or both (KL). The initially installed set is
fixed by the signed control. The package name, exact binary version,
architecture, bytes, SHA-256, source package and source version are recorded
on each row. The [Guix set](../image_builder/guix.lock) adds 26 Ecne packages to the
updated desktop for separate installation tests. Two also appear among the
K0 dependencies. The [Hurd set](../image_builder/hurd.lock) holds 19 packages for
one foreign worker only. None are installed with dpkg in the GNU/Linux root.
Each lock was checked against signed indexes and the downloaded bytes.

image-builder uses [Trisquel makeiso](https://gitlab.trisquel.org/trisquel/makeiso)
at `c6713d52137a6d7570230761ff74eac44a45e9c0` and
[package helpers](https://gitlab.trisquel.org/trisquel/package-helpers) at
`03777ebfacb5aafbb0bb180718f153244a6bceec` as references. The matching
Trisquel Linux helper revision is `bde0b7eaa528396c51c7d7c28ee279877dfd6903`.
Use the authenticated Ecne source version `6.8.0-155.155trisquel39`.
Helper development ahead of the signed archive is not an upgrade source.
The kernel is Trisquel's distribution build with Linux-libre cleaning and
distribution patches. This differs from a pristine upstream source release.

We start from the verified upstream SquashFS and boot records. This lets
the small builder work without a privileged host chroot. The stock control
boot uses `6.8.0-107-generic`. The live update set replaces that ABI with
`6.8.0-155-generic` while keeping the supported kernel metapackages.

## Separate Hurd archive

The 30 December 2026 Debian Ports unstable and unreleased main indexes
authenticated only the narrow Hurd package set. The 2026.02.04 port keyring
package was verified through the Debian archive keyring from authenticated
Ecne and Debian's signed archive metadata. Its SHA-256 is pinned separately.
image-builder verifies the selected port signer, package files and a narrow file
allowlist. It never installs a Debian source, keyring or package on the host
or target. Keep the source and license notices for each shipped file.
The GNU Mach worker has no network adapter, repository, installer or updater.
A full package-managed Hurd environment is outside this test. The snapshot
of Hurd APT required an unavailable older OpenSSL ABI.

## Revalidation

Use current signed metadata for a new download. The package archive may
retire a version. Keep an authenticated offline cache or review an updated
set and repeat the boot, rollback and application tests. A lock records past
evidence. It cannot show that a version is still maintained or free of
security defects. The release process also needs the corresponding source
archives, build recipes, license review and a tested update route for each
component. Do not distribute a development cache as a release.
