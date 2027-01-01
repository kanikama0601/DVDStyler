# How to Build DVDStyler

DVD Styler is a cross-platform application and can be difficult to build across toolchains.
This document is an index for platform-specific guides and in-progress platform stubs.

## GitHub Actions (Windows and macOS)

On the **Actions** tab, choose **Build Windows and macOS** and press **Run workflow**.
The finished files are under **Artifacts** on the page of the run:

- `windows-x64`: portable Windows zip
- `macos-x86_64`: `.dmg` for Intel Macs
- `macos-arm64`: `.dmg` for Apple Silicon Macs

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
