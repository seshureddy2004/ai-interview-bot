console.log('✅ Interview.js loaded');

let mediaRecorder;
let recordedChunks = [];
let startTime;
let timerInterval;
let isRecording = false;
const sessionId = generateSessionId();

console.log('📍 Session ID:', sessionId);

// ============================================
// CAMERA & RECORDING
// ============================================

async function startRecording() {
    try {
        console.log('🎬 Requesting camera permission...');

        const stream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: 1280 },
                height: { ideal: 720 },
                facingMode: 'user'
            },
            audio: true
        });

        console.log('✅ Camera permission granted');

        const videoElement = document.getElementById('videoFeed');
        videoElement.srcObject = stream;

        const mimeType = getSupportedMimeType();
        console.log('🎥 MIME type:', mimeType);

        if (!mimeType) {
            throw new Error('No supported video codec found');
        }

        mediaRecorder = new MediaRecorder(stream, { mimeType });
        recordedChunks = [];

        mediaRecorder.ondataavailable = (event) => {
            console.log('📦 Data chunk:', event.data.size, 'bytes');
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        };

        mediaRecorder.onstop = () => {
            console.log('⏹ Recording stopped, processing...');
            handleRecordingStop();
        };

        mediaRecorder.start();
        isRecording = true;

        startTime = Date.now();
        timerInterval = setInterval(updateTimer, 100);

        updateUIForRecording();

        console.log('✅ Recording started successfully');

    } catch (error) {
        console.error('❌ Camera error:', error);
        alert('❌ Camera Error: ' + error.message + '\n\nMake sure you:\n1. Allow camera access\n2. Have a working camera\n3. Use HTTPS or localhost');
    }
}

function stopRecording() {
    if (!mediaRecorder || !isRecording) {
        console.warn('⚠️ No active recording');
        return;
    }

    console.log('⏹ Stopping recording...');
    mediaRecorder.stop();
    isRecording = false;

    const stream = document.getElementById('videoFeed').srcObject;
    if (stream) {
        stream.getTracks().forEach(track => {
            console.log('🎥 Stopping track:', track.kind);
            track.stop();
        });
    }

    clearInterval(timerInterval);

    document.getElementById('startBtn').disabled = false;
    document.getElementById('stopBtn').disabled = true;
    document.getElementById('recordingIndicator').style.display = 'none';
    document.getElementById('recordingStatus').innerHTML = '<span class="badge badge-waiting">Processing</span>';

    console.log('✅ Recording stopped');
}

function updateUIForRecording() {
    document.getElementById('startBtn').disabled = true;
    document.getElementById('stopBtn').disabled = false;
    document.getElementById('recordingStatus').innerHTML = '<span class="badge" style="background: #fee2e2; color: #dc2626;">🔴 Recording</span>';
    document.getElementById('recordingIndicator').style.display = 'block';
}

// ============================================
// UPLOAD & PROCESSING
// ============================================

async function handleRecordingStop() {
    const blob = new Blob(recordedChunks, { type: 'video/mp4' });
    recordedChunks = [];

    console.log('📦 Video blob created:', (blob.size / (1024 * 1024)).toFixed(2), 'MB');

    updateProgress(20);
    document.getElementById('progressText').textContent = '📤 Uploading video...';

    try {
        const formData = new FormData();
        formData.append('file', blob, `${sessionId}.mp4`);

        console.log('🚀 Uploading to server...');

        const response = await fetch('http://localhost:8000/api/upload-video', {
            method: 'POST',
            body: formData
        });

        console.log('📡 Response status:', response.status);

        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ Error response:', errorText);
            throw new Error('Upload failed: ' + response.statusText);
        }

        updateProgress(50);
        document.getElementById('progressText').textContent = '🤖 AI analyzing video...';

        const result = await response.json();

        console.log('✅ Analysis complete:', result);

        updateProgress(85);
        document.getElementById('progressText').textContent = '📊 Generating report...';

        setTimeout(() => {
            updateProgress(100);
            document.getElementById('progressText').textContent = '✅ Complete!';
            showResults(result);
        }, 1000);

    } catch (error) {
        console.error('❌ Error:', error);
        document.getElementById('progressText').textContent = '❌ Error: ' + error.message;
        alert('❌ Error: ' + error.message);
        updateProgress(0);
    }
}

