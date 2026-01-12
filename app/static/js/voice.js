
// Voice Recorder Logic
document.addEventListener('DOMContentLoaded', () => {
    const micBtn = document.getElementById('mic-btn');
    const micIcon = document.getElementById('mic-icon');
    const micSpinner = document.getElementById('mic-spinner');

    // Inputs to disable
    const textarea = document.querySelector('textarea[name="content"]');
    const submitBtn = document.querySelector('button[type="submit"]');
    const clearBtn = document.querySelector('button[title="Clear Text"]');
    const authorInputs = document.querySelectorAll('input[name="author"]');

    if (!micBtn || !textarea) return;

    let mediaRecorder;
    let audioChunks = [];
    let isRecording = false;

    // Helper to toggle UI state
    const setUIState = (state) => {
        if (state === 'recording') {
            // Button: Solid Red, Pulsing
            micBtn.className = "p-4 rounded-full shadow-lg border border-red-500 bg-red-600 text-white animate-pulse ring-4 ring-red-200 scale-110 transition-all";

            // Icons
            micIcon.classList.remove('hidden');
            micSpinner.classList.add('hidden');

            // Disable Inputs
            textarea.disabled = true;
            textarea.classList.add('opacity-50', 'bg-gray-100');
            submitBtn.disabled = true;
            if (clearBtn) clearBtn.disabled = true;
            authorInputs.forEach(i => i.disabled = true);

        } else if (state === 'processing') {
            // Button: Yellow/Orange, Spinner
            micBtn.className = "p-4 rounded-full shadow-sm border border-yellow-300 bg-yellow-50 text-yellow-600 transition-all cursor-wait";
            micBtn.classList.remove('animate-pulse'); // Stop pulsing? Or keep it? Let's stop.

            // Icons
            micIcon.classList.add('hidden');
            micSpinner.classList.remove('hidden');

            // Keep Inputs Disabled
            textarea.disabled = true;
            submitBtn.disabled = true;

        } else {
            // Idle (Default)
            micBtn.className = "p-4 rounded-full bg-gray-100 text-gray-500 active:bg-gray-200 transition-all shadow-sm border border-gray-200 hover:scale-105 cursor-pointer";

            // Icons
            micIcon.classList.remove('hidden');
            micSpinner.classList.add('hidden');

            // Enable Inputs
            textarea.disabled = false;
            textarea.classList.remove('opacity-50', 'bg-gray-100');
            submitBtn.disabled = false;
            if (clearBtn) clearBtn.disabled = false;
            authorInputs.forEach(i => i.disabled = false);

            // Focus back on text
            textarea.focus();
        }
    };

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
                    // State: Processing
                    setUIState('processing');

                    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                    const formData = new FormData();
                    formData.append('file', audioBlob, 'recording.wav');

                    try {
                        const response = await fetch('/transcribe', {
                            method: 'POST',
                            body: formData
                        });

                        if (response.ok) {
                            const result = await response.json();
                            const text = result.text;
                            // Append text to textarea safely
                            textarea.value = (textarea.value + " " + text).trim();
                        } else {
                            console.error("Transcription failed", response);
                            // Maybe add a visual error shake?
                        }
                    } catch (e) {
                        console.error(e);
                        alert("Error sending audio.");
                    } finally {
                        // State: Idle
                        setUIState('idle');
                    }
                };

                mediaRecorder.start();
                isRecording = true;
                setUIState('recording');

            } catch (err) {
                console.error("Error accessing microphone:", err);
                alert("Could not access microphone. Ensure HTTPS is enabled.");
                setUIState('idle');
            }
        } else {
            // Stop Recording
            mediaRecorder.stop();
            isRecording = false;

            // Stop all audio tracks to release the microphone (remove red dot)
            if (mediaRecorder.stream) {
                mediaRecorder.stream.getTracks().forEach(track => track.stop());
            }
        }
    });
});
