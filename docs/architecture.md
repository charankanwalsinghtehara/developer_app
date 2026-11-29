# DevSphere architecture

## System architecture

DevSphere starts as a **modular monolith**. This keeps domain transactions and
authorization straightforward while allowing independently deployable worker
processes and future service extraction if measured scale requires it.

```text
Browser (React / TypeScript / Vite)
        | HTTPS, versioned JSON API
        v
FastAPI application
  API routers -> services -> repositories -> SQLAlchemy async session
        |                                  |
        |                                  v
        |                             PostgreSQL
        |
        +-> Redis (rate limits, cache, Celery broker/result backend)
                    |
                    v
              Celery workers
                    |
                    +-> email, GitHub sync, analytics, notifications

GitHub OAuth/API <-> backend integration adapter
File uploads     <-> validated object-storage adapter (local in dev)
```

### Boundaries and operational decisions

- `api/v1` handles HTTP concerns, request/response validation, and dependency
  injection. It delegates business rules to domain services.
- Services coordinate authorization and transactions. Repositories own
  persistence queries; ORM models do not serve as public API schemas.
- PostgreSQL is the source of truth. Redis is disposable and must not be the
  only store of user-visible records.
- Celery tasks are idempotent and receive identifiers rather than serialized
  ORM objects. Retries are bounded and failures are observable.
- GitHub credentials and reset/verification tokens are never returned by API
  responses. OAuth state is short lived, and access tokens are encrypted at
  rest using deployment-provided key material.
- Upload metadata is stored in PostgreSQL; bytes use an object-storage
  interface. Uploads are size/type checked and are not executable content.
- API errors have a stable response shape and request correlation ID. Secrets
  and tokens are excluded from logs.
- Production observability will include structured logs, readiness/liveness,
  request metrics, and worker failure reporting.

## Complete folder structure

