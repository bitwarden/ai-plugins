# Changelog

All notable changes to the `bitwarden-code-authoring` plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1] - 2026-12-20

### Changed

- The "Prove each test can fail" habit asks for a stable detail, such as the status or error code, when an asserted error type covers several failures.

## [0.1.0] - 2026-12-14

### Added

- Initial release of the `bitwarden-code-authoring` plugin. A `SessionStart` hook injects sixteen code authoring habits into every session, so they are in view before any code is written.
