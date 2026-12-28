## Pages

- Phone first: every page works at 360 px wide, and is checked at a phone and a desktop width.
- Every page has its own title and description, and an Open Graph image.
- URLs are lowercase, Latin, kebab-case, stable: an item's slug is made from its name once, at creation,
  and never changes, so a renamed item keeps its URL.
- An unknown URL shows the site's 404 page, with a way back.

## Lists

- Items are sorted the way the business lists them (a manual order), else by name.
- An empty list or a filter with no match says so and offers to clear the filter.

## Images

- Served resized and in a modern format through `next/image`, never the source file.
- Every image has an alt text: the site's own images from `locales/`, images uploaded in the admin from
  their media item; empty when the image is decoration only.

## Forms

- A form asks only for what is needed, the rest is optional.
- A sent form says so on the page; a failed one says what to do and keeps what was typed.
- Nothing fails silently.
