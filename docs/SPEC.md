# Spec: Fermentation Station

## Goal

{{What the site should achieve. Known so far: a one-page demo shop with six ferments, Saturday workshops, a sampler box, a quiz and a basket.}}

## Why

{{Who it is for and what it does for them. Reasons let the agent make the calls this document doesn't cover.}}

## Maturity

{{prototype | production}}

- **prototype**: speed beats polish. Stubbing non-core parts is fine, as long as the final message says what was stubbed.
- **production**: finish every item in the definition of done, including error handling and edge cases.

A person reviews the diff at both levels.

## Definition of done

Each item should be something you can check by running, opening or looking at the result.

- [ ] {{e.g. the page works at phone, tablet and desktop widths with no sideways scroll and no console errors}}
- [ ] {{e.g. the basket, quiz and menu work with the keyboard alone}}
- [ ] {{e.g. the page is live at its own address and link previews show the picture}}

## Constraints

- The page must say that the shop is made up and that nothing is for sale. Prices, wait times, class times and policies are samples.
- The photos are AI-generated. Check the terms of Magnific and Google before using them on a real site.
- The page keeps working with scripting off and respects reduced motion, as described in `README.md`.
- {{Anything else fixed: hosting, budget, deadline.}}

## Out of scope

- Real payment and delivery. Check out only saves a demo order through the local `server.py`.
- {{Anything else nobody should spend time on.}}
