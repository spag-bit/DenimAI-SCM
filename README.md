# Denim AI Supply Chain Manager

An intelligent, AI-powered supply chain management platform for denim garment manufacturing. This system integrates advanced machine learning models for color matching, quality control, and production delay prediction to optimize the entire denim production workflow.

![Platform](https://img.shields.io/badge/Platform-Full--Stack-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![React](https://img.shields.io/badge/React-19-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green)

## 🎯 Overview

The Denim AI Supply Chain Manager addresses critical challenges in garment manufacturing:

- **Color Consistency**: LAB color space analysis with CIEDE2000 Delta E calculations for precise shade matching
- **Quality Assurance**: AI-powered defect detection using YOLOv8 for automated fabric inspection
- **Production Planning**: XGBoost-based delay prediction considering 19+ supply chain factors
- **Real-time Monitoring**: Live dashboard tracking production lines, quality metrics, and alerts
- **Recipe Generation**: Automated denim processing recipe suggestions based on target colors

## ✨ Features

### 🎨 Color Lab
- **Master Sample Management**: Upload and store reference color samples with LAB color extraction
- **Palette Analysis**: Multi-zone color extraction (darkest to lightest) for comprehensive shade profiling
- **Shade Comparison**: Real-time production vs. master sample comparison with zone-by-zone Delta E analysis
- **Recipe Generation**: AI-powered denim wash/finish recipe suggestions based on target colors
- **Batch Correction**: Analyze production batches and get corrective action recommendations
- **History Tracking**: Complete audit trail of all color comparisons and recipes

**Key Metrics:**
- Delta E < 2.0: PASS (Industry standard for acceptable color difference)
- CIEDE2000 algorithm for perceptually uniform color difference calculation

### 🔍 Quality Control
- **Single Image Analysis**: Upload fabric images for instant defect detection
- **Batch Processing**: Analyze up to 20 images simultaneously
- **Defect Classification**: 6 categories, 18+ defect types
  - Structural: tears, holes, fraying
  - Stains: oil, water, chemical, ink
  - Color defects: bleeding, uneven dyeing, shade variation
  - Weaving: missing yarn, slub, knot
  - Finishing: crease marks, abrasion, pilling
  - Stitching: skip stitch, broken stitch
- **Quality Scoring**: Automated pass/fail determination with quality scores
- **Inspection History**: Complete database of all inspections with filtering
- **Statistics Dashboard**: Aggregated metrics on defect trends

### ⏱️ Delay Predictor
- **Enhanced Prediction Model**: XGBoost regressor trained on 19 production factors
- **Multi-Factor Analysis**:
  - Order Characteristics (quantity, complexity, washes, colors, sizes)
  - Production Capacity (workers, machines, efficiency, line load)
  - Material Readiness (fabric/trims availability, supplier reliability)
  - External Factors (peak season, priority level)
  - Quality Standards (QC level, historical rework rate)
- **Risk Assessment**: Automatic identification of high/medium/low risk factors
- **Confidence Intervals**: Prediction ranges with uncertainty bounds
- **Model Transparency**: View MAE, RMSE, and R² metrics

**Typical Prediction Range:** 15-45 days with ±2-5 day confidence intervals

### 🏭 Production Line Monitoring
- **Real-time Status**: Track 14 production lines (ACTIVE, MAINTENANCE, OFFLINE)
- **Efficiency Metrics**: Live efficiency rates and output volumes
- **Performance Charts**: Hourly output trends (24-hour view) and 7-day quality trends
- **Order Assignment**: View current order assignments per line
- **Delay Tracking**: Active delays with affected units and reasons
- **Status Management**: Update line status directly from dashboard

### 📊 Dashboard
- **Unified Metrics**: Comprehensive view of all features
  - Production lines: Active/total, average efficiency
  - Quality control: Pass rate, inspections today, defects found
  - Color lab: Checks today, pass rate
  - Delays: Active delays, units affected
  - Today's output: Total units produced
- **Feature Quick Access**: Navigate to any feature from feature cards
- **Production Efficiency Chart**: Time-series visualization (7D/30D/3M views)
- **Active Alerts**: Real-time system alerts with severity levels
- **Feature Activity**: Status indicators for each subsystem
- **Auto-refresh**: 30-second intervals for real-time updates

### 🔔 Alerts System
- **Severity Levels**: Critical, Warning, Info
- **Alert Sources**: Production lines, quality control, color lab, delays
- **Status Tracking**: Active, Acknowledged, Resolved
- **Pagination**: Handle large alert volumes efficiently

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: SQLite with SQLAlchemy ORM (production-ready for PostgreSQL migration)
- **ML Models**:
  - YOLOv8: Defect detection (computer vision)
  - XGBoost: Production delay prediction (regression)
  - scikit-image: LAB color space conversions
  - NumPy/scikit-learn: Color analysis and clustering
- **API Documentation**: Auto-generated Swagger UI at `/docs`

### Frontend
- **Framework**: React 19 with TypeScript
- **Build Tool**: Vite
- **Routing**: React Router v6
- **Charts**: Recharts
- **Icons**: Lucide React
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios

### Development Tools
- **Linting**: ESLint, Prettier
- **Type Checking**: TypeScript strict mode
- **API Testing**: FastAPI TestClient

## 📁 Project Structure

```
garments-app/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── endpoints/
│   │   │   │   ├── color.py           # Color Lab API
│   │   │   │   ├── defects.py         # Quality Control API
│   │   │   │   ├── delays.py          # Delay Prediction API
│   │   │   │   ├── dashboard.py       # Dashboard metrics API
│   │   │   │   └── production_lines.py # Production line API
│   │   │   └── schemas/
│   │   │       └── dashboard.py       # Pydantic response models
│   │   ├── ml_engine/
│   │   │   ├── vision.py              # YOLOv8 defect detection
│   │   │   ├── predictor.py           # XGBoost delay predictor
│   │   │   ├── color_matcher.py       # LAB color analysis
│   │   │   ├── color_matcher_v2.py    # Multi-zone palette extraction
│   │   │   └── recipe_engine.py       # Recipe generation
│   │   ├── models/
│   │   │   └── production.py          # SQLAlchemy database models
│   │   ├── utils/
│   │   │   └── seed_data.py           # Database seeding
│   │   ├── database.py                # Database configuration
│   │   └── main.py                    # FastAPI application
│   ├── models/                        # Trained ML model files
│   │   ├── delay_model.pkl
│   │   └── model_config.json
│   ├── requirements.txt
│   └── production.db                  # SQLite database
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   │   ├── Sidebar.tsx        # Navigation sidebar
│   │   │   │   ├── MetricCard.tsx     # Reusable metric display
│   │   │   │   └── Alert.tsx          # Alert component
│   │   │   └── dashboard/             # Dashboard-specific components
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx          # Main dashboard
│   │   │   ├── ColorLab.tsx           # Color Lab page
│   │   │   ├── QualityControl.tsx     # Quality Control page
│   │   │   ├── ProductionLine.tsx     # Production Line monitoring
│   │   │   ├── DelayPredictor.tsx     # Delay Predictor page
│   │   │   └── Alerts.tsx             # Alerts page
│   │   ├── services/
│   │   │   ├── api.ts                 # Axios client configuration
│   │   │   ├── productionService.ts   # Production API calls
│   │   │   ├── colorService.ts        # Color Lab API calls
│   │   │   ├── qualityService.ts      # Quality Control API calls
│   │   │   ├── productionLineService.ts # Production line API calls
│   │   │   └── delayService.ts        # Delay Predictor API calls
│   │   ├── layouts/
│   │   │   └── DashboardLayout.tsx    # Main layout wrapper
│   │   ├── types/
│   │   │   └── index.ts               # TypeScript type definitions
│   │   ├── App.tsx                    # Root component
│   │   └── main.tsx                   # Entry point
│   ├── package.json
│   └── tsconfig.json
│
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- **Python**: 3.11 or higher
- **Node.js**: 18 or higher
- **pip**: Latest version
- **npm**: Latest version

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

   The backend will be available at: `http://localhost:8000`

   API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

   The frontend will be available at: `http://localhost:5173`

### Database Initialization

The database is automatically initialized on first startup with seed data:
- 14 production lines (12 active, 2 maintenance)
- 30 days of historical production data
- Sample quality metrics
- Initial alerts

To reset the database, delete `backend/production.db` and restart the server.

## 📊 Database Schema

### Core Tables

**ProductionLine**
- Line status tracking (ACTIVE, MAINTENANCE, OFFLINE)
- Efficiency rates, output volumes
- Order assignments

**ColorMasterSample**
- Reference color samples with LAB values
- Multi-color palette support (JSON)
- Style codes and naming

**ColorComparison**
- Production vs. master comparisons
- Delta E values and status (PASS/FAIL/WARNING)
- Zone-by-zone comparison reports

**ColorRecipe**
- Generated denim processing recipes
- Dry and wet process steps
- Target LAB values and confidence scores

**QualityInspection**
- Individual fabric inspections
- Defect details with bounding boxes
- Quality scores and recommendations

**QualityBatch**
- Batch inspection summaries
- Aggregate statistics (pass rate, defect counts)

**DelayPrediction**
- Production time predictions
- Risk level and confidence intervals
- Order and line associations

**Alert**
- System alerts with severity levels
- Status tracking (ACTIVE, ACKNOWLEDGED, RESOLVED)

## 🧪 API Endpoints

### Dashboard
- `GET /dashboard/metrics` - Core production metrics
- `GET /dashboard/summary` - Enhanced metrics from all features
- `GET /dashboard/production-data` - Time-series efficiency data
- `GET /dashboard/alerts` - Active alerts with pagination

### Color Lab
- `POST /color/set-master` - Upload master sample (single LAB)
- `POST /color/set-master-v2` - Upload master sample (multi-zone palette)
- `POST /color/check-shade` - Compare production to master (single)
- `POST /color/check-shade-v2` - Compare production to master (multi-zone)
- `POST /color/generate-formula` - Generate processing recipe
- `POST /color/check-batch-and-correct` - Batch analysis with corrections
- `GET /color/master-samples` - List all master samples
- `GET /color/comparisons` - List all comparisons
- `GET /color/recipes` - List all recipes
- `GET /color/statistics` - Color Lab statistics

### Quality Control
- `POST /defects/analyze` - Single image defect detection
- `POST /defects/analyze/batch` - Batch image processing
- `GET /defects/types` - List all defect types
- `GET /defects/categories` - List defect categories
- `GET /defects/history` - Inspection history with filtering
- `GET /defects/statistics` - Aggregated defect statistics

### Delay Prediction
- `POST /production/predict` - Simple prediction (4 parameters)
- `POST /production/predict/enhanced` - Enhanced prediction (19 parameters)
- `GET /production/model-info` - Model performance metrics
- `GET /production/features` - Feature definitions and ranges

### Production Lines
- `GET /lines/` - List all production lines with summary
- `GET /lines/{line_number}` - Detailed line information
- `PATCH /lines/{line_number}/status` - Update line status
- `POST /lines/{line_number}/assign-order` - Assign order to line

## 🎯 Key Features in Detail

### Color Analysis Workflow

1. **Set Master Sample**:
   - Upload reference denim image
   - System extracts 4 dominant colors (darkest to lightest)
   - Stores LAB values and hex color codes
   - Returns master sample ID

2. **Production Comparison**:
   - Upload production sample image
   - Select master sample for comparison
   - System extracts matching color zones
   - Calculates Delta E per zone (CIEDE2000)
   - Returns PASS/FAIL status and detailed report

3. **Recipe Generation**:
   - Upload target color image
   - System analyzes base and highlight colors
   - Generates dry processes (laser, whiskers, grinding)
   - Generates wet processes (enzyme wash, stone wash, bleach)
   - Provides chemical concentrations and process parameters

### Defect Detection Workflow

1. **Upload fabric image** (JPEG, PNG)
2. **YOLOv8 model analyzes** image for defects
3. **Returns**:
   - Defect count and types
   - Bounding boxes for each defect
   - Severity levels (low/medium/high)
   - Repairability status
   - Quality score (0-100)
   - Pass/fail decision
   - Actionable recommendations

### Delay Prediction Workflow

1. **Input 19 production parameters**:
   - Order details
   - Capacity metrics
   - Material status
   - External factors
   - Quality requirements

2. **XGBoost model predicts**:
   - Estimated completion days
   - Confidence interval (low/high range)
   - Risk level (low/medium/high)

3. **Risk factor analysis**:
   - Identifies bottlenecks
   - Provides severity ratings
   - Suggests mitigation strategies

## 🔧 Configuration

### Backend Environment Variables
Create `.env` file in backend directory (optional):
```env
DATABASE_URL=sqlite:///./production.db
MODEL_PATH=./models/
CORS_ORIGINS=http://localhost:5173
```

### Frontend Environment Variables
Create `.env` file in frontend directory:
```env
VITE_API_URL=http://localhost:8000
```

## 🧪 Testing

### Backend Testing
```bash
cd backend
pytest tests/
```

### Frontend Testing
```bash
cd frontend
npm run test
```

### API Testing
Use FastAPI's interactive documentation:
1. Navigate to `http://localhost:8000/docs`
2. Try endpoints with the "Try it out" feature
3. View request/response schemas

## 📈 Performance Considerations

### Database
- Current: SQLite (suitable for development and small deployments)
- Production: Migrate to PostgreSQL for better concurrency
- Indexes: All timestamp and foreign key fields are indexed
- JSON fields: Used for flexible schema (defects, recipes, palettes)

### API Response Times
- Color analysis: 200-500ms per image
- Defect detection: 300-800ms per image (model-dependent)
- Delay prediction: 50-150ms
- Dashboard metrics: 100-300ms (aggregated queries)

### Optimization Tips
- Enable FastAPI gzip compression for large responses
- Implement Redis caching for frequently accessed data
- Use CDN for static assets in production
- Paginate large result sets (already implemented)

## 🚢 Deployment

### Backend Deployment (Docker example)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Deployment
```bash
npm run build
# Deploy dist/ folder to any static hosting (Netlify, Vercel, AWS S3)
```

### Environment-Specific Configuration
- Development: SQLite, hot reload, debug mode
- Staging: PostgreSQL, logging, error tracking
- Production: PostgreSQL, SSL, rate limiting, monitoring

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Code Style
- Backend: Follow PEP 8 (use `black` formatter)
- Frontend: Follow Airbnb style guide (use `eslint` + `prettier`)
- Commit messages: Use conventional commits format

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **YOLOv8**: Ultralytics for the object detection framework
- **XGBoost**: Distributed gradient boosting library
- **FastAPI**: Modern, fast web framework for building APIs
- **React**: UI component library
- **Tailwind CSS**: Utility-first CSS framework

## 📞 Support

For issues, questions, or contributions:
- **Issues**: [GitHub Issues](https://github.com/spag-bit/garments-app/issues)
- **Documentation**: See `/docs` folder for detailed guides
- **API Docs**: `http://localhost:8000/docs` when running locally

## 🗺️ Roadmap

### Upcoming Features
- [ ] Order Management System (CRUD operations)
- [ ] User Authentication (JWT-based)
- [ ] Role-based Access Control (Admin, Manager, Operator)
- [ ] Report Generation (PDF/Excel exports)
- [ ] Email/SMS Alerts for critical issues
- [ ] Custom defect model training interface
- [ ] Mobile app (React Native)
- [ ] Multi-factory support
- [ ] Real-time collaboration features
- [ ] Advanced analytics and BI dashboards

### Model Improvements
- [ ] Train custom YOLOv8 on denim-specific defect dataset
- [ ] Implement ensemble models for delay prediction
- [ ] Add image segmentation for defect localization
- [ ] Develop predictive maintenance models for machines
- [ ] Implement demand forecasting

---

**Built with ❤️ for the Garment Manufacturing Industry**

*Optimizing Production, One Stitch at a Time*
