let mediaRecorder;
let audioChunks = [];
let isRecording = false;

const recordBtn = document.getElementById('recordBtn');
const playPauseBtn = document.getElementById('playPauseBtn');
const stopBtn = document.getElementById('stopBtn');
const volumeSlider = document.getElementById('volumeSlider');
const volumeValue = document.getElementById('volumeValue');
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const transcript = document.getElementById('transcript');
const detectedLanguage = document.getElementById('detectedLanguage');
const currentSong = document.getElementById('currentSong');
const searchResults = document.getElementById('searchResults');
const musicLibrary = document.getElementById('musicLibrary');
const statusMessage = document.getElementById('statusMessage');
const audioLevel = document.querySelector('.level-bar');

async function initializeApp() {
    try {
        // Check if we're on localhost or HTTPS
        const isLocalhost = window.location.hostname === 'localhost' || 
                          window.location.hostname === '127.0.0.1' ||
                          window.location.hostname === '';
        
        if (!isLocalhost && window.location.protocol !== 'https:') {
            showStatus('Please access this page via http://localhost:5000 for microphone access', 'error');
            console.error('Microphone requires localhost or HTTPS');
        }
        
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        
        mediaRecorder = new MediaRecorder(stream);
        
        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };
        
        mediaRecorder.onstop = async () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
            audioChunks = [];
            await processAudio(audioBlob);
        };
        
        const audioContext = new AudioContext();
        const analyser = audioContext.createAnalyser();
        const microphone = audioContext.createMediaStreamSource(stream);
        microphone.connect(analyser);
        
        analyser.fftSize = 256;
        const bufferLength = analyser.frequencyBinCount;
        const dataArray = new Uint8Array(bufferLength);
        
        function updateLevel() {
            if (isRecording) {
                analyser.getByteFrequencyData(dataArray);
                const average = dataArray.reduce((a, b) => a + b) / bufferLength;
                const percentage = (average / 255) * 100;
                audioLevel.style.width = percentage + '%';
                requestAnimationFrame(updateLevel);
            } else {
                audioLevel.style.width = '0%';
            }
        }
        
        recordBtn.addEventListener('click', () => {
            if (!isRecording) {
                startRecording();
                updateLevel();
            } else {
                stopRecording();
            }
        });
        
    } catch (error) {
        console.error('Error accessing microphone:', error);
        
        // Provide more specific error messages
        if (error.name === 'NotAllowedError') {
            showStatus('Microphone access denied. Please allow microphone access and refresh.', 'error');
        } else if (error.name === 'NotFoundError') {
            showStatus('No microphone found. Please connect a microphone.', 'error');
        } else if (error.name === 'NotReadableError') {
            showStatus('Microphone is in use by another application.', 'error');
        } else if (error.name === 'TypeError' || !navigator.mediaDevices) {
            showStatus('Please start the Flask server and access via http://localhost:5000', 'error');
            recordBtn.querySelector('.btn-text').textContent = 'Start Server First';
        } else {
            showStatus('Cannot access microphone. Use http://localhost:5000', 'error');
        }
        
        // Disable record button but show helpful message
        recordBtn.disabled = true;
    }
}

function startRecording() {
    audioChunks = [];
    mediaRecorder.start();
    isRecording = true;
    recordBtn.classList.add('recording');
    recordBtn.querySelector('.btn-text').textContent = 'Recording...';
    transcript.textContent = '';
    detectedLanguage.textContent = '';
}

function stopRecording() {
    mediaRecorder.stop();
    isRecording = false;
    recordBtn.classList.remove('recording');
    recordBtn.querySelector('.btn-text').textContent = 'Press to Record';
}

async function processAudio(audioBlob) {
    try {
        showStatus('Processing voice command...', 'info');
        
        const reader = new FileReader();
        reader.readAsDataURL(audioBlob);
        
        reader.onloadend = async () => {
            const base64Audio = reader.result;
            
            const response = await fetch('/api/process_voice', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ audio: base64Audio })
            });
            
            const result = await response.json();
            
            if (result.success) {
                transcript.textContent = result.transcript || 'No transcript available';
                detectedLanguage.textContent = `Language: ${result.language || 'Unknown'}`;
                
                if (result.playing) {
                    currentSong.textContent = result.song || 'Unknown song';
                    playPauseBtn.disabled = false;
                    stopBtn.disabled = false;
                    showStatus('Playing: ' + result.song, 'success');
                } else {
                    showStatus(result.error || 'Song not found', 'error');
                }
            } else {
                showStatus(result.error || 'Processing failed', 'error');
            }
        };
    } catch (error) {
        console.error('Error processing audio:', error);
        showStatus('Error processing audio', 'error');
    }
}

