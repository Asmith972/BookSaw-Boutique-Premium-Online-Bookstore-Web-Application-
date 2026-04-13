// Booksaw Custom Enhancements JS - Boutique Edition
document.addEventListener('DOMContentLoaded', () => {
    
    // Helper: Debounce function
    const debounce = (func, delay) => {
        let timeoutId;
        return (...args) => {
            if (timeoutId) clearTimeout(timeoutId);
            timeoutId = setTimeout(() => func.apply(null, args), delay);
        };
    };

    // Helper: Scroll Lock
    const lockScroll = () => {
        document.body.style.overflow = 'hidden';
        document.body.style.paddingRight = '15px'; // Prevent layout shift
    };
    const unlockScroll = () => {
        document.body.style.overflow = '';
        document.body.style.paddingRight = '';
    };

    // 1. Live Search Logic with Debouncing
    const searchInput = document.querySelector('.search-input');
    if (searchInput) {
        const resultsContainer = document.getElementById('live-search-results');
        
        const performSearch = async (query) => {
            if (query.length < 2) {
                resultsContainer.innerHTML = '';
                resultsContainer.classList.add('hidden');
                return;
            }

            try {
                const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
                const books = await response.json();
                
                if (books.length > 0) {
                    resultsContainer.classList.remove('hidden');
                    resultsContainer.innerHTML = books.map(book => {
                        const hasDiscount = book.previous_price && book.previous_price > book.price;
                        return `
                        <a href="/book/${book.id}" class="flex items-start p-4 hover:bg-boutique-light transition-colors border-b last:border-none group">
                            <img src="${book.image}" class="w-12 h-16 object-cover rounded shadow-sm mr-4 group-hover:scale-105 transition-transform flex-shrink-0">
                            <div class="flex-1 min-w-0">
                                <div class="font-playfair font-bold text-boutique-dark text-sm truncate">${book.title}</div>
                                <div class="font-inter text-[10px] text-gray-400 uppercase tracking-widest truncate mt-1">By ${book.author}</div>
                                <div class="font-inter font-bold text-boutique-gold text-xs mt-2 flex items-center flex-wrap gap-2">
                                    <span>₹${book.price.toFixed(2)}</span>
                                    ${hasDiscount ? `<span class="text-gray-400 line-through text-[10px]">₹${book.previous_price.toFixed(2)}</span>` : ''}
                                </div>
                            </div>
                        </a>
                        `;
                    }).join('');
                } else {
                    resultsContainer.innerHTML = '<div class="p-8 text-center"><i class="icon icon-search text-gray-300 text-2xl mb-2 block"></i><span class="text-gray-400 text-xs font-inter uppercase tracking-widest">No matching titles found</span></div>';
                    resultsContainer.classList.remove('hidden');
                }
            } catch (err) {
                console.error("Search failed:", err);
            }
        };

        searchInput.addEventListener('input', debounce((e) => performSearch(e.target.value), 300));

        document.addEventListener('click', (e) => {
            if (!searchInput.contains(e.target) && !resultsContainer.contains(e.target)) {
                resultsContainer.classList.add('hidden');
            }
        });
    }

    // 2. AJAX Wishlist Toggle (Unified Delegate)
    $(document).on('click', '.wishlist-toggle', async function(e) {
        e.preventDefault();
        const btn = $(this);
        const bookId = btn.data('book-id');
        const icon = btn.find('i');
        
        // Disable during processing to prevent rapid-fire clicks
        if (btn.hasClass('processing')) return;
        btn.addClass('processing');

        try {
            const response = await fetch(`/wishlist/toggle/${bookId}`, { method: 'POST' });
            const data = await response.json();
            
            if (data.status === 'added') {
                icon.removeClass('fa-regular').addClass('fa-solid text-red-500'); 
                showToast("Added to Collection", "Success");
            } else {
                icon.removeClass('fa-solid text-red-500').addClass('fa-regular'); 
                showToast("Removed from Collection", "Info");
            }
        } catch (err) {
            console.error("Wishlist toggle failed:", err);
        } finally {
            btn.removeClass('processing');
        }
    });

    window.toggleCart = (forceOpen = false) => {
        const drawer = document.getElementById('cartDrawer');
        const panel = document.getElementById('cartPanel');
        const backdrop = document.getElementById('cartBackdrop');
        if (!drawer) return;

        const isOpen = !drawer.classList.contains('hidden');
        
        if (forceOpen || !isOpen) {
            lockScroll();
            refreshMiniCart();
            drawer.classList.remove('hidden');
            setTimeout(() => {
                panel.classList.remove('translate-x-full');
                backdrop.classList.add('opacity-100');
                backdrop.classList.remove('opacity-0');
            }, 10);
        } else {
            panel.classList.add('translate-x-full');
            backdrop.classList.remove('opacity-100');
            backdrop.classList.add('opacity-0');
            setTimeout(() => {
                drawer.classList.add('hidden');
                unlockScroll();
            }, 500);
        }
    };

    document.getElementById('cartBackdrop')?.addEventListener('click', () => toggleCart(false));

    window.refreshMiniCart = async () => {
        try {
            const response = await fetch('/api/cart');
            if (!response.ok) return; // Silent fail if not available
            
            const contentType = response.headers.get("content-type");
            if (!contentType || !contentType.includes("application/json")) {
                console.warn("Cart API returned non-JSON response");
                return;
            }

            const data = await response.json();
            
            const cartContainer = document.getElementById('miniCartItems');
            if (cartContainer) {
                if (!data.items || data.items.length === 0) {
                    const emptyMsg = data.authenticated ? 
                        "Your library is currently empty." : 
                        "Please log in to view your cart.";
                    const actionBtn = data.authenticated ?
                        `<a href="/search" class="mt-4 text-boutique-gold font-inter font-bold uppercase tracking-widest text-[10px] hover:underline">Start Exploring</a>` :
                        `<a href="/login" class="mt-8 bg-boutique-dark text-white font-inter font-bold uppercase tracking-widest text-[10px] px-8 py-3 rounded-xl hover:bg-boutique-gold transition-all shadow-lg">Log In Now</a>`;

                    cartContainer.innerHTML = `
                        <div class="h-full flex flex-col items-center justify-center text-center p-6">
                            <i class="icon icon-clipboard text-gray-200 text-6xl mb-4"></i>
                            <p class="font-playfair text-xl text-gray-400">${emptyMsg}</p>
                            ${actionBtn}
                        </div>
                    `;
                } else {
                    cartContainer.innerHTML = data.items.map(item => `
                        <div class="flex items-center space-x-4 group">
                            <div class="w-16 h-20 flex-shrink-0 bg-gray-100 rounded overflow-hidden shadow-sm">
                                <img src="${item.image}" class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500">
                            </div>
                            <div class="flex-grow">
                                <div class="flex items-start justify-between">
                                    <h4 class="font-playfair font-bold text-boutique-dark text-sm line-clamp-2 pr-4 flex-1">${item.title}</h4>
                                    <button class="cart-btn-remove text-gray-300 hover:text-red-500 transition-colors shrink-0" data-item-id="${item.id}">
                                        <i class="icon icon-close text-xs"></i>
                                    </button>
                                </div>
                                <div class="flex items-center justify-between mt-2">
                                    <div class="flex items-center space-x-3 bg-boutique-light/50 px-2 py-1 rounded-lg">
                                        <button class="cart-btn-minus text-gray-400 hover:text-boutique-dark transition-colors" data-item-id="${item.id}">
                                            <i class="icon icon-minus text-[8px]"></i>
                                        </button>
                                        <span class="font-inter font-bold text-[10px] text-boutique-dark min-w-[12px] text-center">${item.quantity}</span>
                                        <button class="cart-btn-plus text-gray-400 hover:text-boutique-dark transition-colors" data-item-id="${item.id}">
                                            <i class="icon icon-plus text-[8px]"></i>
                                        </button>
                                    </div>
                                    <span class="font-inter font-bold text-boutique-gold text-xs">₹${item.price.toFixed(2)}</span>
                                </div>
                            </div>
                        </div>
                    `).join('');
                }
                
                const miniTotal = document.getElementById('miniCartTotal');
                if (miniTotal) miniTotal.innerText = `₹${(data.total || 0).toFixed(2)}`;
                
                // Disable/Enable checkout button
                const checkoutBtn = document.getElementById('checkoutBtn');
                if (checkoutBtn) {
                    if (!data.total || data.total <= 0) {
                        checkoutBtn.classList.add('opacity-50', 'pointer-events-none');
                    } else {
                        checkoutBtn.classList.remove('opacity-50', 'pointer-events-none');
                    }
                }
            }
            
            // Global Header Counters & Totals Sync
            syncHeaderCart(data);
        } catch (err) {
            console.error("Cart sync failed:", err);
        }
    };

    const syncHeaderCart = (data) => {
        document.querySelectorAll('span.bg-boutique-gold, #cartCountBadge').forEach(span => {
            span.innerText = data.count || 0;
            // Add bounce animation
            const icon = span.parentElement.querySelector('i');
            if (icon) {
                icon.classList.remove('animate-bounce-short');
                void icon.offsetWidth; // Trigger reflow
                icon.classList.add('animate-bounce-short');
            }
        });
        document.querySelectorAll('span.text-boutique-gold.font-semibold, #cartTotalAmount').forEach(span => {
            span.innerText = `₹${(data.total || 0).toFixed(2)}`;
        });
    };

    // Click handler for cart actions (Event Delegation)
    document.getElementById('miniCartItems')?.addEventListener('click', async (e) => {
        const btn = e.target.closest('button');
        if (!btn) return;
        e.preventDefault();
        
        const itemId = btn.dataset.itemId;
        if (!itemId) return;
        
        // Prevent multiple clicks during loading
        if (btn.disabled) return;
        
        if (btn.classList.contains('cart-btn-plus')) {
            btn.disabled = true;
            await fetch(`/api/cart/update/${itemId}/increase`, { method: 'POST' });
            refreshMiniCart();
        } else if (btn.classList.contains('cart-btn-minus')) {
            btn.disabled = true;
            await fetch(`/api/cart/update/${itemId}/decrease`, { method: 'POST' });
            refreshMiniCart();
        } else if (btn.classList.contains('cart-btn-remove')) {
            btn.disabled = true;
            await fetch(`/api/cart/remove/${itemId}`, { method: 'POST' });
            refreshMiniCart();
        }
    });

    // 4. Quick View Transition Logic
    window.openQuickView = async (bookId) => {
        const response = await fetch(`/api/book/${bookId}`);
        const book = await response.json();
        
        const modal = document.getElementById('quickViewModal');
        const panel = document.getElementById('qvPanel');
        const backdrop = document.getElementById('qvBackdrop');
        
        modal.querySelector('.modal-title').innerText = book.title;
        modal.querySelector('.qv-author').innerText = `By ${book.author}`;
        modal.querySelector('.qv-price').innerText = `₹${book.price.toFixed(2)}`;
        modal.querySelector('.qv-desc').innerText = book.description || `Delve into the narrative of ${book.title}.`;
        modal.querySelector('.qv-img').src = book.image;
        modal.querySelector('.qv-form').action = `/cart/add/${book.id}`;
        
        modal.querySelector('.qv-form').onsubmit = async (e) => {
            e.preventDefault();
            const submitBtn = e.target.querySelector('button[type="submit"]');
            if (submitBtn) submitBtn.disabled = true;

            const response = await fetch(`/api/cart/add/${book.id}`, { method: 'POST' });
            const data = await response.json();

            if (data.status === 'unauthorized') {
                showToast("Please log in first", "Authentication");
                setTimeout(() => window.location.href = data.redirect, 1500);
            } else {
                closeQuickView();
                showToast("Selection Added", "Success");
                setTimeout(() => toggleCart(true), 500);
            }
            if (submitBtn) submitBtn.disabled = false;
        };
        
        modal.classList.remove('hidden');
        lockScroll();
        setTimeout(() => {
            panel.classList.remove('scale-90', 'opacity-0');
            panel.classList.add('scale-100', 'opacity-100');
            backdrop.classList.remove('opacity-0');
            backdrop.classList.add('opacity-100');
        }, 10);
    };

    window.closeQuickView = () => {
        const modal = document.getElementById('quickViewModal');
        const panel = document.getElementById('qvPanel');
        const backdrop = document.getElementById('qvBackdrop');
        
        panel.classList.add('scale-90', 'opacity-0');
        panel.classList.remove('scale-100', 'opacity-100');
        backdrop.classList.add('opacity-0');
        backdrop.classList.remove('opacity-100');
        
        setTimeout(() => {
            modal.classList.add('hidden');
            unlockScroll();
        }, 500);
    };

    document.getElementById('qvBackdrop')?.addEventListener('click', closeQuickView);

    document.addEventListener('submit', async (e) => {
        const form = e.target.closest('form');
        if (form && form.getAttribute('action')?.includes('/cart/add/')) {
            e.preventDefault();
            const originalUrl = form.getAttribute('action');
            // Route to API endpoint
            const bookId = originalUrl.split('/').pop();
            const apiUrl = `/api/cart/add/${bookId}`;
            
            const submitBtn = form.querySelector('button[type="submit"]');
            
            if (submitBtn) {
                const originalContent = submitBtn.innerHTML;
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="flex items-center">Processing... <i class="icon icon-spinner animate-spin ml-2"></i></span>';
                
                try {
                    const response = await fetch(apiUrl, { method: 'POST' });
                    const data = await response.json();

                    if (data.status === 'unauthorized') {
                        showToast("Please log in to add items", "Authentication");
                        setTimeout(() => window.location.href = data.redirect, 1500);
                    } else if (data.status === 'success') {
                        showToast("Selection Added", "Success");
                        toggleCart(true);
                    }
                } catch (err) {
                    console.error("Cart addition failed:", err);
                    showToast("Failed to add item", "Error");
                } finally {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalContent;
                }
            }
        }
    });

    window.showToast = (msg, lead = "Notification") => {
        // Notifications disabled as per user request for a minimalist experience.
        console.log(`Notification suppressed: [${lead}] ${msg}`);
        return;
    };


    // Quick View catch-all
    document.addEventListener('click', (e) => {
        const btn = e.target.closest('.quick-view-trigger');
        if (btn) {
            e.preventDefault();
            openQuickView(btn.dataset.bookId);
        }
    });

    // Initialize Main Billboard Slider (Singleton Guard)
    const initBillboardSlider = () => {
        if (window.billboardSliderInitialized) return;
        
        const $slider = $('.main-slider');
        if (typeof $.fn.slick === 'function' && $slider.length) {
            if ($slider.hasClass('slick-initialized')) return;
            
            console.log("Custom JS: Initializing Billboard Slider NOW");
            $slider.slick({
                autoplay: true,
                autoplaySpeed: 5000,
                fade: false,
                dots: true,
                arrows: true,
                prevArrow: $('#billboard-prev'),
                nextArrow: $('#billboard-next'),
                adaptiveHeight: false
            });
            window.billboardSliderInitialized = true;
        }
    };

    // 6. Collector's Offer Countdown Timer
    const initCountdownTimer = () => {
        const timerContainer = document.getElementById('offer-timer-container');
        if (!timerContainer) return;

        const expiryDateStr = timerContainer.dataset.expiry;
        if (!expiryDateStr) return;

        const expiryDate = new Date(expiryDateStr).getTime();

        const updateTimer = () => {
            const now = new Date().getTime();
            const distance = expiryDate - now;

            if (distance < 0) {
                // Hide section if expired
                const section = document.getElementById('special-offers');
                if (section) section.style.display = 'none';
                clearInterval(timerInterval);
                return;
            }

            const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((distance % (1000 * 60)) / 1000);

            document.getElementById('timer-hours').innerText = String(hours).padStart(2, '0');
            document.getElementById('timer-mins').innerText = String(minutes).padStart(2, '0');
            document.getElementById('timer-secs').innerText = String(seconds).padStart(2, '0');
        };

        const timerInterval = setInterval(updateTimer, 1000);
        updateTimer(); // Initial call
    };

    // 7. Smooth Scrolling for Anchors
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                e.preventDefault();
                targetElement.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });

    // 8. Subscription Form Handler
    const subscribeForm = document.getElementById('subscribe-form');
    if (subscribeForm) {
        subscribeForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const successDiv = document.getElementById('subscribe-success');
            subscribeForm.classList.add('hidden');
            successDiv.classList.remove('hidden');
            
            // In a real app, you'd fetch() here to a subscription API
            console.log("Subscription successful for:", subscribeForm.querySelector('input').value);
        });
    }

    // 9. Toast Notification System
    // showToast is already defined above at line 349. Duplicate removed to prevent conflicts.

    // 10. Delegated Global Listeners
    document.addEventListener('click', (e) => {
        // Cart Toggle Trigger
        const cartTrigger = e.target.closest('.cart-toggle-trigger');
        if (cartTrigger) {
            e.preventDefault();
            window.toggleCart(true);
        }
    });

    // Run directly, or on load if not ready
    if (document.readyState === 'complete') {
        initBillboardSlider();
        initCountdownTimer();
    } else {
        window.addEventListener('load', () => {
            initBillboardSlider();
            initCountdownTimer();
        });
    }

    // Genre Tab Switching
    const genreTabs = document.querySelectorAll('.genre-tab');
    const genreBooks = document.querySelectorAll('.genre-book-item');

    if (genreTabs.length > 0) {
        genreTabs.forEach(tab => {
            tab.addEventListener('click', () => {
                const selectedGenre = tab.getAttribute('data-genre');
                
                // Update tabs UI
                genreTabs.forEach(t => {
                    t.classList.remove('bg-boutique-dark', 'text-white', 'shadow-xl');
                    t.classList.add('bg-gray-50', 'text-gray-400');
                });
                tab.classList.remove('bg-gray-50', 'text-gray-400');
                tab.classList.add('bg-boutique-dark', 'text-white', 'shadow-xl');

                // Filter books with animation
                genreBooks.forEach(book => {
                    book.classList.add('opacity-0', 'scale-95');
                    setTimeout(() => {
                        if (book.getAttribute('data-genre') === selectedGenre) {
                            book.classList.remove('hidden');
                            setTimeout(() => book.classList.remove('opacity-0', 'scale-95'), 10);
                        } else {
                            book.classList.add('hidden');
                        }
                    }, 300);
                });
            });
        });
    }

    // 10. Delegated Global Listeners
});
