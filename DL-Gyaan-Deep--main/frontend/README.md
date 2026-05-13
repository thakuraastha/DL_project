# विरासत (Virasat) - Frontend

Beautiful React frontend for Indian Heritage Monument Recognition System.

## Features

- 🎨 **Indian Heritage Theme** - Traditional colors and patterns
- 🖼️ **Image Upload** - Drag & drop or click to upload
- 🎬 **YouTube Video Analysis** - Process videos to detect monuments
- 📊 **Results Display** - Beautiful visualization of predictions
- 📚 **Historical Information** - AI-generated facts from Groq
- 🔍 **Similar Monuments** - Smart recommendations
- ⚡ **Fast & Responsive** - Built with Vite and React

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Framer Motion** - Animations
- **Axios** - API calls
- **React Dropzone** - File uploads
- **React Icons** - Icon library

## Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

## Development

```bash
# Start development server
npm run dev

# Open browser to http://localhost:3000
```

## Build for Production

```bash
# Build optimized production bundle
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── Header.jsx          # Top navigation bar
│   │   ├── Hero.jsx            # Hero section with features
│   │   ├── ImageUpload.jsx     # Image upload component
│   │   ├── YouTubeInput.jsx    # YouTube URL input
│   │   ├── Results.jsx         # Results display
│   │   └── Footer.jsx          # Footer
│   ├── App.jsx                 # Main app component
│   ├── main.jsx                # Entry point
│   └── index.css               # Global styles
├── index.html                  # HTML template
├── vite.config.js              # Vite configuration
├── tailwind.config.js          # Tailwind configuration
└── package.json                # Dependencies
```

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000`.

### Endpoints Used:

- `POST /predict` - Image prediction
- `POST /process-youtube` - YouTube video processing
- `GET /monuments` - List all monuments
- `GET /monument/{name}` - Get monument details

## Color Palette

The app uses an Indian heritage-inspired color palette:

- **Saffron**: Primary color (#f97316)
- **Orange**: Accent color (#fb923c)
- **Amber**: Secondary color (#fbbf24)
- **Emerald**: Success color (#10b981)

## Customization

### Change Colors

Edit `tailwind.config.js` to customize the color palette.

### Add New Components

Create new components in `src/components/` and import them in `App.jsx`.

### Modify API Endpoint

Edit `vite.config.js` to change the backend API URL:

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://your-backend-url:8000',
      changeOrigin: true,
    }
  }
}
```

## Troubleshooting

### Port Already in Use

If port 3000 is already in use, change it in `vite.config.js`:

```javascript
server: {
  port: 3001, // Change to any available port
}
```

### API Connection Issues

Make sure the backend is running on `http://localhost:8000` before starting the frontend.

### Build Errors

Clear node_modules and reinstall:

```bash
rm -rf node_modules package-lock.json
npm install
```

## License

Educational project for Deep Learning course.

---

**विरासत - Preserving India's Heritage Through Technology**

*अनेकता में एकता ये भारत की विशेषता*
