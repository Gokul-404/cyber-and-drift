# AI Cloud Security Platform - Frontend

Cyberpunk-themed React frontend for AI-powered threat detection and drift monitoring.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ (or Bun.js for faster builds)
- Backend running on http://localhost:8001

### Installation

```bash
# With npm
npm install

# Or with Bun (recommended)
bun install
```

### Development

```bash
# With npm
npm run dev

# Or with Bun
bun run dev
```

Frontend will be available at: `http://localhost:5173`

### Build for Production

```bash
# With npm
npm run build

# Or with Bun
bun run build
```

## 🎨 Features

- **Cyberpunk Theme**: Neon colors, glitch effects, 3D backgrounds
- **Real-time Updates**: WebSocket integration (planned)
- **3D Background**: Three.js particle system
- **Responsive Design**: Works on all devices
- **Interactive Charts**: Recharts for data visualization

## 📁 Project Structure

```
src/
├── components/          # Reusable components
│   ├── CyberpunkBackground/  # 3D Three.js background
│   ├── Dashboard/       # Dashboard components
│   ├── DriftMonitor/    # Drift monitoring components
│   ├── ThreatPanel/     # Threat detection components
│   ├── CTIRAPanel/      # CTIRA integration components
│   └── Shared/          # Shared components
├── pages/               # Page components
│   ├── Dashboard.jsx
│   ├── DriftMonitoring.jsx
│   ├── ThreatDetection.jsx
│   └── CTIRAIntegration.jsx
├── services/            # API services
│   └── api.js
├── styles/              # Global styles
│   └── index.css
├── App.jsx              # Main app component
└── main.jsx             # Entry point
```

## 🔌 API Integration

The frontend connects to the backend API at `http://localhost:8001`.

Key endpoints used:
- `/health` - System health check
- `/api/v1/ctira/*` - CTIRA integration
- `/api/v1/drift/*` - Drift detection
- `/api/v1/threats/*` - Threat detection

## 🎨 Theme Customization

Colors are defined in `tailwind.config.js`:
- Neon Blue: `#00f3ff`
- Neon Pink: `#ff006e`
- Neon Purple: `#8b5cf6`
- Neon Green: `#00ff41`

## 📝 License

MIT