```text
.
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml
│   │   └── feature_request.yml
│   ├── workflows/ci.yml
│   └── pull_request_template.md
├── backend/
│   ├── alembic/                 # Versioned schema migrations
│   ├── app/
│   │   ├── api/v1/              # HTTP routers and API dependencies
│   │   ├── core/                # Settings, security, logging, errors
│   │   ├── integrations/        # GitHub and email adapters
│   │   ├── middleware/          # Request IDs, rate limiting, audit context
│   │   ├── models/              # SQLAlchemy entities
│   │   ├── repositories/        # Persistence/query boundary
│   │   ├── schemas/             # Pydantic request/response types
│   │   ├── services/            # Domain use cases and transaction logic
│   │   ├── tasks/               # Celery application and task modules
│   │   ├── utils/               # Shared domain-neutral helpers
│   │   └── main.py              # FastAPI application factory
│   ├── tests/                   # Unit, API, and persistence tests
│   ├── Dockerfile
│   └── pyproject.toml
├── docs/
│   └── architecture.md
├── frontend/
│   ├── src/
│   │   ├── app/                 # Router and application providers
│   │   ├── components/          # Shared UI
│   │   ├── features/            # Domain-oriented pages and API hooks
│   │   ├── lib/                 # API client and shared utilities
│   │   └── styles/
│   ├── public/
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## Database schema

PostgreSQL uses UUID primary keys, UTC timestamps, foreign keys, explicit
uniqueness constraints, and indexes on tenant/ownership and common filter
columns. Mutable entities carry `created_at` and `updated_at`; append-only
activity/audit records carry `created_at`. Soft deletion is limited to
user-facing records where restoring data is meaningful.

| Entity | Important fields and relationships |
| --- | --- |
| `users` | `id`, normalized unique `email`, `password_hash`, `is_active`, `is_verified`, `created_at`, `updated_at`; owns profile, memberships, notifications, and authentication tokens |
| `profiles` | `user_id` PK/FK, display name, avatar file reference, bio, timezone; one-to-one with user |
| `roles` | `id`, unique `name`, description, system-managed flag |
| `permissions` | `id`, unique `key`, description |
| `role_permissions` | `(role_id, permission_id)` PK; many-to-many role grants |
| `user_roles` | `(user_id, role_id)` PK; global roles only, separate from project/team membership roles |
| `projects` | `id`, `owner_id`, name, slug, description, visibility, timestamps, `archived_at`; unique `(owner_id, slug)` |
| `project_members` | `project_id`, `user_id`, project role, `joined_at`; unique `(project_id, user_id)` |
| `tasks` | `id`, `project_id`, `created_by_id`, optional `assignee_id`, title, description, status, priority, position, `due_at`, timestamps; indexes `(project_id, status, position)` and `(assignee_id, due_at)` |
| `task_comments` | `id`, `task_id`, `author_id`, body, timestamps; indexed by `(task_id, created_at)` |
| `files` | `id`, `owner_id`, storage key, original filename, media type, byte size, checksum, created timestamp; unique storage key |
| `task_attachments` | `id`, `task_id`, `file_id`, `added_by_id`, created timestamp; unique `(task_id, file_id)` |
| `teams` | `id`, `owner_id`, name, unique slug, timestamps |
| `team_members` | `team_id`, `user_id`, team role, `joined_at`; unique `(team_id, user_id)` |
| `invitations` | `id`, inviter, target email, optional team/project, role, hashed token, expiry, accepted/revoked timestamps; indexed by token hash and pending email/scope |
| `github_accounts` | `id`, `user_id`, GitHub user ID/login, encrypted access token, granted scopes, sync timestamps; unique `(user_id, github_user_id)` |
| `repositories` | `id`, `github_account_id`, GitHub repository ID, owner/name, privacy, default branch, language, stars, forks, synced timestamp; unique `(github_account_id, github_repo_id)` |
| `commit_activities` | `id`, `repository_id`, GitHub commit SHA, author identity, message summary, committed timestamp, URL; unique `(repository_id, sha)` and indexed by `(repository_id, committed_at)` |
| `pull_requests` | `id`, `repository_id`, GitHub PR ID/number, title, state, author identity, created/updated/merged timestamps, URL; unique `(repository_id, github_pr_id)` |
| `notifications` | `id`, `user_id`, type, JSON payload, read timestamp, created timestamp; indexed by `(user_id, read_at, created_at)` |
| `audit_logs` | `id`, optional actor, action, resource type/id, request ID, redacted JSON metadata, created timestamp; append-only and indexed by `(actor_id, created_at)` and `(resource_type, resource_id)` |
| `password_reset_tokens` | `id`, `user_id`, unique token hash, expiry, consumed timestamp, created timestamp |
| `email_verification_tokens` | `id`, `user_id`, unique token hash, expiry, consumed timestamp, created timestamp |

Authorization checks combine global permissions with scoped project/team
membership; knowing an object UUID is never sufficient authorization. Cascades
are used for pure join rows, while audit/activity records follow explicit
retention rules. Alembic migrations define and evolve this schema.

## Development roadmap

| Phase | Deliverable |
| --- | --- |
| 1. Architecture and setup | Foundation, conventions, health endpoints, containers, and CI |
| 2. Database and migrations | SQLAlchemy models, constraints, Alembic baseline, test database fixtures |
| 3. Authentication and authorization | Registration/login, secure sessions/JWT, RBAC, rate limits |
| 4. Users and profiles | Profile APIs, verification, password reset, settings |
| 5. Projects and tasks | Projects, task lifecycle, assignment, comments, attachments, Kanban |
| 6. Teams and collaboration | Membership, invitations, scoped access, collaboration flows |
| 7. GitHub integration | OAuth, encrypted credentials, repositories, commits, pull requests, sync jobs |
| 8. Analytics and dashboards | Activity aggregation, productivity metrics, charts |
| 9. Notifications and jobs | Notification center, email adapter, reliable background jobs |
| 10. Administration | Admin APIs/UI, audit search, operational controls |
| 11. Testing and security | Coverage target, authorization/security review, upload and rate-limit tests |
| 12. Docker and deployment | Production images, deployment configuration, monitoring and backups |
| 13. Documentation and final review | Complete guides, API/schema docs, release readiness |

## Phase 1 implementation milestone

The first increment establishes reproducible backend/frontend environments,
safe environment-based configuration, API liveness/readiness, a responsive
client entry point, container orchestration for PostgreSQL and Redis, and CI
quality checks. It intentionally does not create domain tables at startup or
pretend that unfinished product features are live.
