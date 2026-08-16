# API

All protected endpoints require `Authorization: Bearer <token>`.

Auth:
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`

Documents:
- `POST /api/documents`
- `GET /api/documents`
- `GET /api/documents/{id}`
- `DELETE /api/documents/{id}`

Conversations:
- `POST /api/conversations`
- `GET /api/conversations`
- `GET /api/conversations/{id}`
- `DELETE /api/conversations/{id}`

Messages:
- `POST /api/conversations/{id}/messages`
- `GET /api/conversations/{id}/messages`

Health:
- `GET /health`

