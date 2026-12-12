/**
 * Global NexusApp Controller
 */
const NexusApp = {
    // Modal Helpers
    openQuickRecordModal: function() {
        const modal = document.getElementById('quickRecordModal');
        if (modal) modal.classList.remove('hidden');
    },

    closeQuickRecordModal: function() {
        const modal = document.getElementById('quickRecordModal');
        if (modal) modal.classList.add('hidden');
    },

    // Quick Record Submission
    submitQuickRecord: async function(e) {
        e.preventDefault();
        const form = e.target;
        const formData = new FormData(form);

        try {
            const res = await fetch('/api/data/record', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();
            if (data.success) {
                window.location.reload();
            } else {
                alert('Error: ' + (data.error || 'Failed to add record'));
            }
        } catch (err) {
            console.error(err);
            alert('Server communication error.');
        }
    },

    // Full Form Ingestion: Periodic Record
    submitRecord: async function(e) {
        e.preventDefault();
        const form = e.target;
        const formData = new FormData(form);

        try {
            const res = await fetch('/api/data/record', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();
            if (data.success) {
                window.location.reload();
            } else {
                alert('Error: ' + (data.error || 'Failed to save record'));
            }
        } catch (err) {
            alert('Failed to save business record.');
        }
    },

    // Detailed Sale Ingestion
    submitSale: async function(e) {
        e.preventDefault();
        const form = e.target;
        const formData = new FormData(form);

        try {
            const res = await fetch('/api/data/sale', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();
            if (data.success) {
                window.location.reload();
            } else {
                alert('Error: ' + (data.error || 'Failed to log sale'));
            }
        } catch (err) {
            alert('Failed to log sale.');
        }
    },

    // CSV File Upload
    uploadCSV: async function(e) {
        e.preventDefault();
        const form = e.target;
        const formData = new FormData(form);
        const btn = document.getElementById('csvUploadBtn');

        if (btn) {
            btn.disabled = true;
            btn.innerHTML = '<span class="animate-spin inline-block mr-2">⏳</span> Parsing & Ingesting...';
        }

        try {
            const res = await fetch('/api/data/upload-csv', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();

            if (data.success) {
                let msg = `Successfully imported ${data.imported_count} records!`;
                if (data.errors && data.errors.length > 0) {
                    msg += `\n(${data.errors.length} rows skipped due to invalid formats).`;
                }
                alert(msg);
                window.location.reload();
            } else {
                alert('Import Failed: ' + (data.error || 'Invalid file format'));
            }
        } catch (err) {
            alert('Network error while uploading CSV.');
        } finally {
            if (btn) {
                btn.disabled = false;
                btn.innerHTML = '<i data-lucide="upload" class="w-3.5 h-3.5"></i> Parse & Ingest CSV';
                lucide.createIcons();
            }
        }
    },

    // Entity Deletion
    deleteEntity: async function(type, id) {
        if (!confirm(`Are you sure you want to delete this ${type} item?`)) return;

        try {
            const res = await fetch(`/api/data/delete/${type}/${id}`, {
                method: 'POST'
            });
            const data = await res.json();
            if (data.success) {
                window.location.reload();
            } else {
                alert('Failed to delete item.');
            }
        } catch (err) {
            alert('Network error while deleting.');
        }
    },

    // Seed Demo Data
    triggerDemoSeed: async function() {
        if (!confirm('This will seed the benchmark business dataset (₹5,00,000 Revenue, ₹3,20,000 Expenses, ₹1,80,000 Profit, Predicting ₹5,40,000). Proceed?')) return;

        try {
            const res = await fetch('/api/data/seed-demo', {
                method: 'POST'
            });
            const data = await res.json();
            if (data.success) {
                window.location.reload();
            } else {
                alert('Error seeding demo data.');
            }
        } catch (err) {
            alert('Server communication error.');
        }
    }
};
