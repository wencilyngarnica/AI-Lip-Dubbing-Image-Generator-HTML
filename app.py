import os
import json
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import threading
from pathlib import Path
import logging
import traceback
from datetime import datetime
from sadtalker_predictor import SadTalkerPredictor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Flask app setup
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}
ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'm4a', 'aac', 'flac'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

# Create folders
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
Path(OUTPUT_FOLDER).mkdir(parents=True, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Initialize SadTalker predictor
logger.info("Initializing SadTalker predictor...")
sadtalker = SadTalkerPredictor(checkpoint_dir='checkpoints')

# Job tracking
jobs = {}
job_counter = 0


def allowed_file(filename, allowed_extensions):
    """Check if file has allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def process_lipsync(job_id, image_path, audio_path, output_path):
    """Process lip sync in background thread."""
    try:
        logger.info(f"[Job {job_id}] Starting processing...")
        jobs[job_id]['status'] = 'processing'
        jobs[job_id]['progress'] = 10
        
        success = sadtalker.generate_lipsync_video(
            image_path=image_path,
            audio_path=audio_path,
            output_path=output_path,
            still_mode=False,
            preprocess='resize'
        )
        
        if success:
            jobs[job_id]['status'] = 'completed'
            jobs[job_id]['progress'] = 100
            jobs[job_id]['output_file'] = output_path
            logger.info(f"[Job {job_id}] Completed successfully")
        else:
            jobs[job_id]['status'] = 'failed'
            jobs[job_id]['error'] = 'Failed to generate video'
            logger.error(f"[Job {job_id}] Failed to generate video")
            
    except Exception as e:
        jobs[job_id]['status'] = 'failed'
        jobs[job_id]['error'] = str(e)
        logger.error(f"[Job {job_id}] Error: {str(e)}\n{traceback.format_exc()}")


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'service': 'SadTalker Lip Dubbing Service',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/generate', methods=['POST'])
def generate_lipsync():
    """Generate lip-synced video from image and audio."""
    try:
        global job_counter
        
        # Check if files are present in request
        if 'image' not in request.files or 'audio' not in request.files:
            return jsonify({'error': 'Missing image or audio file'}), 400
        
        image_file = request.files['image']
        audio_file = request.files['audio']
        
        # Check if files are selected
        if image_file.filename == '' or audio_file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        # Validate file extensions
        if not allowed_file(image_file.filename, ALLOWED_IMAGE_EXTENSIONS):
            return jsonify({'error': f'Image file must be one of: {", ".join(ALLOWED_IMAGE_EXTENSIONS)}'}), 400
        
        if not allowed_file(audio_file.filename, ALLOWED_AUDIO_EXTENSIONS):
            return jsonify({'error': f'Audio file must be one of: {", ".join(ALLOWED_AUDIO_EXTENSIONS)}'}), 400
        
        # Save uploaded files
        image_filename = secure_filename(image_file.filename)
        audio_filename = secure_filename(audio_file.filename)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        image_filename = f"{timestamp}_{image_filename}"
        audio_filename = f"{timestamp}_{audio_filename}"
        
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
        
        image_file.save(image_path)
        audio_file.save(audio_path)
        
        logger.info(f"Files saved: {image_path}, {audio_path}")
        
        # Create output path
        job_counter += 1
        job_id = f"job_{job_counter}"
        output_filename = f"{timestamp}_output.mp4"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # Create job record
        jobs[job_id] = {
            'status': 'queued',
            'progress': 0,
            'image_file': image_filename,
            'audio_file': audio_filename,
            'output_file': None,
            'error': None,
            'created_at': datetime.now().isoformat()
        }
        
        # Get optional parameters
        still_mode = request.form.get('still_mode', 'false').lower() == 'true'
        
        # Start processing in background thread
        thread = threading.Thread(
            target=process_lipsync,
            args=(job_id, image_path, audio_path, output_path)
        )
        thread.daemon = True
        thread.start()
        
        logger.info(f"[{job_id}] Job created and queued")
        
        return jsonify({
            'job_id': job_id,
            'status': 'queued',
            'message': 'Video generation started'
        }), 202
        
    except Exception as e:
        logger.error(f"Error in /api/generate: {str(e)}\n{traceback.format_exc()}")
        return jsonify({'error': 'Internal server error: ' + str(e)}), 500


@app.route('/api/status/<job_id>', methods=['GET'])
def get_status(job_id):
    """Get status of a processing job."""
    try:
        if job_id not in jobs:
            return jsonify({'error': 'Job not found'}), 404
        
        job = jobs[job_id]
        response = {
            'job_id': job_id,
            'status': job['status'],
            'progress': job['progress'],
            'created_at': job['created_at']
        }
        
        if job['status'] == 'completed':
            response['output_file'] = job['output_file']
        elif job['status'] == 'failed':
            response['error'] = job['error']
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Error in /api/status: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/download/<job_id>', methods=['GET'])
def download_output(job_id):
    """Download generated video."""
    try:
        if job_id not in jobs:
            return jsonify({'error': 'Job not found'}), 404
        
        job = jobs[job_id]
        
        if job['status'] != 'completed':
            return jsonify({'error': f'Job is {job["status"]}, cannot download'}), 400
        
        output_path = job['output_file']
        
        if not os.path.exists(output_path):
            return jsonify({'error': 'Output file not found'}), 404
        
        return send_file(
            output_path,
            mimetype='video/mp4',
            as_attachment=True,
            download_name=os.path.basename(output_path)
        )
        
    except Exception as e:
        logger.error(f"Error in /api/download: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List all jobs."""
    try:
        jobs_list = [
            {
                'job_id': job_id,
                'status': job['status'],
                'progress': job['progress'],
                'created_at': job['created_at']
            }
            for job_id, job in jobs.items()
        ]
        
        return jsonify({
            'total_jobs': len(jobs_list),
            'jobs': jobs_list
        }), 200
        
    except Exception as e:
        logger.error(f"Error in /api/jobs: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get API configuration and limits."""
    return jsonify({
        'max_file_size_mb': MAX_FILE_SIZE / (1024 * 1024),
        'allowed_image_formats': list(ALLOWED_IMAGE_EXTENSIONS),
        'allowed_audio_formats': list(ALLOWED_AUDIO_EXTENSIONS),
        'service': 'SadTalker Lip Dubbing'
    }), 200


if __name__ == '__main__':
    logger.info("Starting SadTalker Flask API server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
