
# Changelog

All notable changes to the Job Application Tracker API are documented here.

## [1.1.0] - 2026-12-31

### Added
- Introduced API versioning with `/api/v1/` and `/api/v2/` endpoints.
- Added V1 application listing endpoint.
- Added V2 application listing endpoint.
- Added `format=summary` query parameter in V2.
- Added application status summary with total counts.
### Deprecated
- Added `Deprecation: true` response header to V1 application endpoint.
### Improved
- Separated V1 and V2 application routes.
- Improved API response formats.
