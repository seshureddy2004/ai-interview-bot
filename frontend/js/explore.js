console.log('✅ Explore.js loaded');

const videoInput = document.getElementById('videoInput');

if (videoInput) {
    videoInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        console.log('📥 Uploading video:', file.name);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('http://localhost:8000/api/upload-video', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Upload failed: ' + response.statusText);
            }

            const data = await response.json();
            console.log('✅ Analysis complete:', data);

            // Show results
            const score = data.report?.ai_analysis?.performance_score || 75;
            alert(`✅ Interview Analysis Complete!\n\nPerformance Score: ${score.toFixed(1)}/100\n\nSession ID: ${data.session_id}`);

        } catch (error) {
            console.error('❌ Error:', error);
            alert('❌ Error: ' + error.message);
        }
    });
}