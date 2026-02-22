# AI Chatbot API

A production-ready FastAPI chatbot with OpenAI integration, WebSocket support, rate limiting, authentication, and security headers.

## Features

- **REST API** for chat interactions with rate limiting (10 requests/minute)
- **WebSocket** for real-time bidirectional chat
- **User Authentication** with JWT tokens
- **Chat History** stored in SQLDatabase
- **Security Features**:
  - Prompt injection detection
  - CORS middleware
  - Secure headers (XSS, CSRF, Clickjacking protection)
  - Password hashing with bcrypt
- **Monitoring** with Prometheus metrics
- **Retry Logic** for API calls with exponential backoff
- **Structured Logging** to JSON format

## Quick Start

### 1. Clone & Setup Environment

```bash
cd c:\Users\PC\Desktop\chatbot
```

### 2. Create `.env` file

Copy `.env.example` and fill in your secrets:

```bash
APP_ENV=production
DATABASE_URL=sqlite:///./chatbot.db
SECRET_KEY=your-super-secret-key-min-32-chars
OPENAI_API_KEY=sk-your-openai-api-key
ACCESS_TOKEN_EXPIRE_MINUTES=30
LLM_PROVIDER=openai
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Locally

```bash
uvicorn chatbot:app --reload --host 0.0.0.0 --port 8000
```

API docs available at: `http://localhost:8000/docs`

---

## Docker Deployment

### Option A: Docker Compose (Recommended)

1. Create `.env` file with your credentials
2. Run:

```bash
docker-compose up -d
```

Check logs:
```bash
docker-compose logs -f chatbot
```

### Option B: Manual Docker Build

```bash
docker build -t chatbot-api .
docker run -d \
  -p 8000:8000 \
  -e SECRET_KEY=your-secret \
  -e OPENAI_API_KEY=your-key \
  -v $(pwd)/chatbot.db:/app/chatbot.db \
  chatbot-api
```

---

## API Endpoints

### Authentication

**Register User**
```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=myuser&password=mypassword123"
```

**Login**
```bash
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=myuser&password=mypassword123"
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### Chat (REST)

```bash
curl -X POST http://localhost:8000/chat \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "message=What is the capital of France?"
```

### Chat (WebSocket)

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/chat?token=YOUR_TOKEN');

ws.onopen = () => {
  ws.send('What is the capital of France?');
};

ws.onmessage = (event) => {
  console.log('Response:', event.data);
};
```

### Metrics

```bash
curl http://localhost:8000/metrics
```

---

## Production Deployment

### Cloud Platforms

#### **Heroku**
```bash
heroku create your-app-name
heroku config:set SECRET_KEY=your-secret
heroku config:set OPENAI_API_KEY=your-key
git push heroku main
```

#### **AWS (Elastic Beanstalk)**
```bash
eb create chatbot-env
eb setenv SECRET_KEY=your-secret OPENAI_API_KEY=your-key
eb deploy
```

#### **Google Cloud Run**
```bash
gcloud run deploy chatbot-api \
  --source . \
  --set-env-vars SECRET_KEY=your-secret,OPENAI_API_KEY=your-key
```

#### **Azure Container Instances**
```bash
az container create \
  --resource-group mygroup \
  --name chatbot-api \
  --image chatbot-api:latest \
  -e SECRET_KEY=your-secret OPENAI_API_KEY=your-key \
  --ports 8000
```

#### **DigitalOcean App Platform**
1. Push to GitHub
2. Connect to DigitalOcean App Platform
3. Set environment variables in dashboard
4. Deploy

### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chatbot-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: chatbot-api
  template:
    metadata:
      labels:
        app: chatbot-api
    spec:
      containers:
      - name: chatbot
        image: chatbot-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: secret-key
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: openai-key
        livenessProbe:
          httpGet:
            path: /docs
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
```

---

## Configuration

### Database Options

- **SQLite** (default): `sqlite:///./chatbot.db`
- **PostgreSQL**: `postgresql://user:pass@localhost/chatbot`
- **MySQL**: `mysql+pymysql://user:pass@localhost/chatbot`

Update `DATABASE_URL` in `.env` accordingly.

### Security Best Practices

1. **Change SECRET_KEY** to a cryptographically secure random string (min 32 chars)
2. **Use HTTPS** in production
3. **Set CORS origins** to your domain only
4. **Enable rate limiting** (default: 10 req/min per IP)
5. **Store secrets** in environment variables or a secrets manager
6. **Update OpenAI model** if newer versions available
7. **Monitor logs** in `app.log` for errors

### Rate Limiting

Currently set to 10 requests per minute. Adjust in `chatbot.py`:
```python
@limiter.limit("10/minute")  # Change this
```

---

## Monitoring & Logging

### View Logs
```bash
tail -f app.log
```

### Prometheus Metrics
```bash
curl http://localhost:8000/metrics
```

### Health Check
```bash
curl http://localhost:8000/docs
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Invalid token" | Ensure token is valid and not expired (30 min default) |
| "Prompt injection detected" | Message contains blocked patterns; try different wording |
| OpenAI API errors | Check API key is valid; add retry logic (already included) |
| Database locked (SQLite) | Use PostgreSQL for production; SQLite limited to single writer |
| CORS errors | Check allowed origins in code match your domain |

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `APP_ENV` | No | `production` | Environment mode |
| `DATABASE_URL` | Yes | - | Database connection string |
| `SECRET_KEY` | Yes | - | JWT signing key (min 32 chars) |
| `OPENAI_API_KEY` | Yes | - | OpenAI API key |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `30` | JWT token lifetime |
| `LLM_PROVIDER` | No | `openai` | LLM provider |

---

## License

MIT
