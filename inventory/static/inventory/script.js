/**
 * STOCKEASE — Smart Inventory Management System
 * Frontend JavaScript Interactions
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Navbar scroll effect
    const navbar = document.querySelector('.custom-navbar');
    const handleScroll = () => {
        if (!navbar) return;
        if (window.scrollY > 25) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    };
    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll();

    // 2. Smooth scrolling for internal anchor links (#features, #about, #contact)
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const targetId = this.getAttribute('href');
            if (targetId && targetId !== '#') {
                const targetElement = document.querySelector(targetId);
                if (targetElement) {
                    e.preventDefault();
                    targetElement.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });

                    // Close mobile navigation drawer if open
                    const navbarCollapse = document.querySelector('.navbar-collapse');
                    if (navbarCollapse && navbarCollapse.classList.contains('show')) {
                        const bsCollapse = bootstrap.Collapse.getInstance(navbarCollapse);
                        if (bsCollapse) {
                            bsCollapse.hide();
                        }
                    }
                }
            }
        });
    });

    // 3. Floating notification micro-interaction (close or pause)
    const floatingCard = document.querySelector('.floating-sync-card');
    if (floatingCard) {
        floatingCard.addEventListener('mouseenter', () => {
            floatingCard.style.animationPlayState = 'paused';
        });
        floatingCard.addEventListener('mouseleave', () => {
            floatingCard.style.animationPlayState = 'running';
        });
    }

    // 4. Live Table Filter for Product Management Page
    // Enhances the user experience with real-time feedback without page reloading
    const searchInput = document.getElementById('liveSearchInput');
    const categorySelect = document.getElementById('liveCategorySelect');
    const productTableBody = document.getElementById('productTableBody');
    const noResultsRow = document.getElementById('noResultsRow');

    function filterTable() {
        if (!productTableBody) return;

        const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
        const selectedCategory = categorySelect ? categorySelect.value.toLowerCase().trim() : '';

        const rows = productTableBody.querySelectorAll('tr.product-row');
        let visibleCount = 0;

        rows.forEach(row => {
            const rowText = row.innerText.toLowerCase();
            const rowCategory = row.getAttribute('data-category') ? row.getAttribute('data-category').toLowerCase() : '';

            const matchesQuery = query === '' || rowText.includes(query);
            const matchesCategory = selectedCategory === '' || rowCategory === selectedCategory;

            if (matchesQuery && matchesCategory) {
                row.style.display = '';
                visibleCount++;
            } else {
                row.style.display = 'none';
            }
        });

        if (noResultsRow) {
            noResultsRow.style.display = visibleCount === 0 ? '' : 'none';
        }

        const visibleCountBadge = document.getElementById('visibleCountBadge');
        if (visibleCountBadge) {
            visibleCountBadge.textContent = visibleCount;
        }
    }

    if (searchInput) {
        searchInput.addEventListener('input', filterTable);
    }
    if (categorySelect) {
        categorySelect.addEventListener('change', filterTable);
    }

    // 5. Hero Bar chart entrance animation
    const barFills = document.querySelectorAll('.bar-fill');
    if (barFills.length > 0) {
        barFills.forEach((bar, index) => {
            const targetHeight = bar.getAttribute('data-height') || '50%';
            bar.style.height = '0%';
            setTimeout(() => {
                bar.style.height = targetHeight;
            }, 150 + index * 80);
        });
    }
});