playPauseBtn.addEventListener('click', async () => {
    const isPlaying = playPauseBtn.querySelector('.play-icon').style.display !== 'none';
    const action = isPlaying ? 'pause' : 'resume';
    
    const response = await fetch('/api/control', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action })
    });
    
    if (response.ok) {
        playPauseBtn.querySelector('.play-icon').style.display = isPlaying ? 'none' : 'block';
        playPauseBtn.querySelector('.pause-icon').style.display = isPlaying ? 'block' : 'none';
    }
});

stopBtn.addEventListener('click', async () => {
    const response = await fetch('/api/control', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'stop' })
    });
    
    if (response.ok) {
        currentSong.textContent = 'No song playing';
        playPauseBtn.disabled = true;
        stopBtn.disabled = true;
        playPauseBtn.querySelector('.play-icon').style.display = 'block';
        playPauseBtn.querySelector('.pause-icon').style.display = 'none';
    }
});

volumeSlider.addEventListener('input', async (e) => {
    const volume = e.target.value;
    volumeValue.textContent = volume + '%';
    
    await fetch('/api/volume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ volume: parseInt(volume) })
    });
});

searchBtn.addEventListener('click', async () => {
    const query = searchInput.value.trim();
    if (!query) return;
    
    const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
    const data = await response.json();
    
    if (data.success && data.results.length > 0) {
        displaySearchResults(data.results);
    } else {
        searchResults.innerHTML = '<p>No results found</p>';
        searchResults.classList.add('active');
    }
});

searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        searchBtn.click();
    }
});

function displaySearchResults(results) {
    searchResults.innerHTML = '<h3>Search Results</h3>';
    
    results.forEach(result => {
        const item = document.createElement('div');
        item.className = 'result-item';
        item.innerHTML = `
            <div class="song-info">
                <div class="song-title">${result.original || result.romanized}</div>
                <div class="song-language">${result.language}</div>
            </div>
            <button class="play-btn" onclick="playSong('${result.romanized || result.original}', '${result.language}')">Play</button>
        `;
        searchResults.appendChild(item);
    });
    
    searchResults.classList.add('active');
}

async function playSong(song, language) {
    const response = await fetch('/api/play', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ song, language })
    });
    
    const result = await response.json();
    
    if (result.success) {
        currentSong.textContent = song;
        playPauseBtn.disabled = false;
        stopBtn.disabled = false;
        showStatus('Playing: ' + song, 'success');
    } else {
        showStatus('Failed to play song', 'error');
    }
}

async function loadLibrary() {
    try {
        const response = await fetch('/api/library');
        const data = await response.json();
        
        if (data.success && data.songs.length > 0) {
            displayLibrary(data.songs);
        } else {
            musicLibrary.innerHTML = '<p>No songs in library</p>';
        }
    } catch (error) {
        musicLibrary.innerHTML = '<p>Error loading library</p>';
    }
}

function displayLibrary(songs) {
    musicLibrary.innerHTML = '';
    
    const languages = {};
    songs.forEach(song => {
        if (!languages[song.language]) {
            languages[song.language] = [];
        }
        languages[song.language].push(song);
    });
    
    Object.keys(languages).forEach(lang => {
        const section = document.createElement('div');
        section.innerHTML = `<h4 style="color: #667eea; margin: 15px 0;">${lang.charAt(0).toUpperCase() + lang.slice(1)}</h4>`;
        
        languages[lang].forEach(song => {
            const item = document.createElement('div');
            item.className = 'library-item';
            item.innerHTML = `
                <div class="song-info">
                    <div class="song-title">${song.original || song.romanized}</div>
                    ${song.romanized && song.original ? `<div class="song-language">${song.romanized}</div>` : ''}
                </div>
                <button class="play-btn" onclick="playSong('${song.romanized || song.original}', '${song.language}')">Play</button>
            `;
            section.appendChild(item);
        });
        
        musicLibrary.appendChild(section);
    });
}

function showStatus(message, type) {
    statusMessage.textContent = message;
    statusMessage.className = `status-message show ${type}`;
    
    setTimeout(() => {
        statusMessage.classList.remove('show');
    }, 3000);
}

async function updatePlayerStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        if (data.success) {
            const status = data.status;
            
            if (status.is_playing) {
                playPauseBtn.disabled = false;
                stopBtn.disabled = false;
                
                if (status.is_paused) {
                    playPauseBtn.querySelector('.play-icon').style.display = 'block';
                    playPauseBtn.querySelector('.pause-icon').style.display = 'none';
                } else {
                    playPauseBtn.querySelector('.play-icon').style.display = 'none';
                    playPauseBtn.querySelector('.pause-icon').style.display = 'block';
                }
            }
        }
    } catch (error) {
        console.error('Error updating status:', error);
    }
}

initializeApp();
loadLibrary();
setInterval(updatePlayerStatus, 2000);