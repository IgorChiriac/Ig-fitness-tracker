# Health Fitness Tracker with Garmin + Claude AI

A personal health analytics application that integrates Garmin fitness data with Claude LLM for intelligent health insights. Track your workouts, sleep, and fatigue, then ask Claude AI contextual questions about your health.

## Features

- **Garmin Integration**: Automatically sync workouts, sleep data, and fatigue metrics from your Garmin device
- **Health Dashboard**: View comprehensive health metrics including workouts, sleep, and fatigue trends
- **Claude AI Assistant**: Ask personalized health questions with your fitness data as context
- **Medical Documents**: Upload medical records (PDFs, images) for Claude to reference
- **Background Sync**: Automatic data synchronization every 2-4 hours via cron job
- **Responsive UI**: Clean, modern interface for desktop and mobile

## Architecture

### Backend
- **Framework**: FastAPI (Python)
- **Database**: Firebase Firestore (real-time data storage)
- **Storage**: Google Cloud Storage (medical documents)
- **External APIs**: Garmin Health API, Claude API

### Frontend
- **Framework**: React 18+ with Vite
- **Authentication**: Firebase Auth
- **Charts**: Recharts for data visualization
- **Styling**: CSS3 with responsive design

### Data Flow
1. Garmin API → Backend (fetch fitness data)
2. Backend → Firestore (store metrics)
3. User Query + Firestore Data → Claude API
4. Claude Response → Frontend (display to user)

## Getting Started

### Prerequisites
- Python 3.9+ (backend)
- Node.js 18+ (frontend)
- Firebase project with Firestore
- Garmin API credentials
- Claude API key

### Backend Setup

1. **Install dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Run the server**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

   Server runs at `http://localhost:8000`

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with Firebase config
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

   App runs at `http://localhost:3000`

## Configuration

### Firebase Setup

1. Create a Firebase project: https://firebase.google.com
2. Create a Firestore database (production mode)
3. Enable Cloud Storage
4. Create a service account (Project Settings → Service Accounts)
5. Copy JSON credentials to backend config

### Garmin API

1. Register at Garmin Developer: https://developer.garmin.com
2. Create OAuth2 application
3. Obtain Client ID and Client Secret
4. Authenticate and get Access Token

### Claude API

1. Get API key from: https://console.anthropic.com
2. Add to `.env` file as `CLAUDE_API_KEY`

## API Endpoints

### Health Data
- `GET /health/summary` - Today and weekly overview
- `GET /health/workouts?days=30` - Workout history
- `GET /health/sleep?days=30` - Sleep data
- `GET /health/fatigue?days=30` - Fatigue metrics

### Sync
- `POST /sync/garmin?days_back=7` - Manual Garmin sync
- `POST /sync/garmin-auto` - Automated sync (cron endpoint)

### Chat
- `POST /chat/message` - Send message to Claude
- `GET /chat/history?limit=50` - Retrieve chat history
- `POST /chat/session` - Create new chat session

### Documents
- `POST /documents/upload` - Upload medical document
- `GET /documents/list` - List user documents
- `GET /documents/{id}` - Get document details
- `DELETE /documents/{id}` - Delete document

## Setting Up Background Sync

### Option 1: Firebase Cloud Scheduler (Recommended)

1. Create Cloud Function:
   ```bash
   gcloud functions deploy sync-garmin \
     --runtime python39 \
     --trigger-http \
     --entry-point sync_garmin
   ```

2. Schedule in Cloud Console:
   - Frequency: `0 */3 * * *` (every 3 hours)
   - Target: Your Cloud Function HTTP endpoint

### Option 2: External Cron Job

Add to your server's crontab:
```bash
0 */3 * * * curl -X POST https://your-api.com/sync/garmin-auto
```

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── models.py
│   │   ├── services/
│   │   │   ├── garmin_service.py
│   │   │   ├── firebase_service.py
│   │   │   └── claude_service.py
│   │   └── routers/
│   │       ├── sync.py
│   │       ├── health.py
│   │       ├── chat.py
│   │       └── documents.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ClaudeChat.jsx
│   │   │   └── DocumentUpload.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── .env.example
└── README.md
```

## Usage

1. **Sign up** with email/OAuth via Firebase
2. **Connect Garmin** - Authorize app to access your Garmin data
3. **First sync** - App fetches 7 days of historical data
4. **View Dashboard** - See your health overview
5. **Ask Claude** - Send queries about your health with context
6. **Upload Docs** - Share medical records for Claude to reference

## Example Questions for Claude

- "Why have my fatigue scores been increasing this week?"
- "Is my sleep quality improving based on the data?"
- "What workout pattern would help me feel less fatigued?"
- "Given my recent lab results (uploaded), what should I focus on?"
- "Can you analyze my last 30 days of sleep and exercise?"

## Development

### Backend Testing
```bash
cd backend
pytest
```

### Frontend Linting
```bash
cd frontend
npm run lint
```

### Build Frontend
```bash
cd frontend
npm run build
```

## Deployment

### Backend (Python/FastAPI)
- Deploy to Google Cloud Run, Heroku, or AWS Lambda
- Set environment variables in deployment platform
- Ensure Firebase and Claude API keys are secured

### Frontend (React)
- Build: `npm run build`
- Deploy to Netlify, Vercel, or GitHub Pages
- Set `VITE_API_BASE_URL` to production backend URL

## Security Considerations

- Never commit `.env` files with real credentials
- Use environment variables in production
- Implement proper JWT token validation in auth routers
- Rate limit API endpoints
- Encrypt sensitive data in Firestore
- Use HTTPS in production

## Future Enhancements

- Mobile app (React Native)
- More fitness integrations (Apple Health, Fitbit, Strava)
- Predictive health insights with ML
- Social features (share achievements)
- Wearable notifications
- Custom health goals and recommendations
- Export data reports
- Integration with healthcare providers

## Troubleshooting

**Garmin sync not working**
- Check API credentials are correct
- Verify Garmin connection is authorized
- Check last_sync timestamp in Firestore

**Claude not responding**
- Verify API key is valid
- Check Claude API quota
- Ensure health context is building correctly

**Documents not appearing**
- Check Firebase Storage permissions
- Verify file type is allowed
- Check Cloud Storage quota

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check Firebase/Garmin console for errors

## License

MIT License - Feel free to use and modify for personal use.

---

Built with ❤️ for better health insights
