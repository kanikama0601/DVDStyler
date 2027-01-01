# How to Build DVDStyler

DVD Styler is a cross-platform application and can be difficult to build across toolchains.
This document is an index for platform-specific guides and in-progress platform stubs.

## GitHub Actions (Windows and macOS)

On the **Actions** tab, choose **Build Windows and macOS** and press **Run workflow**.
When all builds and their tests have passed, they are published under **Releases**:

- `DVDStyler-<version>-win64.zip`: portable Windows zip
- `DVDStyler-<version>-macos-x86_64.dmg`: for Intel Macs
- `DVDStyler-<version>-macos-arm64.dmg`: for Apple Silicon Macs

The version goes up by itself with each release: 3.3b7, 3.3b8, 3.3b9 and so on.
To start another series, such as 3.4, change the version in `configure.ac`.

Run on another branch than `master`, it only builds: the files are then under
**Artifacts** on the page of the run.

The macOS app is not notarized by Apple, so macOS blocks it the first time it is opened.
Allow it under *System Settings > Privacy & Security > Open Anyway*.

## macOS

For macOS you have two choices for dependency management: Homebrew or MacPorts.
Each has tradeoffs that are discussed in the platform-specific documents.

Currently the MacPorts setup is broken - only the Homebrew proces will yield a successful build.

[Homebrew build instructions](BUILD-MACOS-HOMEBREW.md)

[MacPorts build instructions](BUILD-MACOS-MACPORTS.md)

## Windows

[Windows build instructions](BUILD-WINDOWS.md)

## Linux

[Linux build instructions](BUILD-LINUX.md)
