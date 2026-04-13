/* Premium Booksaw Loader - 4th Wall Deadpool Escalation */
document.addEventListener("DOMContentLoaded", () => {
    const loader = document.getElementById("premium-loader");
    const bookCore = document.getElementById("anim-book-core");
    const speechBubble = document.getElementById("loader-speech-bubble");
    
    let isLoaderActive = true;
    let elapsedSeconds = 0;
    let escalationInterval = null;

    const quotes = {
        level1: [ // 5-10s: Snarky
            "Five seconds. I’ve already read 'War and Peace' twice. What’s your excuse?",
            "Warning: The book pages are getting paper cuts from flipping this fast. Send help.",
            "Still waiting? I’d offer you a seat, but I’m literally just a UI component."
        ],
        level2: [ // 10-15s: Meta/Frustrated
            "Oh, look at you, still staring. Do I have something on my cover?",
            "I’m starting to think the 'Search' button was just a suggestion. A prank, maybe?",
            "Plot twist: The data was inside you all along! (Just kidding, it’s stuck in a server in Ohio)."
        ],
        level3: [ // 15s+: Total Meltdown
            "15 seconds?! I’m not a loader anymore, I’m a hostage. Tell my wife, 'The Scrollbar,' I love her.",
            "Is the developer still at lunch? I’ve developed digital carpal tunnel from flipping these pages!",
            "If I reach 20 seconds, I’m deleting the 'Buy Now' button. Don't test me, I have access to the DOM."
        ]
    };

    const triggerQuote = (level) => {
        if (!isLoaderActive || !speechBubble) return;
        const array = quotes[level];
        const randomQuote = array[Math.floor(Math.random() * array.length)];
        speechBubble.innerText = randomQuote;
        speechBubble.classList.add('show');
    };

    // Main Escalation Timer
    escalationInterval = setInterval(() => {
        if (!isLoaderActive) return;
        elapsedSeconds++;

        // 5s: Level 1 Escalation
        if (elapsedSeconds === 5) {
            triggerQuote('level1');
        }

        // 10s: Level 2 Escalation (Speedup + Shake)
        if (elapsedSeconds === 10) {
            triggerQuote('level2');
            if (bookCore) {
                bookCore.classList.add('fast-flip');
            }
            if (speechBubble) {
                speechBubble.classList.add('bubble-shake');
            }
        }

        // 15s: Level 3 Escalation (Red Bubble + Glitch)
        if (elapsedSeconds === 15) {
            triggerQuote('level3');
            if (speechBubble) {
                speechBubble.classList.add('level-3-meltdown');
            }
            if (bookCore) {
                bookCore.classList.add('book-glitch');
            }
        }
        
        // Randomly refresh quote if still stuck every 4s after 5s
        if (elapsedSeconds > 5 && elapsedSeconds % 4 === 0) {
            const level = elapsedSeconds >= 15 ? 'level3' : (elapsedSeconds >= 10 ? 'level2' : 'level1');
            triggerQuote(level);
        }
    }, 1000);

    // The 'Transition Out' Close Book Animation
    const hideLoader = () => {
        if (!isLoaderActive) return;
        isLoaderActive = false;
        
        clearInterval(escalationInterval);

        if (speechBubble) {
            speechBubble.classList.remove('show');
        }

        // Ensure small perception window for fast loads
        setTimeout(() => {
            if (loader && bookCore) {
                // 1. Snap/Slam Shut the Book
                bookCore.classList.remove('fast-flip', 'book-glitch');
                bookCore.classList.add('closing');
                
                // 2. Premium Fade/Scale Exit
                setTimeout(() => {
                    loader.style.opacity = '0';
                    loader.style.pointerEvents = 'none';
                    
                    // 3. Staggered Hero Entry (GSAP or Standard)
                    const heroTitle = document.querySelector('.banner-title');
                    const heroBook = document.querySelector('.banner-image');
                    
                    if (window.gsap) {
                        gsap.fromTo(heroTitle, { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: "power4.out" });
                        gsap.fromTo(heroBook, { scale: 0.9, opacity: 0 }, { scale: 1, opacity: 1, duration: 1.2, ease: "back.out(1.7)" });
                    }
                    
                    setTimeout(() => {
                        loader.remove();
                    }, 1000);
                }, 500); 
            } else if (loader) {
                // Fallback if elements missing
                loader.remove();
            }
        }, 300);
    };

    // Tie hideLoader to window lifecycle events
    window.addEventListener("load", hideLoader);
});
