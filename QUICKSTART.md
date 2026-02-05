# SadTalker AI Lip Dubbing - Quick Start Guide

## Project Structure

```
image dubbing/
├── index.html                      # Frontend UI
├── sadtalker_api_client.js        # Frontend API client
├── app.py                         # Flask backend server
├── sadtalker_predictor.py         # SadTalker model wrapper
├── run_server.py                  # Server startup script
├── test_backend.py                # API tests
├── requirements.txt               # Python dependencies
├── config.ini                     # Configuration file
├── BACKEND_README.md              # Backend documentation
├── QUICKSTART.md                  # This file
├── uploads/                       # Uploaded files (auto-created)
├── outputs/                       # Generated videos (auto-created)
└── checkpoints/                   # Model files (auto-created)
```

## Setup Instructions

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start the Backend Server

```bash
python run_server.py
```

The server will start at `http://localhost:5000`

You should see:
```
* Running on http://0.0.0.0:5000
```

### Step 3: Open the Frontend

Open `index.html` in your web browser or serve it with a simple HTTP server:

```bash
# Python 3
python -m http.server 8000

# Then open: http://localhost:8000/index.html
```

## Usage Workflow

### Frontend Operations

1. **Upload Image**: Click on "Choose Image" and select a portrait image
2. **Select Audio Source**:
   - **Text-to-Speech**: Enter text and click "Convert to Speech"
   - **Record Audio**: Click "Start Recording", speak, then "Stop Recording"
   - **Upload Audio**: Click "Choose Audio File"
3. **Generate Video**: Click "Generate Video" button
4. **Monitor Progress**: Watch the progress bar update
5. **Download Result**: Once complete, click "Download Video"

### Backend Operations

The backend processes videos asynchronously:

1. Receives image and audio files
2. Detects faces in the image
3. Generates lip movements synchronized with audio
4. Creates MP4 video file
5. Returns download link to frontend

## API Reference

### Generate Video
```bash
curl -X POST http://localhost:5000/api/generate \
  -F "image=@/path/to/image.jpg" \
  -F "audio=@/path/to/audio.wav"
```

### Check Status
```bash
curl http://localhost:5000/api/status/job_1
```

### Download Video
```bash
curl http://localhost:5000/api/download/job_1 -o output.mp4
```

### List Jobs
```bash
curl http://localhost:5000/api/jobs
```

## Testing

### Run API Tests

```bash
# Test all endpoints without files
python test_backend.py --url http://localhost:5000

# Test with image and audio
python test_backend.py --url http://localhost:5000 \
  --image path/to/image.jpg \
  --audio path/to/audio.wav

# Monitor a specific job
python test_backend.py --url http://localhost:5000 \
  --job-id job_1 \
  --monitor
```

## Troubleshooting

### Issue: "Connection refused" when connecting to backend

**Solution:**
```bash
# Make sure server is running
python run_server.py

# Check if port 5000 is in use
netstat -an | findstr :5000

# Use different port if needed
python run_server.py --port 5001
```

### Issue: "No module named 'flask'"

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: "No faces detected in image"

**Solution:**
- Ensure image contains a clear, front-facing face
- Try with a different image
- Ensure proper lighting

### Issue: Audio format not supported

**Supported formats:** WAV, MP3, M4A, AAC, FLAC

Convert audio with ffmpeg:
```bash
# Convert to WAV
ffmpeg -i audio.mp3 audio.wav
```

### Issue: Out of memory error

**Solutions:**
- Run on CPU mode: `python run_server.py --device cpu`
- Use smaller image (e.g., 512x512)
- Close other applications
- Process one job at a time

## Performance Tips

| Aspect | Recommendation |
|--------|-----------------|
| **Image Size** | 512x512 to 1024x1024 |
| **Audio Quality** | 16-48 kHz sample rate |
| **Audio Duration** | 5-30 seconds (sweet spot) |
| **File Formats** | JPEG/PNG for images, MP3/WAV for audio |
| **Hardware** | GPU recommended (CUDA) for fast processing |

## Development Features

### Custom Options

In the frontend, modify the `generateLipsync()` function:

```javascript
const options = {
    stillMode: false,        // Enable for head stability
    preprocess: 'resize',    // 'resize' or 'crop'
};
```

### Server Configuration

Edit `config.ini` to customize:

```ini
[model]
DEVICE=cuda              # or 'cpu'
BATCH_SIZE=1
PREPROCESS_MODE=resize
```

## Hardware Requirements

### Minimum
- CPU: 4-core processor
- RAM: 8 GB
- Storage: 10 GB for models + files
- Time: ~2-5 min per video

### Recommended
- CPU: 8+ core processor
- GPU: NVIDIA with 4GB+ VRAM (CUDA)
- RAM: 16+ GB
- Storage: 20 GB for models + files
- Time: ~30 sec - 2 min per video

## Next Steps

1. **Customize Frontend**: Modify `index.html` for your branding
2. **Add Authentication**: Secure the API endpoints
3. **Deploy**: Use Docker or cloud platform
4. **Scale**: Add job queue and multiple workers
5. **Monitor**: Add logging and analytics

## Common Workflows

### Quick Test
```bash
# Terminal 1: Start backend
python run_server.py

# Terminal 2: Quick API test
python test_backend.py --url http://localhost:5000
```

### Production Deployment
```bash
# Using Gunicorn (recommended)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using Docker
docker build -t lip-dubbing .
docker run -p 5000:5000 lip-dubbing
```

## File Locations

| Item | Path |
|------|------|
| Frontend | `index.html` |
| Backend Server | `app.py` |
| Model Wrapper | `sadtalker_predictor.py` |
| Uploads | `uploads/` |
| Generated Videos | `outputs/` |
| Models | `checkpoints/` |
| Logs | Console output |

## Support Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SadTalker GitHub](https://github.com/OpenTalker/SadTalker)
- [PyTorch Documentation](https://pytorch.org/docs/stable/index.html)
- [OpenCV Documentation](https://docs.opencv.org/)

## License

This project combines:
- SadTalker (MIT License)
- Flask (BSD License)
- Other open-source libraries (see requirements.txt)

---

**Last Updated:** February 5, 2026
**Status:** Ready for Production
