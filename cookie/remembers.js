/*
 * What this site remembers: the one list of everything taylordwraps.github.io keeps on a visitor's device. It keeps
 * nothing (the wrap page keeps a chosen look only in the address), so the list is empty and the card says so in
 * one sentence, with no button. The cookie in the corner of every page shows it. The pattern, and the two rules:
 * my-template patterns/the-cookie/README.md.
 *
 * Before this site keeps anything at all, the name goes here first, with an answer (taylordwraps-remember), and
 * python3 -I cookie/check-remembers.py . must still print ok.
 */
window.REMEMBERS = {
  prefix: "taylordwraps-",
  address: "taylordwraps.github.io",

  items: [],

  /* The shop's reading room and its procedures are served at this same address, each under its own path. */
  beside: [
    {
      title: "Kept by the record of changes",
      lead: "The record of changes (the AstroLog) is a separate set of pages at this same address, so what it keeps sits in the same storage. It wears the welcome kit, and keeps these three only once you make a choice there.",
      items: [
        {
          key: "taylordwraps-astrolog",
          name: "How those pages look",
          text: "The scheme, motion and contrast you chose there, and that you have seen its welcome.",
          shown: false,
        },
        {
          key: "taylordwraps-astrolog:visits",
          name: "The last visit there",
          text: "When those pages were last opened on this device, so they can show what is new since.",
          shown: false,
        },
        {
          key: "taylordwraps-astrolog:remember",
          name: "The answer given there",
          text: "Kept only if you ask those pages not to remember: the one word “no”.",
          shown: true,
        },
      ],
      caveat: "This site keeps nothing itself, so there is no button here. The record of changes has a cookie of its own, with its own button.",
    },
    {
      title: "Other pages at this address",
      lead: "The shop's reading room and its procedures are served at this same address, each under its own path. They keep nothing on your device either.",
    },
  ],

  /* Nothing here touches the browser's storage. */
  writers: {},

  /* Every file these pages need comes from this address, the Anton heading font included (since 13 December 2026;
     before then it came from Google Fonts). */
  loadsFrom: [],

  words: {
    label: "What this site remembers",
    title: "What this site remembers",
    none: "This site keeps nothing on your device: nothing in the browser's storage, and no cookies. A wrap you design keeps its look only in the page's address, so a link carries it.",
    sent: "Nothing is sent anywhere. Every file these pages need comes from this address, the Anton heading font included: there are no trackers, no forms and no cookies. The cookie in the corner is a drawing.",
  },
};
