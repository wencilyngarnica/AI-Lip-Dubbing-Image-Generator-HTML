"""
Test suite for SadTalker Backend API
"""

import requests
import json
import time
from pathlib import Path


class BackendTester:
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
        self.job_id = None
    
    def test_health(self):
        """Test health endpoint"""
        print("\n[TEST] Health Check")
        try:
            response = requests.get(f'{self.base_url}/health')
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {str(e)}")
            return False
    
    def test_config(self):
        """Test config endpoint"""
        print("\n[TEST] Get Configuration")
        try:
            response = requests.get(f'{self.base_url}/api/config')
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {str(e)}")
            return False
    
    def test_list_jobs(self):
        """Test list jobs endpoint"""
        print("\n[TEST] List Jobs")
        try:
            response = requests.get(f'{self.base_url}/api/jobs')
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {str(e)}")
            return False
    
    def test_generate(self, image_path, audio_path):
        """Test generate endpoint"""
        print(f"\n[TEST] Generate Lip-Sync Video")
        print(f"Image: {image_path}")
        print(f"Audio: {audio_path}")
        
        try:
            if not Path(image_path).exists():
                print(f"Error: Image file not found: {image_path}")
                return False
            
            if not Path(audio_path).exists():
                print(f"Error: Audio file not found: {audio_path}")
                return False
            
            with open(image_path, 'rb') as img, open(audio_path, 'rb') as aud:
                files = {
                    'image': img,
                    'audio': aud
                }
                response = requests.post(
                    f'{self.base_url}/api/generate',
                    files=files
                )
            
            print(f"Status: {response.status_code}")
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            
            if response.status_code == 202:
                self.job_id = data.get('job_id')
                print(f"Job ID: {self.job_id}")
                return True
            
            return False
        
        except Exception as e:
            print(f"Error: {str(e)}")
            return False
    
    def test_status(self, job_id=None):
        """Test status endpoint"""
        jid = job_id or self.job_id
        if not jid:
            print("Error: No job ID provided")
            return False
        
        print(f"\n[TEST] Get Job Status")
        print(f"Job ID: {jid}")
        
        try:
            response = requests.get(f'{self.base_url}/api/status/{jid}')
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {str(e)}")
            return False
    
    def monitor_job(self, job_id=None, check_interval=2, max_checks=60):
        """Monitor job status until completion"""
        jid = job_id or self.job_id
        if not jid:
            print("Error: No job ID provided")
            return False
        
        print(f"\n[TEST] Monitor Job Status")
        print(f"Job ID: {jid}")
        print(f"Check interval: {check_interval}s, Max checks: {max_checks}")
        
        for i in range(max_checks):
            try:
                response = requests.get(f'{self.base_url}/api/status/{jid}')
                if response.status_code == 200:
                    data = response.json()
                    status = data.get('status')
                    progress = data.get('progress', 0)
                    print(f"[{i+1}/{max_checks}] Status: {status} | Progress: {progress}%")
                    
                    if status == 'completed':
                        print("✓ Job completed successfully!")
                        return True
                    elif status == 'failed':
                        print(f"✗ Job failed: {data.get('error')}")
                        return False
                    
                    time.sleep(check_interval)
                else:
                    print(f"Error: {response.status_code}")
                    return False
            
            except Exception as e:
                print(f"Error: {str(e)}")
                return False
        
        print("✗ Job did not complete within timeout period")
        return False
    
    def run_all_tests(self, image_path=None, audio_path=None):
        """Run all tests"""
        print("=" * 60)
        print("SadTalker Backend API Tests")
        print("=" * 60)
        
        results = {}
        
        # Basic tests
        results['health'] = self.test_health()
        results['config'] = self.test_config()
        results['list_jobs'] = self.test_list_jobs()
        
        # Generate test (if files provided)
        if image_path and audio_path:
            results['generate'] = self.test_generate(image_path, audio_path)
            
            if results['generate'] and self.job_id:
                results['status'] = self.test_status()
        
        # Summary
        print("\n" + "=" * 60)
        print("Test Results Summary")
        print("=" * 60)
        for test_name, passed in results.items():
            status = "✓ PASSED" if passed else "✗ FAILED"
            print(f"{test_name:20s} {status}")
        
        passed_count = sum(1 for v in results.values() if v)
        total_count = len(results)
        print(f"\nTotal: {passed_count}/{total_count} tests passed")
        print("=" * 60)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Test SadTalker Backend API')
    parser.add_argument('--url', default='http://localhost:5000', help='Base URL of the API')
    parser.add_argument('--image', help='Path to test image')
    parser.add_argument('--audio', help='Path to test audio')
    parser.add_argument('--job-id', help='Job ID to check status')
    parser.add_argument('--monitor', action='store_true', help='Monitor job status')
    
    args = parser.parse_args()
    
    tester = BackendTester(base_url=args.url)
    
    if args.job_id:
        tester.test_status(args.job_id)
        if args.monitor:
            tester.monitor_job(args.job_id)
    else:
        tester.run_all_tests(args.image, args.audio)


if __name__ == '__main__':
    main()
