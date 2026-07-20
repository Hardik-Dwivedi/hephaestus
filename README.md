# Runtime API

FastAPI application exposing a single `WorkspaceRuntime` through HTTP. Designed to run inside a Docker container with a mounted workspace volume.

## Quick Start

### 1. Setup

```bash
# Create workspace directory structure
mkdir -p workspace/state workspace/outputs workspace/cache workspace/logs

# Copy a config file
cp runtime_api/example_config.json workspace/config.json

# (Edit workspace/config.json with your settings)
```

### 2. Run Locally

```bash
# Install dependencies
pip install -r runtime_api/requirements.txt

# Start the server
python start_runtime_api.sh

# The API will be available at: http://localhost:8000
# Interactive docs: http://localhost:8000/api/v1/docs
```

### 3. Run in Docker

```bash
# Build
docker build -f runtime_api/Dockerfile -t workspace-runtime:latest .

# Run
docker run -p 8000:8000 -v $(pwd)/workspace:/workspace workspace-runtime:latest

# Access
curl http://localhost:8000/api/v1/health
```

## API Endpoints

### Health & Status
- `GET /api/v1/health` - Health check
- `GET /api/v1/ready` - Readiness check
- `GET /api/v1/status` - Runtime status

### Runtime Lifecycle
- `POST /api/v1/start` - Start runtime
- `POST /api/v1/pause` - Pause with checkpoint
- `POST /api/v1/resume` - Resume from checkpoint
- `POST /api/v1/stop` - Stop and persist

### Workspace Operations
- `POST /api/v1/command` - Submit command
- `GET /api/v1/snapshot` - Get snapshot
- `POST /api/v1/snapshot` - Persist snapshot
- `GET /api/v1/memory` - Get memory state

## Documentation

- **[RUNTIME_API_GUIDE.md](../RUNTIME_API_GUIDE.md)** - Comprehensive implementation guide
- **[RUNTIME_API_EXAMPLES.md](../RUNTIME_API_EXAMPLES.md)** - Usage examples and workflows
- **[RUNTIME_API_SUMMARY.md](../RUNTIME_API_SUMMARY.md)** - Implementation summary

## Project Structure

```
runtime_api/
├── __init__.py
├── app.py                   # FastAPI application
├── config.py                # Configuration management
├── dependencies.py          # Dependency injection
├── requirements.txt         # Python dependencies
├── Dockerfile               # Docker configuration
├── example_config.json      # Example workspace config
│
├── routers/
│   ├── health.py            # Health & status endpoints
│   ├── py           # Runtime lifecycle
│   └── workspace.py         # Workspace operations
│
├── schemas/
│   ├── command.py           # Command request schema
│   ├── py           # Runtime status schema
│   └── responses.py         # Response schemas
│
└── services/
    └── exceptions.py        # Exception handling
```

## Architecture

```
FastAPI Application
    ↓
WorkspaceRuntime (singleton)
    ↓
Workspace → Orchestrator → Agents
    ↓
FileStateStore (persistent)
```

## Key Features

✓ **Single Runtime Per Container** - One workspace per container  
✓ **Async I/O** - Non-blocking operations  
✓ **Checkpoint & Restore** - Pause/resume with state preservation  
✓ **Async Command Execution** - Commands return 202 Accepted  
✓ **State Persistence** - Snapshots saved to disk  
✓ **Comprehensive Error Handling** - Proper HTTP status codes  
✓ **Production-Ready** - Docker, logging, health checks  
✓ **Well Documented** - API docs, guides, examples  

## Testing

### Interactive Testing

Visit: http://localhost:8000/api/v1/docs

### Automated Tests

```bash
pytest tests/test_runtime_api.py -v
```

### Manual Testing

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Start runtime
curl -X POST http://localhost:8000/api/v1/start

# Submit command
curl -X POST http://localhost:8000/api/v1/command \
  -H "Content-Type: application/json" \
  -d '{"command": "Your command here"}'

# Get status
curl http://localhost:8000/api/v1/status

# Stop
curl -X POST http://localhost:8000/api/v1/stop
```

## Configuration

### Environment Variables

```bash
WORKSPACE_ROOT=/workspace
CONFIG_PATH=/workspace/config.json
STATE_DIR=/workspace/state
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false
LOG_LEVEL=INFO
CORS_ORIGINS=*
```

### Workspace Structure

```
/workspace/
├── config.json              # Immutable configuration
├── repositories/            # Git repositories
├── state/
│   └── workspace_snapshot.json
├── outputs/                 # Task outputs
├── cache/                   # Runtime cache
└── logs/                    # Execution logs
```

## Workflows

### Simple Execution

```bash
curl -X POST http://localhost:8000/api/v1/start
curl -X POST http://localhost:8000/api/v1/command -d '{"command": "task"}'
curl http://localhost:8000/api/v1/status
curl -X POST http://localhost:8000/api/v1/stop
```

### Checkpoint & Resume

```bash
curl -X POST http://localhost:8000/api/v1/start
curl -X POST http://localhost:8000/api/v1/command -d '{"command": "task1"}'
curl -X POST http://localhost:8000/api/v1/pause
curl -X POST http://localhost:8000/api/v1/resume
curl -X POST http://localhost:8000/api/v1/command -d '{"command": "task2"}'
curl -X POST http://localhost:8000/api/v1/stop
```

## Error Handling

| Code | Meaning |
|------|---------|
| 200 | Success |
| 202 | Command accepted (async) |
| 400 | Bad request |
| 409 | State conflict |
| 422 | Validation error |
| 500 | Internal error |
| 503 | Not initialized |

## Production Deployment

### Docker Compose

```yaml
services:
  runtime:
    build:
      dockerfile: runtime_api/Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ./workspace:/workspace
    environment:
      DEBUG: "false"
      LOG_LEVEL: "INFO"
```

### Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: workspace-runtime
spec:
  replicas: 1
  selector:
    matchLabels:
      app: workspace-runtime
  template:
    metadata:
      labels:
        app: workspace-runtime
    spec:
      containers:
      - name: runtime
        image: workspace-runtime:latest
        ports:
        - containerPort: 8000
        volumeMounts:
        - name: workspace
          mountPath: /workspace
        env:
        - name: DEBUG
          value: "false"
        healthCheck:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 40
          periodSeconds: 30
      volumes:
      - name: workspace
        emptyDir: {}
```

## Troubleshooting

### "config.json not found"
- Ensure workspace volume is mounted
- Verify config file exists at `/workspace/config.json`

### "Runtime not initialized"
- Check startup logs for config validation errors
- Verify config.json is valid JSON

### "Cannot start - already running"
- Runtime is already in RUNNING state
- Call `/pause` then `/resume` if needed

### "Snapshot persistence failed"
- Check permissions on `/workspace/state/` directory
- Ensure directory exists and is writable

## Support

For detailed documentation, see:
- [Implementation Guide](../RUNTIME_API_GUIDE.md)
- [Usage Examples](../RUNTIME_API_EXAMPLES.md)
- [Implementation Summary](../RUNTIME_API_SUMMARY.md)

## License

Part of the Hephaestus AI Workspace Platform
