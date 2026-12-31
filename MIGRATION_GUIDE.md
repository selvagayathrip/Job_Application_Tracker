
# API Migration Guide: V1 to V2

## 1. Overview

The Job Application Tracker API supports V1 and V2 endpoints.

V1 is deprecated. New integrations should use V2.

## 2. Endpoint Changes

| Feature | V1 | V2 |
|---|---|---|
| List Applications | `/api/v1/applications/` | `/api/v2/applications/` |
| Response | List of applications | Structured JSON |
| Summary | Not available | `?format=summary` |

## 3. Authentication

Both versions use JWT Bearer Token authentication.

Include the access token in the Authorization header:

`Authorization: Bearer <access_token>`

## 4. V2 Normal Response

GET `/api/v2/applications/`

Returns application data, total count and total pages.

## 5. V2 Summary Response

GET `/api/v2/applications/?format=summary`

Returns total applications and counts grouped by status.

## 6. Deprecation Notice

V1 responses include:

`Deprecation: true`

New integrations are recommended to migrate to V2.

## 7. Migration Steps

1. Change the endpoint from `/api/v1/applications/` to `/api/v2/applications/`.
2. Continue using JWT authentication.
3. Update the client to handle the V2 JSON response structure.
4. Use `?format=summary` when a compact status summary is required.
