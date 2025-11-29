/**
 * PerspectPro - Real Estate Photo Correction
 * Frontend JavaScript Application
 */

document.addEventListener('DOMContentLoaded', () => {
    // Initialize the application
    const app = new PerspectProApp();
    app.init();
});

class PerspectProApp {
    constructor() {
        this.currentSession = null;
        this.batchFiles = [];
        
        // DOM Elements
        this.elements = {
            // Navigation
            navLinks: document.querySelectorAll('.nav-link'),
            tabContents: document.querySelectorAll('.tab-content'),
            
            // Single upload
            singleUploadZone: document.getElementById('single-upload-zone'),
            singleFileInput: document.getElementById('single-file-input'),
            singlePreview: document.getElementById('single-preview'),
            originalImg: document.getElementById('original-img'),
            correctedImg: document.getElementById('corrected-img'),
            comparisonSlider: document.getElementById('comparison-slider'),
            comparisonHandle: document.getElementById('comparison-handle'),
            singleReset: document.getElementById('single-reset'),
            singleDownload: document.getElementById('single-download'),
            
            // Single settings
            sensitivity: document.getElementById('sensitivity'),
            sensitivityValue: document.getElementById('sensitivity-value'),
            distortionK1: document.getElementById('distortion-k1'),
            distortionValue: document.getElementById('distortion-value'),
            correctDistortion: document.getElementById('correct-distortion'),
            autoCrop: document.getElementById('auto-crop'),
            
            // Batch upload
            batchUploadZone: document.getElementById('batch-upload-zone'),
            batchFileInput: document.getElementById('batch-file-input'),
            batchQueue: document.getElementById('batch-queue'),
            fileList: document.getElementById('file-list'),
            fileCount: document.getElementById('file-count'),
            batchClear: document.getElementById('batch-clear'),
            batchProcess: document.getElementById('batch-process'),
            
            // Batch settings
            batchSensitivity: document.getElementById('batch-sensitivity'),
            batchSensitivityValue: document.getElementById('batch-sensitivity-value'),
            batchDistortionK1: document.getElementById('batch-distortion-k1'),
            batchDistortionValue: document.getElementById('batch-distortion-value'),
            batchCorrectDistortion: document.getElementById('batch-correct-distortion'),
            batchAutoCrop: document.getElementById('batch-auto-crop'),
            
            // Batch progress & results
            batchProgress: document.getElementById('batch-progress'),
            progressStats: document.getElementById('progress-stats'),
            progressFill: document.getElementById('progress-fill'),
            batchResults: document.getElementById('batch-results'),
            resultsGrid: document.getElementById('results-grid'),
            batchDownloadAll: document.getElementById('batch-download-all'),
            
            // Loading
            loadingOverlay: document.getElementById('loading-overlay')
        };
    }

    init() {
        this.setupNavigation();
        this.setupSingleUpload();
        this.setupBatchUpload();
        this.setupSliders();
        this.setupComparisonSlider();
    }

