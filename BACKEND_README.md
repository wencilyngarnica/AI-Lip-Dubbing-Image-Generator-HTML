# SadTalker Lip Dubbing Backend Setup Guide

## Overview
This is a Flask-based backend API for the AI Lip Dubbing application using SadTalker. It processes images and audio files to generate lip-synced videos.

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- CUDA toolkit (optional, for GPU acceleration)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Download SadTalker Checkpoints

The models are required for the application to work. You have two options:

#### Option A: Automatic Download (Recommended)
The application will attempt to download models automatically on first run.

#### Option B: Manual Download
1. Download pretrained models from:
   - [SadTalker GitHub Releases](https://github.com/OpenTalker/SadTalker)

2. Extract and place in the `checkpoints/` directory:
```
checkpoints/
├── face_detection/
├── face_alignment/
├── audio_encoder/
└── generator/
```

## Running the Backend

### Start the Server

```bash
python run_server.py
```

Or with custom options:

```bash
python run_server.py --host localhost --port 5000 --debug
```

### Available Arguments

- `--host`: Host address (default: 0.0.0.0)
- `--port`: Port number (default: 5000)
- `--debug`: Enable debug mode
- `--device`: Device type - 'cpu' or 'cuda' (default: cuda)

## API Endpoints

### 1. Health Check
```
GET /health
```
Check if the server is running.

**Response:**
```json
{
  "status": "ok",
  "service": "SadTalker Lip Dubbing Service",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

### 2. Configuration
```
GET /api/config
```
Get API configuration and supported formats.

**Response:**
```json
{
  "max_file_size_mb": 100,
  "allowed_image_formats": ["png", "jpg", "jpeg", "bmp", "gif"],
  "allowed_audio_formats": ["wav", "mp3", "m4a", "aac", "flac"],
  "service": "SadTalker Lip Dubbing"
}
```

### 3. Generate Lip-Synced Video
```
POST /api/generate
```
Submit an image and audio file for processing.

**Request:**
- Form Data:
  - `image`: Image file (required)
  - `audio`: Audio file (required)
  - `still_mode`: Boolean, disable head movement (optional, default: false)

**Response:**
```json
{
  "job_id": "job_1",
  "status": "queued",
  "message": "Video generation started"
}
```

Status Code: 202 (Accepted)

### 4. Check Job Status
```
GET /api/status/<job_id>
```
Get the status of a processing job.

**Response (Processing):**
```json
{
  "job_id": "job_1",
  "status": "processing",
  "progress": 50,
  "created_at": "2024-01-15T10:30:45.123456"
}
```

**Response (Completed):**
```json
{
  "job_id": "job_1",
  "status": "completed",
  "progress": 100,
  "output_file": "outputs/20240115_103045_output.mp4",
  "created_at": "2024-01-15T10:30:45.123456"
}
```

**Response (Failed):**
```json
{
  "job_id": "job_1",
  "status": "failed",
  "progress": 30,
  "error": "Error message",
  "created_at": "2024-01-15T10:30:45.123456"
}
```

### 5. Download Generated Video
```
GET /api/download/<job_id>
```
Download the generated video file.

**Response:**
- Binary MP4 video file

### 6. List All Jobs
```
GET /api/jobs
```
Get a list of all processing jobs.

**Response:**
```json
{
  "total_jobs": 2,
  "jobs": [
    {
      "job_id": "job_1",
      "status": "completed",
      "progress": 100,
      "created_at": "2024-01-15T10:30:45.123456"
    },
    {
      "job_id": "job_2",
      "status": "processing",
      "progress": 45,
      "created_at": "2024-01-15T10:35:20.123456"
    }
  ]
}
```

## Supported Formats

### Image Formats
- PNG
- JPG/JPEG
- BMP
- GIF

### Audio Formats
- WAV
- MP3
- M4A
- AAC
- FLAC

## File Size Limits
- Maximum file size: 100 MB

## Job States

1. **queued**: Job is waiting to be processed
2. **processing**: Job is currently being processed
3. **completed**: Job finished successfully
4. **failed**: Job encountered an error

## Error Handling

### Common Errors

**400 - Bad Request**
```json
{"error": "Missing image or audio file"}
```

**404 - Not Found**
```json
{"error": "Job not found"}
```

**500 - Internal Server Error**
```json
{"error": "Internal server error: <error_details>"}
```

## Performance Tips

1. **Use GPU**: Ensure CUDA is properly installed for GPU acceleration
2. **Image Resolution**: Optimal input image size is 512x512 to 1024x1024
3. **Audio Quality**: Higher quality audio produces better results
4. **File Format**: Use MP3 or WAV for best compatibility

## Troubleshooting

### GPU Not Detected
```bash
# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"
```

### Port Already in Use
```bash
# Use a different port
python run_server.py --port 5001
```

### Memory Issues
- Reduce image resolution
- Use CPU mode instead of GPU
- Process jobs sequentially instead of parallel

## Environment Variables

```bash
# Set device
export PYTORCH_CUDA_ALLOC_CONF=device_type:CUDA

# Set log level
export LOG_LEVEL=INFO
```

## Integration with Frontend

Update your frontend's API calls to point to:
```
http://localhost:5000/api/generate
```

## Development

### Running Tests
```bash
python -m pytest tests/
```

### Code Structure
```
├── app.py                    # Flask application
├── sadtalker_predictor.py   # SadTalker model wrapper
├── run_server.py            # Server startup script
├── requirements.txt         # Python dependencies
├── config.ini              # Configuration file
├── uploads/                # Uploaded files
├── outputs/                # Generated videos
└── checkpoints/            # Model checkpoints
```

## License
This project uses SadTalker which is under the MIT License.

## References
- [SadTalker GitHub](https://github.com/OpenTalker/SadTalker)
- [Flask Documentation](https://flask.palletsprojects.com/)