// ============================================
// TIMER & PROGRESS
// ============================================

function updateTimer() {
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    const minutes = Math.floor(elapsed / 60);
    const seconds = elapsed % 60;

    document.getElementById('timer').textContent =
        `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}

function updateProgress(percent) {
    document.getElementById('progressFill').style.width = percent + '%';
}

// ============================================
// RESULTS DISPLAY
// ============================================

function showResults(data) {
    const modal = document.getElementById('resultsModal');
    const container = document.getElementById('resultsContainer');

    const perfScore = data.report?.ai_analysis?.performance_score || 75;
    const eyeContact = (data.report?.gesture_analysis?.eye_contact_score || 0).toFixed(1);
    const handMove = (data.report?.gesture_analysis?.hand_movement_score || 0).toFixed(1);
    const posture = (data.report?.gesture_analysis?.posture_score || 0).toFixed(1);
    const engagement = (data.report?.gesture_analysis?.overall_engagement * 100 || 0).toFixed(1);

    const rawAnalysis = data.report?.ai_analysis?.raw_analysis || 'Analysis pending...';
    const recommendations = data.report?.ai_analysis?.recommendations || ['Practice', 'Improve'];

    const scoreEmoji = perfScore >= 85 ? '🌟' : perfScore >= 70 ? '👍' : '💪';

    container.innerHTML = `
        <div>
            <h2 style="color: #1f2937; text-align: center; font-size: 32px; font-weight: 800; margin-bottom: 10px;">
                ✅ Interview Complete
            </h2>
            <p style="text-align: center; color: #64748b; margin-bottom: 30px; font-size: 13px;">
                Session ID: <strong style="color: #6366f1;">${data.session_id}</strong>
            </p>

            <div style="background: linear-gradient(135deg, #6366f1 0%, #ec4899 50%, #f59e0b 100%); color: white; padding: 50px; border-radius: 20px; text-align: center; margin-bottom: 30px; box-shadow: 0 20px 50px rgba(99, 102, 241, 0.3);">
                <h3 style="font-size: 14px; opacity: 0.9; margin-bottom: 10px; font-weight: 600; letter-spacing: 1px; text-transform: uppercase;">Overall Performance</h3>
                <p style="font-size: 72px; margin: 0; font-weight: 900; line-height: 1;">${perfScore.toFixed(1)}</p>
                <p style="margin: 15px 0 0 0; font-size: 16px; opacity: 0.95;">${scoreEmoji} ${getPerfScoreRating(perfScore)}</p>
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 30px;">
                <div style="background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); padding: 24px; border-radius: 16px; border-left: 5px solid #3b82f6;">
                    <h4 style="color: #1e40af; margin-bottom: 12px; font-size: 12px; font-weight: 800; text-transform: uppercase;">👁️ Eye Contact</h4>
                    <p style="color: #1e40af; font-size: 32px; margin: 0; font-weight: 900;">${eyeContact}%</p>
                </div>

                <div style="background: linear-gradient(135deg, #fdf2f8 0%, #fbcfe8 100%); padding: 24px; border-radius: 16px; border-left: 5px solid #ec4899;">
                    <h4 style="color: #831843; margin-bottom: 12px; font-size: 12px; font-weight: 800; text-transform: uppercase;">🖐️ Hand Gestures</h4>
                    <p style="color: #831843; font-size: 32px; margin: 0; font-weight: 900;">${handMove}%</p>
                </div>

                <div style="background: linear-gradient(135deg, #fffbeb 0%, #fde68a 100%); padding: 24px; border-radius: 16px; border-left: 5px solid #f59e0b;">
                    <h4 style="color: #78350f; margin-bottom: 12px; font-size: 12px; font-weight: 800; text-transform: uppercase;">🧍 Posture</h4>
                    <p style="color: #78350f; font-size: 32px; margin: 0; font-weight: 900;">${posture}%</p>
                </div>

                <div style="background: linear-gradient(135deg, #f0fdf4 0%, #bbf7d0 100%); padding: 24px; border-radius: 16px; border-left: 5px solid #10b981;">
                    <h4 style="color: #065f46; margin-bottom: 12px; font-size: 12px; font-weight: 800; text-transform: uppercase;">⚡ Engagement</h4>
                    <p style="color: #065f46; font-size: 32px; margin: 0; font-weight: 900;">${engagement}%</p>
                </div>
            </div>

            <div style="background: #f8fafc; padding: 24px; border-radius: 16px; margin-bottom: 25px; border: 2px solid rgba(99, 102, 241, 0.2);">
                <h4 style="color: #1f2937; margin-bottom: 16px; font-size: 14px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.8px;">🤖 AI Analysis</h4>
                <div style="background: white; padding: 18px; border-radius: 12px; border-left: 4px solid #6366f1; max-height: 250px; overflow-y: auto;">
                    <p style="color: #374151; font-size: 13px; line-height: 1.8; margin: 0; white-space: pre-wrap; word-break: break-word;">
                        ${rawAnalysis}
                    </p>
                </div>
            </div>

            <div style="background: #f8fafc; padding: 24px; border-radius: 16px; margin-bottom: 25px; border: 2px solid rgba(245, 158, 11, 0.2);">
                <h4 style="color: #1f2937; margin-bottom: 16px; font-size: 14px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.8px;">💡 Recommendations</h4>
                <ul style="list-style: none; padding: 0; margin: 0;">
                    ${recommendations.slice(0, 3).map((rec) => `
                        <li style="padding: 12px 0; border-bottom: 1px solid #e2e8f0; display: flex; gap: 12px; align-items: flex-start;">
                            <span style="color: #f59e0b; font-weight: 900; flex-shrink: 0;">→</span>
                            <span style="color: #374151; font-size: 13px; font-weight: 500;">${rec}</span>
                        </li>
                    `).join('')}
                </ul>
            </div>

            <div style="display: flex; gap: 12px; margin-top: 30px;">
                <button onclick="downloadResults('${JSON.stringify(data).replace(/"/g, '&quot;')}')" style="flex: 1; padding: 14px 20px; background: linear-gradient(135deg, #6366f1, #4f46e5); color: white; border: none; border-radius: 12px; cursor: pointer; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px;">
                    📥 Download Report
                </button>
                <button onclick="restartInterview()" style="flex: 1; padding: 14px 20px; background: linear-gradient(135deg, #ec4899, #db2777); color: white; border: none; border-radius: 12px; cursor: pointer; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px;">
                    🔄 Start Again
                </button>
            </div>

            <button onclick="closeModal()" style="width: 100%; padding: 12px; margin-top: 15px; background: #e2e8f0; color: #374151; border: none; border-radius: 10px; cursor: pointer; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px;">
                Close
            </button>
        </div>
    `;

    modal.style.display = 'flex';
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

function getPerfScoreRating(score) {
    if (score >= 85) return 'Excellent Performance';
    if (score >= 70) return 'Good Performance';
    if (score >= 55) return 'Average - Room for Improvement';
    return 'Keep Practicing';
}

function downloadResults(dataStr) {
    try {
        const data = JSON.parse(dataStr.replace(/&quot;/g, '"'));
        const element = document.createElement('a');
        const jsonString = JSON.stringify(data, null, 2);
        element.setAttribute('href', 'data:text/json;charset=utf-8,' + encodeURIComponent(jsonString));
        element.setAttribute('download', `interview_results_${sessionId}.json`);
        element.style.display = 'none';
        document.body.appendChild(element);
        element.click();
        document.body.removeChild(element);
        console.log('✅ Report downloaded');
    } catch (error) {
        alert('Error downloading results: ' + error.message);
    }
}

function closeModal() {
    document.getElementById('resultsModal').style.display = 'none';
}

function restartInterview() {
    location.reload();
}

function getSupportedMimeType() {
    const types = [
        'video/mp4;codecs="avc1.42E01E"',
        'video/mp4',
        'video/webm;codecs="vp8,opus"',
        'video/webm;codecs="vp9,opus"',
        'video/webm',
    ];

    for (let type of types) {
        if (MediaRecorder.isTypeSupported(type)) {
            console.log('✅ Using mime type:', type);
            return type;
        }
    }
    console.warn('⚠️ No supported mime type, using default');
    return 'video/mp4';
}

function generateSessionId() {
    return 'session_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
}

console.log('🎯 Interview page fully loaded');