    // ========================================
    // Navigation
    // ========================================
    setupNavigation() {
        this.elements.navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                const tab = link.dataset.tab;
                
                // Only handle tab navigation, let other links work normally
                if (!tab) {
                    return; // Let the link work normally
                }
                
                e.preventDefault();
                
                // Update nav links
                this.elements.navLinks.forEach(l => l.classList.remove('active'));
                link.classList.add('active');
                
                // Update tab content
                this.elements.tabContents.forEach(content => {
                    content.classList.remove('active');
                    if (content.id === tab) {
                        content.classList.add('active');
                    }
                });
            });
        });
    }

    // ========================================
    // Sliders
    // ========================================
    setupSliders() {
        // Single sensitivity
        this.elements.sensitivity.addEventListener('input', (e) => {
            this.elements.sensitivityValue.textContent = e.target.value;
        });
        
        // Single distortion
        this.elements.distortionK1.addEventListener('input', (e) => {
            this.elements.distortionValue.textContent = (e.target.value / 100).toFixed(2);
        });
        
        // Batch sensitivity
        this.elements.batchSensitivity.addEventListener('input', (e) => {
            this.elements.batchSensitivityValue.textContent = e.target.value;
        });
        
        // Batch distortion
        this.elements.batchDistortionK1.addEventListener('input', (e) => {
            this.elements.batchDistortionValue.textContent = (e.target.value / 100).toFixed(2);
        });
    }

    // ========================================
    // Single Upload
    // ========================================
    setupSingleUpload() {
        const zone = this.elements.singleUploadZone;
        const input = this.elements.singleFileInput;

        // Click to upload
        zone.addEventListener('click', () => input.click());
        
        // Drag and drop
        zone.addEventListener('dragover', (e) => {
            e.preventDefault();
            zone.classList.add('dragover');
        });
        
        zone.addEventListener('dragleave', () => {
            zone.classList.remove('dragover');
        });
        
        zone.addEventListener('drop', (e) => {
            e.preventDefault();
            zone.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.processSingleFile(files[0]);
            }
        });
        
        // File input change
        input.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.processSingleFile(e.target.files[0]);
            }
        });
        
        // Reset button
        this.elements.singleReset.addEventListener('click', () => {
            this.resetSingle();
        });
        
        // Download button
        this.elements.singleDownload.addEventListener('click', () => {
            this.downloadSingle();
        });
    }

    async processSingleFile(file) {
        if (!this.isValidFile(file)) {
            alert('Invalid file type. Please upload JPG, PNG, or WEBP.');
            return;
        }
        
        this.showLoading();
        
        try {
            const formData = new FormData();
            formData.append('image', file);
            formData.append('method', 'auto');
            formData.append('sensitivity', this.elements.sensitivity.value);
            formData.append('correct_distortion', this.elements.correctDistortion.checked);
            formData.append('auto_crop', this.elements.autoCrop.checked);
            formData.append('distortion_k1', this.elements.distortionK1.value / 100);
            
            const response = await fetch('/api/correct-single', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.currentSession = {
                    sessionId: data.session_id,
                    filename: data.filename,
                    original: data.original,
                    corrected: data.corrected
                };
                
                this.showSinglePreview(data);
            } else {
                alert('Error: ' + data.error);
            }
        } catch (error) {
            console.error('Upload error:', error);
            alert('Failed to process image. Please try again.');
        } finally {
            this.hideLoading();
        }
    }

    showSinglePreview(data) {
        // Add cache-busting timestamp
        const timestamp = Date.now();
        this.elements.originalImg.src = data.original + '?t=' + timestamp;
        this.elements.correctedImg.src = data.corrected + '?t=' + timestamp;
        this.elements.singlePreview.style.display = 'block';
        
        // Reset comparison slider to center
        this.updateComparisonPosition(50);
    }

    resetSingle() {
        this.elements.singlePreview.style.display = 'none';
        this.elements.originalImg.src = '';
        this.elements.correctedImg.src = '';
        this.elements.singleFileInput.value = '';
        
        // Cleanup session
        if (this.currentSession) {
            fetch(`/api/cleanup/${this.currentSession.sessionId}`, { method: 'DELETE' });
            this.currentSession = null;
        }
    }

    downloadSingle() {
        if (this.currentSession) {
            const link = document.createElement('a');
            link.href = `/api/download/${this.currentSession.sessionId}/${this.currentSession.filename}`;
            link.download = this.currentSession.filename;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }
    }

    // ========================================
    // Comparison Slider
    // ========================================
    setupComparisonSlider() {
        const slider = this.elements.comparisonSlider;
        let isDragging = false;

        const handleMove = (e) => {
            if (!isDragging) return;
            
            const rect = slider.getBoundingClientRect();
            const x = (e.clientX || e.touches[0].clientX) - rect.left;
            const percentage = Math.max(0, Math.min(100, (x / rect.width) * 100));
            
            this.updateComparisonPosition(percentage);
        };

        slider.addEventListener('mousedown', () => isDragging = true);
        slider.addEventListener('touchstart', () => isDragging = true);
        document.addEventListener('mouseup', () => isDragging = false);
        document.addEventListener('touchend', () => isDragging = false);
        document.addEventListener('mousemove', handleMove);
        document.addEventListener('touchmove', handleMove);
    }

    updateComparisonPosition(percentage) {
        const correctedImage = document.querySelector('.comparison-image.corrected');
        const handle = this.elements.comparisonHandle;
        
        correctedImage.style.clipPath = `inset(0 ${100 - percentage}% 0 0)`;
        handle.style.left = `${percentage}%`;
    }

    // ========================================
    // Batch Upload
    // ========================================
    setupBatchUpload() {
        const zone = this.elements.batchUploadZone;
        const input = this.elements.batchFileInput;

        // Click to upload
        zone.addEventListener('click', () => input.click());
        
        // Drag and drop
        zone.addEventListener('dragover', (e) => {
            e.preventDefault();
            zone.classList.add('dragover');
        });
        
        zone.addEventListener('dragleave', () => {
            zone.classList.remove('dragover');
        });
        
        zone.addEventListener('drop', (e) => {
            e.preventDefault();
            zone.classList.remove('dragover');
            this.addBatchFiles(e.dataTransfer.files);
        });
        
        // File input change
        input.addEventListener('change', (e) => {
            this.addBatchFiles(e.target.files);
        });
        
        // Clear button
        this.elements.batchClear.addEventListener('click', () => {
            this.clearBatchQueue();
        });
        
        // Process button
        this.elements.batchProcess.addEventListener('click', () => {
            this.processBatch();
        });
        
        // Download all button
        this.elements.batchDownloadAll.addEventListener('click', () => {
            this.downloadBatchAll();
        });
    }

    addBatchFiles(fileList) {
        const files = Array.from(fileList).filter(f => this.isValidFile(f));
        
        files.forEach(file => {
            // Avoid duplicates
            if (!this.batchFiles.some(f => f.name === file.name && f.size === file.size)) {
                this.batchFiles.push(file);
            }
        });
        
        this.updateBatchQueue();
    }

    updateBatchQueue() {
        const list = this.elements.fileList;
        const count = this.elements.fileCount;
        
        count.textContent = `(${this.batchFiles.length})`;
        
        if (this.batchFiles.length === 0) {
            this.elements.batchQueue.style.display = 'none';
            return;
        }
        
        this.elements.batchQueue.style.display = 'block';
        list.innerHTML = '';
        
        this.batchFiles.forEach((file, index) => {
            const item = document.createElement('div');
            item.className = 'file-item';
            item.innerHTML = `
                <div class="file-item-icon">📷</div>
                <div class="file-item-info">
                    <div class="file-item-name">${file.name}</div>
                    <div class="file-item-size">${this.formatFileSize(file.size)}</div>
                </div>
                <button class="file-item-remove" data-index="${index}">✕</button>
            `;
            list.appendChild(item);
        });
        
        // Add remove handlers
        list.querySelectorAll('.file-item-remove').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const index = parseInt(e.target.dataset.index);
                this.batchFiles.splice(index, 1);
                this.updateBatchQueue();
            });
        });
    }

    clearBatchQueue() {
        this.batchFiles = [];
        this.updateBatchQueue();
        this.elements.batchResults.style.display = 'none';
        this.elements.batchProgress.style.display = 'none';
    }

    async processBatch() {
        if (this.batchFiles.length === 0) return;
        
        // Show progress
        this.elements.batchProgress.style.display = 'block';
        this.elements.batchResults.style.display = 'none';
        this.elements.progressFill.style.width = '0%';
        this.elements.progressStats.textContent = `0 / ${this.batchFiles.length}`;
        
        try {
            const formData = new FormData();
            this.batchFiles.forEach(file => {
                formData.append('images', file);
            });
            
            formData.append('method', 'auto');
            formData.append('sensitivity', this.elements.batchSensitivity.value);
            formData.append('correct_distortion', this.elements.batchCorrectDistortion.checked);
            formData.append('auto_crop', this.elements.batchAutoCrop.checked);
            formData.append('distortion_k1', this.elements.batchDistortionK1.value / 100);
            
            // Simulate progress while waiting
            let progress = 0;
            const progressInterval = setInterval(() => {
                progress = Math.min(progress + 5, 90);
                this.elements.progressFill.style.width = `${progress}%`;
            }, 200);
            
            const response = await fetch('/api/correct-batch', {
                method: 'POST',
                body: formData
            });
            
            clearInterval(progressInterval);
            
            const data = await response.json();
            
            if (data.success) {
                this.currentSession = { sessionId: data.session_id };
                this.elements.progressFill.style.width = '100%';
                this.elements.progressStats.textContent = `${data.successful} / ${data.total}`;
                
                setTimeout(() => {
                    this.showBatchResults(data);
                }, 500);
            } else {
                alert('Error: ' + data.error);
            }
        } catch (error) {
            console.error('Batch processing error:', error);
            alert('Failed to process images. Please try again.');
        }
    }

    showBatchResults(data) {
        this.elements.batchProgress.style.display = 'none';
        this.elements.batchResults.style.display = 'block';
        
        const grid = this.elements.resultsGrid;
        grid.innerHTML = '';
        
        const timestamp = Date.now();
        
        data.results.forEach(result => {
            const card = document.createElement('div');
            card.className = 'result-card';
            
            if (result.status === 'success') {
                card.innerHTML = `
                    <div class="result-card-image">
                        <img src="${result.corrected}?t=${timestamp}" alt="${result.filename}">
                    </div>
                    <div class="result-card-info">
                        <span class="result-card-name">${result.filename}</span>
                        <span class="result-card-status success">✓</span>
                        <button class="result-card-download" data-filename="${result.filename}">↓</button>
                    </div>
                `;
            } else {
                card.innerHTML = `
                    <div class="result-card-image" style="display: flex; align-items: center; justify-content: center; color: var(--text-muted);">
                        <span>Failed</span>
                    </div>
                    <div class="result-card-info">
                        <span class="result-card-name">${result.filename}</span>
                        <span class="result-card-status error">✕</span>
                    </div>
                `;
            }
            
            grid.appendChild(card);
        });
        
        // Add download handlers
        grid.querySelectorAll('.result-card-download').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const filename = e.target.dataset.filename;
                const link = document.createElement('a');
                link.href = `/api/download/${this.currentSession.sessionId}/${filename}`;
                link.download = filename;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
            });
        });
    }

    downloadBatchAll() {
        if (this.currentSession) {
            window.location.href = `/api/download-batch/${this.currentSession.sessionId}`;
        }
    }

    // ========================================
    // Utilities
    // ========================================
    isValidFile(file) {
        const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
        return validTypes.includes(file.type);
    }

    formatFileSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    }

    showLoading() {
        this.elements.loadingOverlay.style.display = 'flex';
    }

    hideLoading() {
        this.elements.loadingOverlay.style.display = 'none';
    }
}
