# NeuralNest

A modern, fully responsive marketing site for **NeuralNest** — a tech-focused
platform for AI tools, programming tutorials, and student learning resources.

Built with plain **HTML, CSS, and JavaScript** — no frameworks, no build step.

## Highlights

- Clean, futuristic, minimal UI with a dark theme and purple → blue gradient accents
- Sticky navbar with smooth scrolling and active-section highlighting
- Mobile-first responsive layout (Flexbox + CSS Grid) with a hamburger menu
- Animated hero with gradient blobs, a grid overlay, and counting stat tiles
- Reveal-on-scroll animations (`IntersectionObserver`), animated buttons & cards
- Accessible: semantic HTML5, skip link, aria attributes, keyboard-friendly
- Contact form with client-side validation and inline error messages
- SEO-friendly: meta description, keywords, Open Graph tags, semantic landmarks
- Zero dependencies (just one Google Fonts stylesheet)

## Sections

1. **Home / Hero** — tagline "Build Your Future with AI" + CTA buttons (Get Started, Explore) + stats
2. **About** — intro, mission, vision, and an animated orbit visual
3. **Services** — AI Tools, Coding Tutorials, Student Resources
4. **Blog** — card layout for articles (title, image, description, read-more)
5. **Contact** — validated form (Name, Email, Message) + social media icons
6. **Footer** — link columns, copyright, and back-to-top button

## Project structure

```
.
├── index.html              # semantic markup for all sections
├── assets/
│   ├── css/
│   │   └── styles.css      # design tokens, components, responsive rules
│   └── js/
│       └── main.js         # navbar, reveals, counters, form, back-to-top
└── README.md
```

## Run locally

The site is static — open `index.html` directly, or serve the folder:

```bash
# any static server works, e.g.:
python3 -m http.server 8000
# then visit http://localhost:8000
```

## Browser support

Targets evergreen browsers (Chrome, Edge, Firefox, Safari). Uses
`backdrop-filter`, CSS Grid, and `IntersectionObserver`. Respects
`prefers-reduced-motion`.
