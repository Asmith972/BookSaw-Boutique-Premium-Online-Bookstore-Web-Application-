/**
 * Booksaw Boutique: Custom client-side logic engine.
 * Orchestrates the "Elite Luxury" interactive experience, including:
 * - Live AJAX search with "Deadpool" roast easter eggs.
 * - Dynamic Cart & Wishlist synchronisation via backend APIs.
 * - Premium UI components (Quick View, Scroll Animations, AI Help Desk).
 * - GSAP-powered motion orchestration and state transitions.
 */
document.addEventListener('DOMContentLoaded', () => {
    
    // Helper: Debounce function
    const debounce = (func, delay) => {
        let timeoutId;
        return (...args) => {
            if (timeoutId) clearTimeout(timeoutId);
            timeoutId = setTimeout(() => func.apply(null, args), delay);
        };
    };
    
    // Helper: Highlight matching text
    const highlightText = (text, query) => {
        if (!query) return text;
        const regex = new RegExp(`(${query.trim().split(/\s+/).join('|')})`, 'gi');
        return text.replace(regex, '<span class="search-highlight">$1</span>');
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
            if (query.trim().length < 2) {
                resultsContainer.innerHTML = '';
                resultsContainer.classList.add('hidden');
                resultsContainer.classList.remove('search-dropdown-active');
                return;
            }

            try {
                // Clear any pending roasts
                if (window.noResultRoastTimer) clearTimeout(window.noResultRoastTimer);

                // Show pulsing skeleton loader immediately before fetch
                resultsContainer.classList.remove('hidden');
                setTimeout(() => resultsContainer.classList.add('search-dropdown-active'), 10);
                
                resultsContainer.innerHTML = `
                    <div class="px-6 py-5 border-b border-gray-100 bg-gray-50/50 flex flex-col justify-center sticky top-0 z-10">
                        <span class="text-[10px] font-inter font-bold uppercase tracking-[0.3em] text-gray-400">Searching Masterpieces...</span>
                    </div>
                    <div class="divide-y divide-gray-100 flex-grow">
                        ${[1, 2, 3, 4].map(i => `
                        <div class="flex items-center px-6 py-4 w-full skeleton-pulse">
                            <div class="w-14 h-20 bg-gray-200 rounded-md mr-5 shrink-0"></div>
                            <div class="flex-1 space-y-3 py-2">
                                <div class="h-2 bg-gray-200 rounded w-1/4"></div>
                                <div class="h-2.5 bg-gray-200 rounded w-3/4"></div>
                                <div class="h-2 bg-gray-200 rounded w-1/3"></div>
                            </div>
                        </div>`).join('')}
                    </div>
                `;

                const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
                const books = await response.json();
                
                if (books.length > 0) {
                    resultsContainer.innerHTML = `
                        <div class="px-6 py-5 border-b border-gray-100 bg-gray-50/50 flex flex-col justify-center sticky top-0 z-20">
                            <span class="text-[10px] font-inter font-bold uppercase tracking-[0.3em] text-gray-400">Curated Matching Results</span>
                        </div>
                        <div class="divide-y divide-gray-100 flex-grow" style="scroll-behavior: smooth;">
                            ${books.map((book, index) => {
                                const hasDiscount = book.previous_price && book.previous_price > book.price;
                                const highlightedTitle = highlightText(book.title, query);
                                const highlightedAuthor = highlightText(book.author, query);
                                
                                return `
                                <a href="/book/${book.id}" class="flex flex-row items-center px-6 py-5 hover:bg-[#fcfcfc] hover:translate-x-[4px] transition-all duration-300 group w-full search-result-item" style="animation-delay: ${index * 0.05}s; min-height: 110px;">
                                    <!-- Fixed 60px Cover -->
                                    <div class="w-[60px] h-20 bg-gray-50 flex items-center justify-center rounded-md overflow-hidden shadow-sm mr-5 group-hover:shadow-md shrink-0 border border-transparent">
                                        <img src="${book.image}" class="w-full h-full object-contain mix-blend-multiply">
                                    </div>
                                    <!-- Dynamic Flex Text -->
                                    <div class="flex-1 min-w-0 pr-2">
                                        <div class="mb-1">
                                            <span class="font-inter text-[9px] text-boutique-gold font-bold uppercase tracking-[0.2em] mb-1 block leading-none">${book.category || 'Curated'}</span>
                                            <div class="font-playfair font-bold text-boutique-dark text-[15px] leading-[1.3] white-space-normal max-w-full group-hover:text-boutique-gold transition-colors mt-1" style="white-space: normal;" title="${book.title}">${highlightedTitle}</div>
                                            <div class="font-inter text-[10px] text-gray-400 uppercase tracking-widest truncate mt-1 leading-none">By ${highlightedAuthor}</div>
                                        </div>
                                        <div class="font-inter font-bold text-boutique-gold text-xs flex items-center justify-start gap-2 w-full mt-2">
                                            <span>₹${book.price.toFixed(2)}</span>
                                            ${hasDiscount ? `<span class="text-black/30 line-through text-[10px] font-medium">₹${book.previous_price.toFixed(2)}</span>` : ''}
                                        </div>
                                    </div>
                                </a>
                                `;
                            }).join('')}
                        </div>
                        <div class="p-0 bg-boutique-dark flex items-center justify-center w-full mt-auto sticky bottom-0 z-10 shadow-[0_-10px_20px_rgba(0,0,0,0.1)]">
                            <a href="/search?q=${encodeURIComponent(query)}" class="w-full py-5 text-center text-[10px] font-inter font-bold uppercase tracking-[0.4em] text-white hover:bg-boutique-gold hover:text-white transition-colors block m-0">Explore Full Catalog</a>
                        </div>
                    `;
                } else {
                    // Deadpool "No Results" Roast Easter Egg
                    resultsContainer.innerHTML = `
                        <div class="p-16 text-center bg-white flex flex-col items-center justify-center">
                            <div class="w-12 h-12 border-2 border-gray-100 border-t-boutique-gold rounded-full animate-spin mb-6"></div>
                            <span class="text-gray-400 text-[10px] font-inter uppercase tracking-[0.4em] animate-pulse">Searching the multiverse...</span>
                        </div>
                    `;

                    window.noResultRoastTimer = setTimeout(() => {
                        const roasts = [
                            "Ouch. Even the dev wouldn't read that.",
                            "404: Your taste in books not found.",
                            "I searched the whole multiverse. Still found nothing."
                        ];
                        const randomRoast = roasts[Math.floor(Math.random() * roasts.length)];
                        
                        resultsContainer.innerHTML = `
                            <div class="p-16 text-center bg-white flex flex-col items-center justify-center animate-in zoom-in duration-500">
                                <div class="mb-8 relative transform hover:rotate-6 transition-transform cursor-help group">
                                    <div class="w-20 h-20 bg-[#D12D33] rounded-full flex items-center justify-center shadow-xl border-4 border-white">
                                        <i class="fa-solid fa-mask text-white text-3xl"></i>
                                    </div>
                                    <div class="absolute -top-1 -right-1 w-6 h-6 bg-boutique-gold rounded-full border-2 border-white flex items-center justify-center text-[10px] text-white">!</div>
                                </div>
                                <div class="bg-gray-50 border-2 border-boutique-dark p-6 rounded-2xl relative mt-4">
                                    <p class="font-inter font-bold text-xs text-boutique-dark italic">"${randomRoast}"</p>
                                    <div class="absolute -top-3 left-1/2 -translate-x-1/2 w-4 h-4 bg-gray-50 border-t-2 border-l-2 border-boutique-dark rotate-45"></div>
                                </div>
                                <button onclick="document.querySelector('.search-input').value = ''; document.getElementById('live-search-results').classList.add('hidden');" class="mt-8 text-[9px] font-inter font-bold uppercase tracking-widest text-gray-400 hover:text-boutique-gold transition-colors">Abort Mission</button>
                            </div>
                        `;
                    }, 3000);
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

    // 3. Premium AJAX Cart (Standalone Page)
    $(document).on('click', '.ajax-cart-acq-btn', async function(e) {
        const btn = $(this);
        const action = btn.data('action');
        const itemId = btn.data('item-id');
        const qtySpan = $(`#item-qty-${itemId}`);
        const totalSpan = $(`#item-total-${itemId}`);
        const grandTotalSpan = $('#cart-grand-total');
        const row = $(`#cart-row-${itemId}`);

        // Haptic Feedback
        gsap.to(btn[0], { scale: 0.85, duration: 0.1, yoyo: true, repeat: 1, ease: "power2.inOut" });

        if (btn.hasClass('processing')) return;
        btn.addClass('processing');

        try {
            const response = await fetch(`/api/cart/update/${itemId}/${action}`, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });
            const result = await response.json();

            if (result.status === 'success') {
                gsap.killTweensOf(row[0]); // PREVENT CONFLICTS
                
                // Fetch the new full state from the unified API
                const stateResponse = await fetch('/api/cart');
                const fullCart = await stateResponse.json();
                
                const updatedItem = fullCart.items.find(i => i.id.toString() === itemId.toString());
                const isRemoved = !updatedItem;
                
                if (isRemoved) {
                    // Reflow Removal Animation (Vertical Collapse)
                    gsap.to(row[0], {
                        height: 0,
                        opacity: 0,
                        scale: 0.95,
                        margin: 0,
                        padding: 0,
                        duration: 0.6,
                        ease: "power4.inOut",
                        onComplete: () => {
                            row.remove();
                            if ($('.cart-item').length === 0) location.reload();
                        }
                    });
                } else {
                    // Directional Rolling Animation
                    const direction = action === 'increase' ? -15 : 15;
                    
                    // Exit Number
                    gsap.to([qtySpan[0], totalSpan[0]], {
                        y: direction,
                        opacity: 0,
                        duration: 0.2,
                        ease: "power2.in",
                        onComplete: () => {
                            qtySpan.text(updatedItem.quantity);
                            totalSpan.text(`₹${parseFloat(updatedItem.price * updatedItem.quantity).toFixed(2)}`);
                            
                            // Enter New Number
                            gsap.fromTo([qtySpan[0], totalSpan[0]], 
                                { y: -direction, opacity: 0 }, 
                                { y: 0, opacity: 1, duration: 0.4, ease: "back.out(1.7)", clearProps: "all" }
                            );
                        }
                    });
                }
                
                // Update Totals (Counting effect)
                const subTotalSpan = $('#cart-subtotal');
                const grandTotalSpan = $('#cart-grand-total');
                const currentTotal = parseFloat(grandTotalSpan.text().replace(/[^\d.]/g, '')) || 0;
                const targetTotal = fullCart.total;
                
                const obj = { val: currentTotal };
                gsap.to(obj, {
                    val: targetTotal,
                    duration: 0.8,
                    ease: "power2.out",
                    onUpdate: () => {
                        const formatted = `₹${parseFloat(obj.val).toFixed(2)}`;
                        subTotalSpan.text(formatted);
                        grandTotalSpan.text(formatted);
                    }
                });

                // Sync Header using the unified function
                if (window.syncHeaderCart) {
                    window.syncHeaderCart(fullCart);
                } else {
                    $('#cartCountBadge').text(fullCart.count);
                    if (fullCart.count > 0) $('#cartCountBadge').removeClass('hidden');
                    else $('#cartCountBadge').addClass('hidden');
                }
                
                refreshMiniCart();
            }
        } catch (err) {
            console.error("Cart update failed:", err);
        } finally {
            btn.removeClass('processing');
        }
    });

    $(document).on('click', '.ajax-cart-acq-remove', async function(e) {
        const btn = $(this);
        const itemId = btn.data('item-id');
        const row = $(`#cart-row-${itemId}`);
        const subTotalSpan = $('#cart-subtotal');
        const grandTotalSpan = $('#cart-grand-total');

        // Haptic Feedback
        gsap.to(btn[0], { scale: 0.8, rotate: 15, duration: 0.1, yoyo: true, repeat: 1 });

        if (btn.hasClass('processing')) return;
        btn.addClass('processing');

        try {
            const response = await fetch(`/api/cart/remove/${itemId}`, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });
            const result = await response.json();

            if (result.status === 'success') {
                gsap.killTweensOf(row[0]); // PREVENT CONFLICTS
                
                // Fetch the new full state from the unified API
                const stateResponse = await fetch('/api/cart');
                const fullCart = await stateResponse.json();
                
                console.log("Elite Status: Initiating Vertical Collapse for ID", itemId);
                
                // Vertical Collapse Reflow
                gsap.to(row[0], {
                    height: 0,
                    opacity: 0,
                    scale: 0.9,
                    margin: 0,
                    padding: 0,
                    duration: 0.7,
                    ease: "expo.inOut",
                    onComplete: () => {
                        row.remove();
                        if ($('.cart-item').length === 0) location.reload();
                    }
                });

                // Update Totals
                const obj = { val: parseFloat(grandTotalSpan.text().replace(/[^\d.]/g, '')) || 0 };
                gsap.to(obj, {
                    val: fullCart.total,
                    duration: 0.8,
                    ease: "power2.out",
                    onUpdate: () => {
                        const formatted = `₹${parseFloat(obj.val).toFixed(2)}`;
                        subTotalSpan.text(formatted);
                        grandTotalSpan.text(formatted);
                    }
                });

                // Sync Header
                if (window.syncHeaderCart) {
                    window.syncHeaderCart(fullCart);
                } else {
                    $('#cartCountBadge').text(fullCart.count);
                    if (fullCart.count > 0) $('#cartCountBadge').removeClass('hidden');
                    else $('#cartCountBadge').addClass('hidden');
                }
                
                refreshMiniCart();
            }
        } catch (err) {
            console.error("Cart removal failed:", err);
        } finally {
            btn.removeClass('processing');
        }
    });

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

            if (isNaN(distance) || distance < 0) {
                // Hide section if expired or invalid
                const section = document.getElementById('boutique-sale');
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

    // 11. Intersection Observer for Scroll Animations
    const initScrollAnimations = () => {
        const observerOptions = {
            threshold: 0.15,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate-active');
                    // Once animated, stop observing if we don't want repeat animations
                    // observer.unobserve(entry.target); 
                }
            });
        }, observerOptions);

        document.querySelectorAll('.animate-on-scroll').forEach(el => observer.observe(el));
    };

    // 12. Gemini AI Help Desk Interaction
    let aiHelpDeskInitialized = false;
    const initAIHelpDesk = () => {
        if (aiHelpDeskInitialized) return;
        
        const bubble = document.getElementById('chatBubble');
        const windowEl = document.getElementById('chatWindow');
        const closeBtn = document.getElementById('closeChat');
        const form = document.getElementById('chatForm');
        const input = document.getElementById('chatInput');
        const messagesArea = document.getElementById('chatMessages');
        const chipsContainer = document.getElementById('chatChips');
        const aiTyping = document.getElementById('aiTyping');

        if (!bubble || !windowEl) {
            // Silently skip if chatbot components are not present on this page
            return;
        }

        console.log("AI Help Desk: Initializing listeners & chips...");
        aiHelpDeskInitialized = true;

        // Initialize Suggestion Chips
        const chips = [
            { label: "📍 Track My Order", query: "Where is my order?" },
            { label: "✨ Recommend Masterpiece", query: "Recommend a masterpiece for me." },
            { label: "📦 Return Policy", query: "What is your return policy?" },
            { label: "👜 What's in my bag?", query: "What is currently in my bag?" }
        ];

        if (chipsContainer) {
            chipsContainer.innerHTML = chips.map(chip => `
                <button class="chat-chip bg-white hover:bg-boutique-gold hover:text-white text-boutique-dark px-3 py-1.5 rounded-full border border-gray-100 text-[9px] font-bold uppercase tracking-wider transition-all duration-300 whitespace-nowrap" data-query="${chip.query}">
                    ${chip.label}
                </button>
            `).join('');

            chipsContainer.addEventListener('click', (e) => {
                const btn = e.target.closest('.chat-chip');
                if (btn) {
                    const query = btn.dataset.query;
                    sendMessage(query);
                }
            });
        }

        const toggleChat = (e) => {
            if (e) {
                e.preventDefault();
                e.stopPropagation(); // Shield from site-wide click highjackers
            }
            const isHidden = windowEl.classList.contains('hidden');
            if (isHidden) {
                windowEl.classList.remove('hidden');
                // Force a reflow for CSS transitions
                windowEl.offsetHeight;
                windowEl.classList.remove('opacity-0', 'translate-y-10');
                if (input) input.focus();
                
                // Ensure bubble is pulsed only when chat is closed
                if (bubble) bubble.querySelector('.animate-ping')?.classList.add('hidden');
            } else {
                windowEl.classList.add('opacity-0', 'translate-y-10');
                setTimeout(() => {
                    windowEl.classList.add('hidden');
                    if (bubble) bubble.querySelector('.animate-ping')?.classList.remove('hidden');
                }, 500);
            }
        };

        if (bubble) {
            bubble.classList.remove('hidden'); // Ensure base visibility
            bubble.addEventListener('click', toggleChat);
        }
        if (closeBtn) closeBtn.addEventListener('click', toggleChat);

        const appendMessage = (text, isUser = false) => {
            if (!messagesArea) return;
            const msgDiv = document.createElement('div');
            msgDiv.className = `flex flex-col gap-2 ${isUser ? 'items-end ml-auto' : 'items-start mr-auto'} max-w-[85%] animate-in fade-in slide-in-from-bottom-2 duration-300`;
            
            // Convert simple markdown-like lists to HTML
            const formattedText = text.replace(/^- (.*)$/gm, '<li class="ml-4">$1</li>');
            const finalHtml = formattedText.includes('<li') ? `<ul class="list-disc space-y-1 font-inter">${formattedText}</ul>` : formattedText;

            msgDiv.innerHTML = `
                <div class="${isUser ? 'bg-boutique-gold text-white rounded-tr-none shadow-boutique-gold' : 'bg-white text-boutique-dark rounded-tl-none border border-gray-100'} p-4 rounded-2xl shadow-sm text-sm">
                    <p class="leading-relaxed font-inter">${finalHtml}</p>
                </div>
                ${!isUser ? '<span class="text-[8px] font-bold uppercase tracking-widest text-gray-400 ml-1">Concierge</span>' : ''}
            `;
            
            messagesArea.appendChild(msgDiv);
            messagesArea.scrollTop = messagesArea.scrollHeight;
        };

        const sendMessage = async (message) => {
            if (!message) return;
            appendMessage(message, true);
            
            // Show Typing Indicator
            if (aiTyping && messagesArea) {
                aiTyping.classList.remove('hidden');
                messagesArea.appendChild(aiTyping); 
                messagesArea.scrollTop = messagesArea.scrollHeight;
            }

            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message })
                });
                const data = await response.json();
                
                if (aiTyping) aiTyping.classList.add('hidden');
                appendMessage(data.response || "I apologize, my literary connections are momentarily unstable.");
            } catch (err) {
                if (aiTyping) aiTyping.classList.add('hidden');
                appendMessage("I apologize, but I seem to have lost my train of thought. Please try again.");
                console.error("Chat Error:", err);
            }
        };

        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                const message = input.value.trim();
                if (message) {
                    sendMessage(message);
                    input.value = '';
                }
            });
        }
    };

    // Master Initialization
    const initAll = () => {
        console.log("Boutique System: Master Init Start.");
        initBillboardSlider();
        initCountdownTimer();
        initScrollAnimations();
        initAIHelpDesk();
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initAll);
    } else {
        initAll();
    }
});
