// Settings Page JavaScript
document.addEventListener('DOMContentLoaded', () => {
    // Update range slider values
    const rateSlider = document.getElementById('tts-voice-rate');
    const rateValue = document.getElementById('rate-value');
    const volumeSlider = document.getElementById('tts-voice-volume');
    const volumeValue = document.getElementById('volume-value');

    if (rateSlider && rateValue) {
        rateSlider.addEventListener('input', () => {
            rateValue.textContent = rateSlider.value;
        });
    }

    if (volumeSlider && volumeValue) {
        volumeSlider.addEventListener('input', () => {
            volumeValue.textContent = volumeSlider.value;
        });
    }

    // Save settings
    const saveSettingsBtn = document.getElementById('save-settings');
    if (saveSettingsBtn) {
        saveSettingsBtn.addEventListener('click', async () => {
            const settings = {
                tts_voice_gender: document.getElementById('tts-voice-gender').value,
                tts_voice_rate: parseInt(document.getElementById('tts-voice-rate').value),
                tts_voice_volume: parseFloat(document.getElementById('tts-voice-volume').value),
                speech_language: document.getElementById('speech-language').value,
                wake_word_enabled: document.getElementById('wake-word-enabled').checked,
                wake_word: document.getElementById('wake-word').value,
                theme: document.getElementById('theme').value,
                notifications_enabled: document.getElementById('notifications-enabled').checked
            };

            try {
                const response = await fetch('/api/settings', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(settings)
                });

                const result = await response.json();

                if (result.success) {
                    alert('Settings saved successfully!');
                } else {
                    alert('Error saving settings: ' + result.message);
                }
            } catch (error) {
                console.error('Error saving settings:', error);
                alert('Error saving settings. Please try again.');
            }
        });
    }
});
