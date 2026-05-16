const revealElements = document.querySelectorAll('.reveal');

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
        }
    });
}, {
    threshold: 0.15,
});

revealElements.forEach((el) => observer.observe(el));

const mobileToggle = document.querySelector('.mobile-menu-toggle');
const mobileNav = document.querySelector('.mobile-nav');

if (mobileToggle && mobileNav) {
    mobileToggle.addEventListener('click', () => {
        mobileNav.classList.toggle('visible');
        const isOpen = mobileNav.classList.contains('visible');
        mobileToggle.setAttribute('aria-expanded', String(isOpen));
    });
}

const carousel = document.querySelector('.home-carousel');
if (carousel) {
    const slides = carousel.querySelectorAll('.home-carousel__slide');
    const prevButton = carousel.querySelector('.carousel-btn--prev');
    const nextButton = carousel.querySelector('.carousel-btn--next');
    const indicators = carousel.querySelectorAll('.carousel-indicator');
    let activeIndex = 0;
    let autoAdvance = null;

    const updateCarousel = (index) => {
        activeIndex = (index + slides.length) % slides.length;
        slides.forEach((slide, slideIndex) => {
            slide.classList.toggle('active', slideIndex === activeIndex);
        });
        indicators.forEach((indicator, indicatorIndex) => {
            indicator.classList.toggle('active', indicatorIndex === activeIndex);
        });
    };

    const nextSlide = () => updateCarousel(activeIndex + 1);
    const prevSlide = () => updateCarousel(activeIndex - 1);

    nextButton?.addEventListener('click', () => {
        nextSlide();
        clearInterval(autoAdvance);
    });
    prevButton?.addEventListener('click', () => {
        prevSlide();
        clearInterval(autoAdvance);
    });

    indicators.forEach((indicator) => {
        const targetIndex = Number(indicator.dataset.slide);
        indicator.addEventListener('click', () => {
            updateCarousel(targetIndex);
            clearInterval(autoAdvance);
        });
    });

    autoAdvance = setInterval(nextSlide, 6000);
}

document.querySelectorAll('.contact-form').forEach((form) => {
    form.addEventListener('submit', (event) => {
        event.preventDefault();
        alert('Thanks! We received your message and will contact you shortly.');
        form.reset();
    });
});
