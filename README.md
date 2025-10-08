# AXI-Lite v2.0.0

Multi-tenant CSV analytics API with AI integration support.

## Architecture

- **Storage:** Metadata in PostgreSQL + Files in GCS/local
- **Pre-computation:** Schema and stats calculated on upload
- **Integration:** REST API for AIDE-Lite microservice

## Key Changes from v0.3.0

- ❌ Removed: Dynamic table creation per dataset
- ✅ Added: JSONField for schema and stats
- ✅ Added: FileField for proper storage handling
- ✅ Added: Endpoints for AIDE integration

## Endpoints

### Upload
POST /api/v1/datasets/upload

### List
GET /api/v1/datasets/

### Schema (for AIDE)
GET /api/v1/datasets/{id}/schema

### Download (for AIDE)
GET /api/v1/datasets/{id}/download

## Version History

- v2.0.0: Architecture refactor (metadata + files)
- v0.3.0: Dynamic tables (deprecated)