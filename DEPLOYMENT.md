# Production Deployment Guide

## GitHub Repository Setup

### 1. Initialize Git Repository
```bash
git init
git add .
git commit -m "Initial commit: E-commerce platform"
git branch -M main
git remote add origin https://github.com/yourusername/ecommerce-app.git
git push -u origin main
```

### 2. Repository Structure on GitHub
```
ecommerce-app/
├── main.py                    # FastAPI backend
├── bot_webhook_example.py     # Bot webhook receiver
├── seed_data.py              # Data seeder
├── requirements.txt          # Python dependencies
├── package.json              # Frontend dependencies
├── public/
│   └── index.html            # React entry point
├── src/
│   ├── index.js
│   └── App.jsx
├── data/                      # Excel databases (in .gitignore)
├── .github/
│   └── workflows/
│       ├── deploy-frontend.yml
│       └── test-api.yml
├── .gitignore
├── README.md
├── API_TESTING.md
└── DEPLOYMENT.md
```

## Frontend Deployment: GitHub Pages

### 1. Configure GitHub Pages

#### Option A: Using gh-pages Package
```bash
npm install gh-pages --save-dev
```

Update `package.json`:
```json
{
  "homepage": "https://yourusername.github.io/ecommerce-app",
  "scripts": {
    "predeploy": "npm run build",
    "deploy": "gh-pages -d build"
  }
}
```

#### Option B: GitHub Pages Settings
1. Go to repository Settings
2. Navigate to Pages
3. Set source to `main` branch, `/root` directory
4. Or set source to `gh-pages` branch

### 2. Deploy Frontend
```bash
npm run deploy
```

Your frontend will be available at:
https://yourusername.github.io/ecommerce-app

### 3. Update API URL

Since frontend is on GitHub Pages, update backend URL in `src/App.jsx`:

```javascript
const API_URL = 'https://your-api-domain.com/api';
```

## Backend Deployment Options

### Option 1: Deploy to Render.com (Recommended)

1. **Create Account**: https://render.com
2. **Connect GitHub Repository**
3. **Create New Web Service**
   - Name: `ecommerce-api`
   - Runtime: Python 3.11
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port 8000`

4. **Set Environment Variables**:
   - `DATABASE_PATH`: `/var/data`
   - Add any other environment variables

5. **Enable Persistent Disk**:
   - Mount path: `/var/data`
   - This persists Excel databases

6. **Deploy**:
   - Auto-deploys on push to main branch

Backend will be available at:
https://your-app-name.onrender.com

### Option 2: Deploy to Heroku (Legacy)

1. **Create Account**: https://www.heroku.com
2. **Install Heroku CLI**

3. **Create `Procfile`**:
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

4. **Create `runtime.txt`**:
```
python-3.11.0
```

5. **Deploy**:
```bash
heroku login
heroku create ecommerce-api
git push heroku main
heroku logs --tail
```

### Option 3: Deploy to AWS

#### Using AWS Lambda + API Gateway

1. **Install Serverless Framework**
```bash
npm install -g serverless
serverless plugin install -n serverless-python-requirements
```

2. **Create `serverless.yml`**:
```yaml
service: ecommerce-api

provider:
  name: aws
  runtime: python3.11
  region: us-east-1

functions:
  api:
    handler: main.app
    events:
      - httpApi: '*'

plugins:
  - serverless-python-requirements
```

3. **Deploy**:
```bash
serverless deploy
```

#### Using AWS Elastic Beanstalk

```bash
eb init
eb create ecommerce-api-env
eb deploy
```

### Option 4: Deploy to DigitalOcean App Platform

1. **Create Account**: https://www.digitalocean.com
2. **Create App from GitHub**
3. **Configure**:
   - Runtime: Python
   - Build command: `pip install -r requirements.txt`
   - Run command: `uvicorn main:app --host 0.0.0.0 --port 8080`

4. **Add Persistent Volume** for database files
5. **Deploy** - Auto-deploys on push

### Option 5: Docker + Any Host

#### Create `Dockerfile`
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY data/ ./data/

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Create `docker-compose.yml`
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
    environment:
      - DATABASE_PATH=/app/data

  bot:
    image: python:3.11
    working_dir: /app
    volumes:
      - ./bot_webhook_example.py:/app/bot_webhook_example.py
    command: bash -c "pip install flask requests && python bot_webhook_example.py"
    ports:
      - "5000:5000"
```

Run with:
```bash
docker-compose up
```

