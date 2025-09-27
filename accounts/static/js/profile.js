document.addEventListener('DOMContentLoaded', () => {
    
    // --- Tab Switching Logic ---
    const tabs = document.querySelectorAll('.nav-tab');
    const tabContents = document.querySelectorAll('.tab-content');
    if (tabs.length > 0) {
        tabs.forEach(tab => {
            tab.addEventListener('click', e => {
                e.preventDefault();
                tabs.forEach(item => item.classList.remove('active'));
                tabContents.forEach(content => content.classList.remove('active'));
                tab.classList.add('active');
                document.getElementById(tab.dataset.tab).classList.add('active');
            });
        });
    }

    // --- Modal Logic ---
    const postModal = document.getElementById('post-modal');
    if (postModal) {
        const openModalBtn = document.getElementById('post-btn');
        const closeModalBtn = document.getElementById('close-modal-btn');
        openModalBtn.addEventListener('click', () => postModal.classList.add('visible'));
        closeModalBtn.addEventListener('click', () => postModal.classList.remove('visible'));
        postModal.addEventListener('click', e => {
            if (e.target === postModal) postModal.classList.remove('visible');
        });
    }

    // --- NEW: 3-DOT MENU LOGIC ---
    const optionButtons = document.querySelectorAll('.options-btn');
    optionButtons.forEach(button => {
        button.addEventListener('click', event => {
            event.stopPropagation(); // Prevents the window click from firing immediately
            const dropdown = button.nextElementSibling;
            // Close all other dropdowns before opening a new one
            document.querySelectorAll('.options-dropdown.show').forEach(d => {
                if (d !== dropdown) d.classList.remove('show');
            });
            dropdown.classList.toggle('show');
        });
    });

    // Close dropdowns if user clicks anywhere else
    window.addEventListener('click', event => {
        document.querySelectorAll('.options-dropdown.show').forEach(dropdown => {
            dropdown.classList.remove('show');
        });
    });
});