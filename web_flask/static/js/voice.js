
// Voice Recorder Logic
document.addEventListener('DOMContentLoaded', () => {
    const micBtn = document.getElementById('mic-btn');
    const textarea = document.querySelector('textarea[name="content"]');

    if (!micBtn || !textarea) return;

    let mediaRecorder;
    let audioChunks = [];
    let isRecording = false;

    micBtn.addEventListener('click', async () => {
        if (!isRecording) {
            // Start Recording
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                audioChunks = [];

                mediaRecorder.ondataavailable = (event) => {
                    audioChunks.push(event.data);
                };

                mediaRecorder.onstop = async () => {
                    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' }); // or webm
                    // Send to backend
                    const formData = new FormData();
                    formData.append('file', audioBlob, 'recording.webm'); // Backend uses faster-whisper which handles webm

                    micBtn.classList.add('animate-pulse', 'text-orange-500');

                    try {
                        const response = await fetch('/proxy/transcribe', {
                            method: 'POST',
                            body: formData
                        });

                        if (response.ok) {
                            const result = await response.json();
                            const text = result.text;
                            // Append text to textarea
                            textarea.value = (textarea.value + " " + text).trim();
                        } else {
                            alert("Transcription failed.");
                        }
                    } catch (e) {
                        console.error(e);
                        alert("Error sending audio.");
                    } finally {
                        micBtn.classList.remove('animate-pulse', 'text-orange-500');
                        micBtn.classList.remove('text-red-500', 'bg-red-50');
                        micBtn.classList.add('text-gray-400', 'bg-gray-100');
                    }
                };

                mediaRecorder.start();
                isRecording = true;

                // UI feedback
                micBtn.classList.remove('text-gray-400', 'bg-gray-100');
                micBtn.classList.add('text-red-500', 'bg-red-50', 'animate-pulse');

            } catch (err) {
                console.error("Error accessing microphone:", err);
                alert("Could not access microphone.");
            }
        } else {
            // Stop Recording
            mediaRecorder.stop();
            isRecording = false;
        }
    });
});