## Environment Variables

Create `.env` file (don't commit to GitHub):
```
# Backend
DATABASE_PATH=./data
API_PORT=8000

# Frontend
REACT_APP_API_URL=https://your-api-domain.com/api

# Bot
BOT_PORT=5000
LOG_LEVEL=INFO
```

## CORS Configuration for Production

Update `main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourusername.github.io",
        "https://your-custom-domain.com",
        "http://localhost:3000"  # For development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## GitHub Actions CI/CD

### Create `.github/workflows/deploy-frontend.yml`
```yaml
name: Deploy Frontend to GitHub Pages

on:
  push:
    branches: [ main ]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Setup Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install dependencies
      run: npm install
    
    - name: Build
      run: npm run build
    
    - name: Deploy to GitHub Pages
      uses: peaceiris/actions-gh-pages@v3
      with:
        github_token: ${{ secrets.GITHUB_TOKEN }}
        publish_dir: ./build
```

### Create `.github/workflows/test-api.yml`
```yaml
name: Test API

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run API server
      run: |
        python main.py &
        sleep 3
    
    - name: Test endpoints
      run: |
        curl -f http://localhost:8000/api/health || exit 1
```

## Database Migration: Excel → PostgreSQL

When moving to production, migrate from Excel to PostgreSQL:

### Update `requirements.txt`
```
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
python-dotenv==1.0.0
```

### Create `models.py`
```python
from sqlalchemy import create_engine, Column, String, Float, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/ecommerce")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Product(Base):
    __tablename__ = "products"
    
    id = Column(String, primary_key=True)
    name = Column(String)
    description = Column(String)
    price = Column(Float)
    stock = Column(Integer)
    image_url = Column(String)

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(String, primary_key=True)
    customer_name = Column(String)
    customer_email = Column(String)
    customer_phone = Column(String)
    items = Column(String)  # JSON
    total_price = Column(Float)
    status = Column(String)
    created_at = Column(String)

Base.metadata.create_all(bind=engine)
```

## SSL/HTTPS & Custom Domain

### Using Render or Heroku
- They provide free SSL certificates automatically

### Using DigitalOcean
```bash
certbot certonly --standalone -d yourdomain.com
```

### Update CORS Origins
```python
ALLOWED_ORIGINS = [
    "https://yourusername.github.io",
    "https://yourdomain.com",
    "https://www.yourdomain.com"
]
```

## Monitoring & Logging

### Add Logging to FastAPI
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/api/orders")
def create_order(order: Order):
    logger.info(f"Creating order for {order.customer_email}")
    # ... rest of code
```

### Monitor with
- Render: Built-in logs
- Heroku: `heroku logs --tail`
- AWS: CloudWatch
- DigitalOcean: App Platform Logs

## Performance Optimization

1. **Add Database Indexes**
```python
class Order(Base):
    __tablename__ = "orders"
    customer_email = Column(String, index=True)  # For faster queries
```

2. **Enable Caching**
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_product(product_id: str):
    # ...
```

3. **Use CDN for Static Assets**
- Upload images to S3 or Cloudinary
- Update image URLs in products

## Backup Strategy

### Excel Backup
```bash
# Scheduled backup script
cp -r data/ data-backup-$(date +%Y%m%d)/
```

### PostgreSQL Backup
```bash
# Render
render-cli pg-backup backup -i your-postgres-id

# AWS RDS
aws rds create-db-snapshot --db-instance-identifier your-db
```

## Checklist

- [ ] Frontend deployed to GitHub Pages
- [ ] Backend deployed to cloud service
- [ ] Custom domain configured
- [ ] SSL/HTTPS enabled
- [ ] CORS updated with production URLs
- [ ] Environment variables set
- [ ] Database backed up
- [ ] Webhook URLs updated
- [ ] Monitoring enabled
- [ ] Error logging configured
- [ ] Tests passing
- [ ] Documentation updated

## Troubleshooting

### Frontend can't reach backend
- Check CORS origins
- Verify backend API_URL in frontend
- Check firewall/network settings

### Database persistence lost after deploy
- Ensure persistent storage is configured
- For Render: Configure Disk
- For AWS: Use RDS

### Webhook delivery failing
- Verify webhook URL is publicly accessible
- Check firewall rules
- Add logging to webhook handler

## Support

For issues, check:
- Render docs: https://render.com/docs
- AWS docs: https://docs.aws.amazon.com
- FastAPI docs: https://fastapi.tiangolo.com
