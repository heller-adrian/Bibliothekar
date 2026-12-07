from __future__ import annotations

from html import escape
import re
from app import __version__
from app.library_runtime import get_current_library
from app.ui_i18n import I18N_UI_JS


BIBLIOTHEKAR_CSS = r"""
:root {
  --bk-paper: #f4f1e8;
  --bk-paper-2: #ebe6da;
  --bk-surface: #fbf9f3;
  --bk-surface-2: #f0ece2;
  --bk-ink: #122033;
  --bk-muted: #66717e;
  --bk-line: #d9d2c5;
  --bk-red: #db3b3f;
  --bk-blue: #1974c6;
  --bk-yellow: #f3b82f;
  --bk-green: #37ad78;
  --bk-danger: #cf3d45;
  --bk-shadow: 0 10px 30px rgb(18 32 51 / 0.08);
  --bk-radius: 16px;
}

html[data-bk-theme="dark"] {
  --bk-paper: #0c1115;
  --bk-paper-2: #12191e;
  --bk-surface: #171f25;
  --bk-surface-2: #202930;
  --bk-ink: #f4f1e8;
  --bk-muted: #a8b1b9;
  --bk-line: #303b43;
  --bk-red: #ee5155;
  --bk-blue: #4b9be2;
  --bk-yellow: #f5c451;
  --bk-green: #55cb94;
  --bk-danger: #f06a70;
  --bk-shadow: 0 12px 34px rgb(0 0 0 / 0.28);
}

html[data-bk-theme="light"] { color-scheme: light; }
html[data-bk-theme="dark"] { color-scheme: dark; }

/* 0.22.1: alte Seitenvariablen an das gemeinsame Theme anbinden. */
html[data-bk-theme="light"] {
  --background: var(--bk-paper);
  --surface: var(--bk-surface);
  --surface-2: var(--bk-surface-2);
  --surface-3: #e7e1d6;
  --panel-soft: var(--bk-surface-2);
  --border: var(--bk-line);
  --text: var(--bk-ink);
  --muted: var(--bk-muted);
  --accent: var(--bk-blue);
  --success: var(--bk-green);
  --warning: #b98514;
  --danger: var(--bk-danger);
}
html[data-bk-theme="dark"] {
  --background: var(--bk-paper);
  --surface: var(--bk-surface);
  --surface-2: var(--bk-surface-2);
  --surface-3: #28333b;
  --panel-soft: var(--bk-surface-2);
  --border: var(--bk-line);
  --text: var(--bk-ink);
  --muted: var(--bk-muted);
  --accent: var(--bk-blue);
  --success: var(--bk-green);
  --warning: var(--bk-yellow);
  --danger: var(--bk-danger);
}

body[data-bk-area="import"] {
  --bk-area-accent: var(--bk-red);
  --bk-page-bg: #f8efec;
}
body[data-bk-area="workspace"] {
  --bk-area-accent: var(--bk-blue);
  --bk-page-bg: #eef4f8;
}
body[data-bk-area="archive"] {
  --bk-area-accent: var(--bk-yellow);
  --bk-page-bg: #f8f4e8;
}
body[data-bk-area="assistant"],
body[data-bk-area="metadata"] {
  --bk-area-accent: #7c8790;
  --bk-page-bg: #f1f2ef;
}
html[data-bk-theme="dark"] body[data-bk-area="import"] { --bk-page-bg: #120f11; }
html[data-bk-theme="dark"] body[data-bk-area="workspace"] { --bk-page-bg: #0c1217; }
html[data-bk-theme="dark"] body[data-bk-area="archive"] { --bk-page-bg: #14120c; }
html[data-bk-theme="dark"] body[data-bk-area="assistant"],
html[data-bk-theme="dark"] body[data-bk-area="metadata"] { --bk-page-bg: #0f1418; }

html[data-bk-theme] body.bibliothekar-redesign,
html[data-bk-theme] body.bibliothekar-redesign main {
  background: var(--bk-page-bg, var(--bk-paper)) !important;
  color: var(--bk-ink) !important;
}
html[data-bk-theme] body.bibliothekar-redesign::before {
  background: var(--bk-page-bg, var(--bk-paper)) !important;
}

body.bibliothekar-redesign {
  margin: 0 !important;
  padding: 0 !important;
  background: var(--bk-page-bg, var(--bk-paper)) !important;
  color: var(--bk-ink) !important;
  min-height: 100vh;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  -webkit-font-smoothing: antialiased;
}
body.bibliothekar-redesign button,
body.bibliothekar-redesign input,
body.bibliothekar-redesign select,
body.bibliothekar-redesign textarea {
  font: inherit;
}

body.bibliothekar-redesign::before {
  background: var(--bk-page-bg, var(--bk-paper)) !important;
}

body.bibliothekar-redesign main {
  width: min(1440px, calc(100% - 48px)) !important;
  box-sizing: border-box;
  margin-left: auto !important;
  margin-right: auto !important;
  padding-top: 22px !important;
  padding-left: 18px !important;
  padding-right: 18px !important;
}

body.bibliothekar-redesign .page-intro,
body.bibliothekar-redesign .global-navigation-bar,
body.bibliothekar-redesign .page-navigation {
  display: none !important;
}

body.bibliothekar-redesign .command-header {
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
  padding-top: 0 !important;
}

body.bibliothekar-redesign .command-header .toolbar {
  margin-top: 0 !important;
}

body.bibliothekar-redesign .card,
body.bibliothekar-redesign .job,
body.bibliothekar-redesign .event-card,
body.bibliothekar-redesign .intro,
body.bibliothekar-redesign .selection-bar,
body.bibliothekar-redesign .source-device-card,
body.bibliothekar-redesign .result,
body.bibliothekar-redesign .child-event,
body.bibliothekar-redesign .suggestion-card {
  background: var(--bk-surface) !important;
  border-color: var(--bk-line) !important;
  box-shadow: none !important;
}

body.bibliothekar-redesign .card,
body.bibliothekar-redesign .job,
body.bibliothekar-redesign .event-card,
body.bibliothekar-redesign .intro {
  border-radius: var(--bk-radius) !important;
}

body.bibliothekar-redesign .muted,
body.bibliothekar-redesign .subtitle,
body.bibliothekar-redesign .section-description,
body.bibliothekar-redesign .status-detail,
body.bibliothekar-redesign .job-description,
body.bibliothekar-redesign .job-time,
body.bibliothekar-redesign .event-folder,
body.bibliothekar-redesign .meta,
body.bibliothekar-redesign .path {
  color: var(--bk-muted) !important;
}

body.bibliothekar-redesign button,
body.bibliothekar-redesign select,
body.bibliothekar-redesign input,
body.bibliothekar-redesign textarea {
  background: var(--bk-surface-2) !important;
  color: var(--bk-ink) !important;
  border-color: var(--bk-line) !important;
  box-shadow: none !important;
}

body.bibliothekar-redesign button {
  border-radius: 11px !important;
}

body.bibliothekar-redesign button.primary,
body.bibliothekar-redesign .primary,
body.bibliothekar-redesign .plan-button,
body.bibliothekar-redesign .sort-apply-button {
  background: var(--bk-blue) !important;
  border-color: var(--bk-blue) !important;
  color: #fff !important;
}

body.bibliothekar-redesign .danger-button {
  background:var(--bk-danger) !important;
  border-color:var(--bk-danger) !important;
  color:#fff !important;
}

body.bibliothekar-redesign .warning-button {
  border-color: var(--bk-yellow) !important;
  color: var(--bk-ink) !important;
}

body[data-bk-area="workspace"] #new-event-button {
  background: var(--bk-blue) !important;
  border-color: var(--bk-blue) !important;
  color: #fff !important;
}
body[data-bk-area="workspace"] .bk-positive-action {
  background: var(--bk-blue) !important;
  border-color: var(--bk-blue) !important;
  color: #fff !important;
}
body[data-bk-area="workspace"] #apply-saved-event-button {
  background: var(--bk-blue) !important;
  border-color: var(--bk-blue) !important;
  color: #fff !important;
}
body[data-bk-area="workspace"] span.badge.success.metadata-ok {
  color: var(--bk-blue) !important;
  -webkit-text-fill-color: var(--bk-blue) !important;
  border-color: var(--bk-blue) !important;
}
body[data-bk-area="archive"] .archive-check-card {
  border-left: 4px solid var(--bk-yellow) !important;
}
body[data-bk-area="archive"] .archive-verify-button {
  background: var(--bk-yellow) !important;
  border-color: var(--bk-yellow) !important;
  color: #201a0b !important;
  font-weight: 700 !important;
}

body.bibliothekar-redesign .status-value,
body.bibliothekar-redesign .success-text,
body.bibliothekar-redesign .badge.success {
  color: var(--bk-green) !important;
}

body.bibliothekar-redesign .badge,
body.bibliothekar-redesign .status-chip {
  border-radius: 999px !important;
}

body.bibliothekar-redesign .progress {
  background: var(--bk-paper-2) !important;
}

body.bibliothekar-redesign .progress > div {
  background: var(--bk-blue) !important;
}

body.bibliothekar-redesign .progress > div.completed {
  background: var(--bk-green) !important;
}

body.bibliothekar-redesign #global-task-fab,
body.bibliothekar-redesign > .global-task-panel {
  display: none !important;
}

html[data-bk-theme="light"] body.bibliothekar-redesign .command-header,
html[data-bk-theme="light"] body.bibliothekar-redesign .workspace-layout,
html[data-bk-theme="light"] body.bibliothekar-redesign .day-list,
html[data-bk-theme="light"] body.bibliothekar-redesign .events-list,
html[data-bk-theme="light"] body.bibliothekar-redesign .archive-list {
  color: var(--bk-ink) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign .day-card,
html[data-bk-theme="light"] body.bibliothekar-redesign .tree,
html[data-bk-theme="light"] body.bibliothekar-redesign .preview,
html[data-bk-theme="light"] body.bibliothekar-redesign .selection-bar,
html[data-bk-theme="light"] body.bibliothekar-redesign .toolbar,
html[data-bk-theme="light"] body.bibliothekar-redesign .event-card {
  background: var(--bk-surface) !important;
  color: var(--bk-ink) !important;
  border-color: var(--bk-line) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign .day-card.selected {
  background: #e8f1f8 !important;
  border-color: var(--bk-blue) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign .planned-check {
  background: #fff !important;
  border-color: var(--bk-line) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign .planned-check:checked {
  background: var(--bk-blue) !important;
  border-color: var(--bk-blue) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign .planned-check:checked::after {
  color: #fff !important;
}

/* Gemeinsamer App-Rahmen */
.bk-shell {
  --bk-page-bridge-height: clamp(9px, .8vw, 13px);
  --bk-tab-page-mask: clamp(3px, .35vw, 5px);
  position: sticky;
  top: 0;
  z-index: 3000;
  display: grid;
  grid-template-columns: minmax(190px, 235px) minmax(0, 1fr) auto;
  align-items: end;
  gap: 14px;
  min-height: 78px;
  margin-bottom: var(--bk-page-bridge-height);
  padding: 14px clamp(18px, 2vw, 30px) 0;
  background: #15222c;
  border-bottom: 0;
  color: #f8f4e9;
  overflow: visible;
  isolation: isolate;
}
.bk-shell::after {
  content: "";
  position: absolute;
  z-index: 25;
  left: 0;
  right: 0;
  bottom: calc(-1 * var(--bk-page-bridge-height));
  height: calc(var(--bk-page-bridge-height) + var(--bk-tab-page-mask));
  background: var(--bk-page-bg, var(--bk-paper));
  pointer-events: none;
}

.bk-brand,
.bk-tabs,
.bk-shell-actions {
  position: relative;
}
.bk-brand,
.bk-shell-actions {
  z-index: 50;
}

.bk-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  align-self: center;
  min-width: 0;
  padding-bottom: 15px;
  color: #fff;
  text-decoration: none;
  font-size: 1.25rem;
  font-weight: 800;
  letter-spacing: -0.025em;
}

.bk-mark {
  position: relative;
  width: 29px;
  height: 29px;
  flex: 0 0 29px;
}
.bk-mark span {
  position: absolute;
  width: 17px;
  height: 17px;
}
.bk-mark .y { left: 0; top: 0; background: var(--bk-yellow); }
.bk-mark .r { left: 0; bottom: 0; background: var(--bk-red); }
.bk-mark .b { right: 0; bottom: 2px; background: var(--bk-blue); }

.bk-tabs {
  --bk-tab-overlap: clamp(24px, 3vw, 64px);
  --bk-tab-seam-bleed: clamp(2px, .28vw, 4px);
  --bk-edge-gradient-width: clamp(22px, 2vw, 38px);
  display: flex;
  align-items: flex-end;
  justify-content: stretch;
  width: 100%;
  min-width: 0;
  overflow: visible;
  isolation: auto;
  z-index: auto;
  margin-bottom: 0;
}
.bk-tab {
  --bk-tab-accent: #87939a;
  --bk-tab-bg: #5f686d;
  --bk-tab-edge-gradient: linear-gradient(to right, transparent, transparent);
  --bk-tab-motion-tail: 9px;
  position: relative;
  flex: 1 1 0;
  min-width: 0;
  height: 57px;
  margin-left: calc(0px - var(--bk-tab-overlap));
  padding: 0 48px;
  border: 0 !important;
  border-radius: 0 !important;
  background: transparent !important;
  color: #fff !important;
  text-align: center;
  text-decoration: none;
  font: inherit;
  font-weight: 780;
  white-space: nowrap;
  display: grid;
  place-items: center;
  cursor: pointer;
  isolation: isolate;
  -webkit-tap-highlight-color: transparent;
  -webkit-touch-callout: none;
  user-select: none;
  transform: translateY(0);
  transition:
    transform 150ms cubic-bezier(.2,.8,.2,1),
    filter 150ms ease;
  will-change: transform;
}
.bk-tab:focus {
  outline: none;
}
.bk-tab:focus-visible {
  outline: 2px solid color-mix(in srgb, var(--bk-tab-accent) 72%, #fff);
  outline-offset: -5px;
}
.bk-tab:first-child { margin-left: 0; }
.bk-tab[data-area="import"] { --bk-tab-accent: var(--bk-red); }
.bk-tab[data-area="workspace"] { --bk-tab-accent: var(--bk-blue); }
.bk-tab[data-area="archive"] { --bk-tab-accent: var(--bk-yellow); }

/* Eigentliche Reiterfläche. Inaktive Reiter bleiben eigenständige Karten. */
.bk-tab::before {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  left: calc(0px - var(--bk-tab-seam-bleed));
  right: calc(0px - var(--bk-tab-seam-bleed));
  z-index: 1;
  background:
    var(--bk-tab-edge-gradient),
    linear-gradient(
      to bottom,
      var(--bk-tab-accent) 0,
      var(--bk-tab-accent) 5px,
      var(--bk-tab-bg) 5px,
      var(--bk-tab-bg) 100%
    );
  border-radius: 17px 17px 0 0;
  transform: perspective(108px) rotateX(7deg);
  transform-origin: center bottom;
  backface-visibility: hidden;
  box-shadow: none;
  pointer-events: none;
}

/*
 * Bewegungsreserve:
 * Inaktive Karten reichen unsichtbar unter den Seiten-Puffer. Dadurch kann
 * die Karte beim Hover/Klick nach oben gleiten, ohne unten die dunkle
 * Headerfläche freizulegen. Die Reserve liegt weiterhin hinter dem
 * Seiten-Puffer und hinter dem aktiven Reiter.
 */
.bk-tab:not(.active)::before {
  bottom: calc(-1 * var(--bk-tab-motion-tail));
}

/*
 * Aktiver Reiter + Seitenfläche:
 * Keine angeklebten Schultern mehr. Der aktive Reiter läuft direkt in den
 * seitenfarbigen Header-Puffer hinein und bildet mit der Seite eine Fläche.
 */

.bk-tab-label,
.bk-tab-mobile-label {
  position: relative;
  z-index: 2;
  display: block;
  width: 100%;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.bk-tab-mobile-label { display: none; }

/* Stapelreihenfolge: aktive Karte vorn; innere Abschlüsse verschwinden dahinter. */
.bk-tabs-active-import .bk-tab[data-area="import"] { z-index: 30; }
.bk-tabs-active-import .bk-tab[data-area="workspace"] { z-index: 20; }
.bk-tabs-active-import .bk-tab[data-area="archive"] { z-index: 10; }

.bk-tabs-active-workspace .bk-tab[data-area="import"] { z-index: 20; }
.bk-tabs-active-workspace .bk-tab[data-area="workspace"] { z-index: 30; }
.bk-tabs-active-workspace .bk-tab[data-area="archive"] { z-index: 20; }

.bk-tabs-active-archive .bk-tab[data-area="import"] { z-index: 10; }
.bk-tabs-active-archive .bk-tab[data-area="workspace"] { z-index: 20; }
.bk-tabs-active-archive .bk-tab[data-area="archive"] { z-index: 30; }

/*
 * Staffelungsverlauf:
 * Der Verlauf beginnt wieder an der VERDECKTEN Außenkante des jeweils
 * hinteren Reiters. Sein kräftiger Anfang liegt damit unter der davor
 * liegenden Karte; sichtbar wird nur der weiche Auslauf hinter der Naht.
 *
 * Das ist absichtlich anders als die vorige 0.22.3-Variante: Dort wurde der
 * stärkste Punkt auf --bk-tab-overlap verschoben. Dadurch wurde an der
 * sichtbaren Naht die Perspektivschräge des hinteren Reiters sichtbar und
 * wirkte spiegelverkehrt zur überdeckenden Karte.
 *
 * Die Gesamtlänge ist jetzt Überlappung + sichtbarer Auslauf. So bleibt die
 * auf Mobilgeräten bereits stimmige Logik erhalten und der Auslauf erscheint
 * auch bei den größeren Desktop-Überlappungen.
 */
/*
 * Untere Maskierung:
 * Die inaktiven Register werden an ihrer Unterkante nicht mehr konstruktiv
 * an die Seite angepasst. Stattdessen liegt die Seitenfarbe wenige Pixel
 * vor ihnen. Der aktive Reiter bleibt durch seinen höheren z-index sichtbar
 * und läuft weiterhin direkt in den Seiten-Puffer.
 */
.bk-tab::after {
  content: none;
}

.bk-tabs-active-import .bk-tab[data-area="archive"] {
  --bk-tab-edge-gradient:
    linear-gradient(
      to right,
      var(--bk-stack-blend) 0,
      transparent calc(var(--bk-tab-overlap) + var(--bk-edge-gradient-width)),
      transparent 100%
    );
}
.bk-tabs-active-archive .bk-tab[data-area="import"] {
  --bk-tab-edge-gradient:
    linear-gradient(
      to left,
      var(--bk-stack-blend) 0,
      transparent calc(var(--bk-tab-overlap) + var(--bk-edge-gradient-width)),
      transparent 100%
    );
}


/* Sonderseiten ohne aktiven Hauptreiter: Assistent und Metadatenkorrektion
 * behalten an beiden Fugen denselben dezenten Staffelungsverlauf. */
.bk-tabs-active-assistant .bk-tab[data-area="workspace"],
.bk-tabs-active-metadata .bk-tab[data-area="workspace"] {
  --bk-tab-edge-gradient:
    linear-gradient(
      to right,
      var(--bk-stack-blend) 0,
      transparent calc(var(--bk-tab-overlap) + var(--bk-edge-gradient-width)),
      transparent 100%
    );
}
.bk-tabs-active-assistant .bk-tab[data-area="archive"],
.bk-tabs-active-metadata .bk-tab[data-area="archive"] {
  --bk-tab-edge-gradient:
    linear-gradient(
      to right,
      var(--bk-stack-blend) 0,
      transparent calc(var(--bk-tab-overlap) + var(--bk-edge-gradient-width)),
      transparent 100%
    );
}

/* Archiv im schmalen Hochformat:
 * Die perspektivisch verjüngte Oberkante des Arbeitsbereich-Reiters wird
 * links um einen zusätzlichen responsiven Bleed verlängert. So bleibt die
 * Fuge Import -> Arbeitsbereich auch auf Handy/engen Fenstern geschlossen. */
@media (max-width: 820px) {
  .bk-capture-heading { display:block; }
  .bk-capture-summary-slot { margin-top:12px; }
  .bk-tabs-active-archive .bk-tab[data-area="workspace"] {
    --bk-tab-edge-gradient:
      linear-gradient(
        to right,
        var(--bk-stack-blend) 0,
        transparent calc(var(--bk-tab-overlap) + var(--bk-edge-gradient-width)),
        transparent 100%
      );
  }
  .bk-tabs-active-archive .bk-tab[data-area="workspace"]::before {
    left: calc(0px - var(--bk-tab-seam-bleed) - var(--bk-tab-seam-bleed));
  }
}

/* Innenliegende obere Rundungen werden unter der vorderen Karte verborgen. */
.bk-tabs-active-import .bk-tab[data-area="workspace"]::before,
.bk-tabs-active-import .bk-tab[data-area="archive"]::before {
  border-top-left-radius: 0;
}
.bk-tabs-active-workspace .bk-tab[data-area="import"]::before {
  border-top-right-radius: 0;
}
.bk-tabs-active-workspace .bk-tab[data-area="archive"]::before {
  border-top-left-radius: 0;
}
.bk-tabs-active-archive .bk-tab[data-area="import"]::before,
.bk-tabs-active-archive .bk-tab[data-area="workspace"]::before {
  border-top-right-radius: 0;
}

/* Alle inaktiven Register behalten dieselbe Grundfarbe. */
html[data-bk-theme="dark"] .bk-tabs {
  --bk-stack-blend: rgb(0 0 0 / .14);
}
html[data-bk-theme="light"] .bk-tabs {
  --bk-stack-blend: rgb(18 32 51 / .09);
}
html[data-bk-theme="dark"] .bk-tab:not(.active) {
  --bk-tab-bg: #5f686d;
  color: #fff !important;
}
html[data-bk-theme="light"] .bk-tab:not(.active) {
  --bk-tab-bg: #d3d6d5;
  color: #1b2731 !important;
}

.bk-tab.active {
  --bk-tab-bg: var(--bk-page-bg, var(--bk-paper));
  height: 66px;
  padding-top: 5px;
  color: var(--bk-ink) !important;
  z-index: 40 !important;
}
.bk-tab.active::before {
  --bk-tab-edge-gradient: linear-gradient(to right, transparent, transparent);
  bottom: calc(-1 * var(--bk-page-bridge-height));
  background:
    var(--bk-tab-edge-gradient),
    linear-gradient(
      to bottom,
      var(--bk-tab-accent) 0,
      var(--bk-tab-accent) 5px,
      var(--bk-page-bg, var(--bk-paper)) 5px,
      var(--bk-page-bg, var(--bk-paper)) 100%
    );
}
.bk-tab:hover:not(.active) {
  transform: translateY(-3px);
}
.bk-tab:active:not(.active),
.bk-tab.is-navigating:not(.active) {
  transform: translateY(-8px);
}

/*
 * Sobald eine inaktive Karte angehoben wird, wird ihre zuvor verdeckte
 * Innenkante wieder zur vollständigen Kartenrundung. Im Ruhezustand bleiben
 * die inneren Rundungen weiterhin verborgen, damit die Registerfugen glatt
 * unter der aktiven Karte verschwinden.
 */
.bk-tab:hover:not(.active)::before,
.bk-tab:active:not(.active)::before,
.bk-tab.is-navigating:not(.active)::before {
  border-top-left-radius: 17px;
  border-top-right-radius: 17px;
}

.bk-tab.active {
  animation: bk-tab-arrive 180ms cubic-bezier(.2,.8,.2,1);
}
@keyframes bk-tab-arrive {
  from { transform: translateY(-6px); }
  to { transform: translateY(0); }
}
@media (prefers-reduced-motion: reduce) {
  .bk-tab {
    transition: none !important;
    animation: none !important;
  }
  .bk-tab:hover:not(.active),
  .bk-tab:active:not(.active),
  .bk-tab.is-navigating:not(.active) {
    transform: none;
  }
}
.bk-shell-actions {
  position: relative;
  z-index: 80;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 9px;
  align-self: center;
  padding-bottom: 14px;
}
.bk-shell-button {
  position: relative;
  min-height: 40px;
  border: 1px solid #40505a;
  border-radius: 999px;
  background: #1d2c36;
  color: #fff;
  padding: 8px 13px;
  font: inherit;
  cursor: pointer;
}
.bk-shell-button:hover { border-color: #7e909c; }
.bk-task-button { display: inline-flex; align-items: center; gap: 8px; }
.bk-task-dot {
  width: 18px; height: 18px; border-radius: 50%;
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--bk-green); color: #10251b; font-size: .72rem; font-weight: 900;
}
.bk-task-count {
  min-width: 20px; height: 20px; border-radius: 999px;
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--bk-yellow); color: #202020; padding: 0 6px;
  font-size: .72rem; font-weight: 850;
}
.bk-assistant-button,
.bk-menu-button {
  width: 44px;
  min-width: 44px;
  max-width: 44px;
  height: 44px;
  min-height: 44px;
  max-height: 44px;
  flex: 0 0 44px;
  box-sizing: border-box;
  padding: 0 !important;
  border-radius: 12px !important;
  align-self: center;
}
.bk-assistant-button {
  display: grid;
  place-items: center;
  color: #fff;
  text-decoration: none;
}
.bk-assistant-button svg {
  width: 19px;
  height: 19px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.bk-assistant-button.active {
  border-color: #8ea0ab;
  background: #2a3943;
}
.bk-menu-button { font-size: 1.18rem; }
.bk-menu,
.bk-task-panel {
  position: absolute;
  z-index: 120;
  right: 0;
  top: calc(100% - 6px);
  width: min(300px, calc(100vw - 28px));
  padding: 7px;
  border: 1px solid var(--bk-line);
  border-radius: 13px;
  background: var(--bk-surface);
  color: var(--bk-ink);
  box-shadow: var(--bk-shadow);
}
.bk-menu[hidden],
.bk-task-panel[hidden] { display: none !important; }
.bk-task-panel.bk-task-panel-portaled,
.bk-menu.bk-menu-portaled {
  position: fixed !important;
  z-index: 10000 !important;
  margin: 0 !important;
}
.bk-menu {
  display: grid;
  gap: 2px;
}
.bk-menu button,
.bk-menu a {
  width: 100%;
  box-sizing: border-box;
  height: 44px;
  min-height: 44px;
  flex: 0 0 44px;
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0 !important;
  border: 0 !important;
  border-radius: 9px !important;
  background: var(--bk-surface-2) !important;
  color: var(--bk-ink) !important;
  text-align: left;
  text-decoration: none;
  line-height: 1.2;
  padding: 0 11px !important;
}
.bk-menu button:hover,
.bk-menu a:hover {
  background: color-mix(in srgb, var(--bk-surface-2) 78%, var(--bk-ink) 8%) !important;
}
.bk-menu-separator {
  height: 1px;
  background: var(--bk-line);
  margin: 4px 7px;
}


.bk-page-heading {
  width: min(1440px, calc(100% - 48px));
  box-sizing: border-box;
  margin: 24px auto 4px;
  padding-left: 18px;
  padding-right: 18px;
}
.bk-page-heading h1 {
  margin: 0;
  color: var(--bk-ink);
  font-size: clamp(2rem, 4.5vw, 2.85rem);
  line-height: 1;
  letter-spacing: -0.045em;
}
.bk-page-heading p {
  margin: 9px 0 0;
  color: var(--bk-muted);
  max-width: 760px;
  line-height: 1.45;
}
.bk-capture-heading {
  display:grid;
  grid-template-columns:minmax(260px,.75fr) minmax(430px,1.25fr);
  align-items:end;
  gap:18px;
}
.bk-capture-heading-copy { min-width:0; }
.bk-capture-summary-slot { min-width:0; }

.bk-workspace-subnav {
  width: min(1440px, calc(100% - 48px));
  box-sizing: border-box;
  margin: 24px auto -2px;
  padding-left: 18px;
  padding-right: 18px;
  display: flex;
  gap: 6px;
  border-bottom: 1px solid var(--bk-line);
}
.bk-workspace-subnav a {
  position: relative;
  padding: 10px 14px;
  color: var(--bk-muted);
  text-decoration: none;
  font-weight: 720;
}
.bk-workspace-subnav a.active { color: var(--bk-ink); }
.bk-workspace-subnav a.active::after {
  content: "";
  position: absolute;
  height: 3px;
  left: 12px;
  right: 12px;
  bottom: -2px;
  background: var(--bk-blue);
  border-radius: 3px;
}

.bk-workspace-links {
  display: flex;
  gap: 6px;
  min-width: 0;
}
.bk-workspace-dock { display: none; }

@media (min-width: 821px) {
  .bk-workspace-subnav {
    position: sticky;
    top: var(--bk-shell-sticky-height, 92px);
    z-index: 3100;
    align-items: center;
    gap: 8px 14px;
    min-height: 49px;
    background: color-mix(in srgb, var(--bk-page-bg) 98%, transparent);
    border-radius: 0 0 15px 15px;
    box-shadow: none;
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
    transition:
      background 180ms ease,
      box-shadow 180ms ease,
      padding-top 180ms ease,
      padding-bottom 180ms ease;
  }
  .bk-workspace-subnav.is-stuck {
    background: color-mix(in srgb, var(--bk-page-bg) 98%, transparent);
    box-shadow: 0 12px 24px -24px rgb(0 0 0 / .55);
    -webkit-backdrop-filter: blur(14px);
    backdrop-filter: blur(14px);
  }
  .bk-workspace-subnav.has-selection-dock {
    padding-top: 3px;
    padding-bottom: 3px;
  }
  .bk-workspace-dock {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    flex: 1 1 auto;
    min-width: 0;
  }
}

@keyframes bk-spin {
  to { transform: rotate(360deg); }
}
button.bk-busy,
.bk-busy {
  cursor: progress !important;
}
button.bk-busy::after {
  content: "";
  width: 14px;
  height: 14px;
  margin-left: 8px;
  display: inline-block;
  vertical-align: -2px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: bk-spin .7s linear infinite;
}
.bk-loading-status::before {
  content: "";
  width: 14px;
  height: 14px;
  margin-right: 8px;
  display: inline-block;
  vertical-align: -2px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: bk-spin .7s linear infinite;
}

.bk-dialog {
  width: min(560px, calc(100vw - 28px));
  border: 1px solid var(--bk-line);
  border-radius: 18px;
  background: var(--bk-surface);
  color: var(--bk-ink);
  padding: 0;
  box-shadow: var(--bk-shadow);
}
.bk-dialog::backdrop { background: rgb(0 0 0 / .52); }
.bk-dialog-body { padding: 20px; }
.bk-dialog-head {
  display: flex; justify-content: space-between; align-items: start; gap: 16px;
  margin-bottom: 18px;
}
.bk-dialog-head h2 { margin: 0; }
.bk-dialog-close {
  width: 38px; min-height: 38px; border-radius: 50%;
  padding: 0;
}
.bk-settings-group {
  padding: 14px 0;
  border-top: 1px solid var(--bk-line);
}
.bk-settings-group:first-of-type { border-top: 0; }
.bk-choice-row { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 9px; }
.bk-folder-layout-heading {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: nowrap;
}
.bk-folder-layout-toggle {
  display: inline-flex; align-items: center; gap: 8px;
  white-space: nowrap; line-height: 1.2; margin-left: auto;
}
#bk-folder-layout-settings input[type="checkbox"],
#bk-folder-layout-settings input[type="radio"] {
  width: 18px !important; min-width: 18px !important;
  height: 18px !important; min-height: 18px !important;
  padding: 0 !important; margin: 0 !important;
  flex: 0 0 18px;
}
#bk-folder-layout-settings input[type="checkbox"] { border-radius: 4px !important; }
#bk-folder-layout-settings input[type="radio"] { border-radius: 50% !important; }
.bk-folder-input-root {
  display: grid; grid-template-columns: 18px minmax(0, 1fr) auto;
  align-items: center; gap: 8px; padding: 7px 9px;
  border: 1px solid var(--bk-line); border-radius: 9px;
}
.bk-folder-input-root strong { white-space: nowrap; }
.bk-choice-row button.active {
  background: var(--bk-ink) !important;
  color: var(--bk-paper) !important;
  border-color: var(--bk-ink) !important;
}
.bk-language-note {
  margin-top: 9px; color: var(--bk-muted); font-size: .9rem;
}

body[data-bk-area="assistant"] main,
body[data-bk-area="metadata"] main {
  min-height: 0 !important;
  background: transparent !important;
}
body[data-bk-area="assistant"] main > .card {
  max-width: 900px;
  margin: 20px 0 0 !important;
  padding: 16px 18px !important;
}

[data-bk-archive-review]:focus {
  outline: none;
}
[data-bk-archive-review]:focus-visible {
  outline: none;
  box-shadow: inset 0 0 0 2px color-mix(in srgb, currentColor 70%, transparent) !important;
}

.bk-help {
  position: relative;
  width: 25px !important;
  min-width: 25px !important;
  min-height: 25px !important;
  height: 25px !important;
  border-radius: 50% !important;
  padding: 0 !important;
  background: var(--bk-muted) !important;
  border: 0 !important;
  color: var(--bk-paper) !important;
  font-size: .8rem !important;
  font-weight: 850;
}
.bk-help::after {
  content: attr(data-help);
  position: absolute;
  left: 50%;
  top: calc(100% + 8px);
  transform: translateX(-50%);
  width: min(300px, 80vw);
  padding: 9px 11px;
  border-radius: 10px;
  background: var(--bk-ink);
  color: var(--bk-paper);
  font-size: .82rem;
  line-height: 1.35;
  font-weight: 500;
  text-align: left;
  box-shadow: var(--bk-shadow);
  opacity: 0;
  pointer-events: none;
  transition: opacity .14s ease;
  z-index: 100;
}
.bk-help:hover::after,
.bk-help:focus-visible::after { opacity: 1; }


/* Importseite */
body.bibliothekar-redesign .import-panel {
  padding: 20px !important;
}
.bk-import-head {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 5px;
}
.bk-import-head h2 { margin: 0; }
.bk-import-history-title { cursor:pointer; }
@media(max-width:700px){.bk-import-history-title + .bk-help{display:none}}
body[data-bk-area="import"] .import-panel {
  border-left: 4px solid var(--bk-red) !important;
}

.bk-source-picker {
  width: 100%;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin: 14px 0 18px;
}
.bk-source-option {
  width: 100%;
  min-width: 0;
  min-height: 76px !important;
  display: grid !important;
  grid-template-columns: 44px minmax(0, 1fr);
  align-items: center;
  gap: 11px;
  margin: 0 !important;
  padding: 11px 13px !important;
  border: 1px solid var(--bk-line) !important;
  border-radius: 12px !important;
  background: var(--bk-surface-2) !important;
  color: var(--bk-ink) !important;
  text-align: left;
}
.bk-source-option:hover {
  border-color: color-mix(in srgb, var(--bk-red) 48%, var(--bk-line)) !important;
}
.bk-source-option.active {
  background: var(--bk-surface) !important;
  border-color: var(--bk-red) !important;
  box-shadow: inset 0 3px 0 var(--bk-red);
}
.bk-source-option-icon {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: var(--bk-surface);
  color: var(--bk-ink);
}
.bk-source-option-icon svg,
.bk-action-tile svg,
.bk-status-icon svg {
  width: 24px;
  height: 24px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.bk-source-option > span:last-child {
  min-width: 0;
  display: grid;
  gap: 3px;
}
.bk-source-option strong {
  overflow-wrap: anywhere;
}
.bk-source-option small {
  color: var(--bk-muted);
  font-size: .78rem;
  line-height: 1.25;
}

.bk-status-grid {
  gap: 12px !important;
}
.bk-status-card {
  display: grid !important;
  grid-template-columns: 46px minmax(0,1fr);
  align-items: center;
  gap: 13px;
  min-height: 104px;
  padding: 15px !important;
}
.bk-status-icon {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: var(--bk-surface-2);
  color: var(--bk-ink);
}
.bk-status-card:nth-child(1) .bk-status-icon { color: var(--bk-red); }
.bk-status-card:nth-child(2) .bk-status-icon { color: var(--bk-blue); }
.bk-status-card:nth-child(3) .bk-status-icon { color: #b98612; }

body[data-bk-area="import"] [data-source-pane][hidden] {
  display: none !important;
}
body.bibliothekar-redesign .sd-actions {
  grid-template-columns: minmax(260px,1fr) repeat(3, minmax(142px, 165px)) !important;
  align-items: stretch !important;
  gap: 9px !important;
}
body.bibliothekar-redesign .sd-actions .mount-state {
  margin: 0 !important;
  min-height: 56px !important;
  padding: 8px 12px !important;
  display: flex;
  align-items: center;
}
.bk-action-tile {
  min-height: 56px !important;
  padding: 7px 11px !important;
  display: flex !important;
  flex-direction: column;
  align-items: flex-start !important;
  justify-content: center;
  gap: 5px;
  border-radius: 10px !important;
  font-weight: 760;
  text-align: left;
}
.bk-action-tile svg {
  width: 21px;
  height: 21px;
}
body.bibliothekar-redesign .bk-action-mount {
  background: var(--bk-surface-2) !important;
  color: var(--bk-ink) !important;
  border-color: var(--bk-line) !important;
}
body.bibliothekar-redesign .bk-action-save {
  background: var(--bk-green) !important;
  color: #082419 !important;
  border-color: var(--bk-green) !important;
}
body.bibliothekar-redesign .bk-action-eject {
  background: #d8d5cd !important;
  color: #1d252b !important;
  border-color: #cbc5ba !important;
}
html[data-bk-theme="dark"] body.bibliothekar-redesign .bk-action-eject {
  background: #303940 !important;
  color: #eef1ee !important;
  border-color: #3b464e !important;
}
body.bibliothekar-redesign .bk-action-tile:disabled {
  opacity: .48 !important;
}
body.bibliothekar-redesign .import-panel,
body.bibliothekar-redesign .source-device-card,
body.bibliothekar-redesign .sd-actions,
body.bibliothekar-redesign .source-detail,
body.bibliothekar-redesign .other-source-content {
  min-width: 0 !important;
  max-width: 100% !important;
  overflow-wrap: anywhere;
}
body.bibliothekar-redesign .sd-actions {
  width: 100% !important;
}
body.bibliothekar-redesign .other-source-panel {
  margin-top: 10px !important;
}
body.bibliothekar-redesign .other-source-panel > summary {
  display: none !important;
}
body.bibliothekar-redesign #sd-card-status {
  margin: 0 0 12px !important;
  padding: 11px 14px !important;
  border-radius: 10px !important;
}
.bk-menu-icon {
  width: 18px;
  height: 18px;
  display: inline-grid;
  place-items: center;
  flex: 0 0 18px;
}
.bk-menu-icon svg {
  width: 18px;
  height: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.bk-source-mode-note {
  margin: -5px 0 5px;
  color: var(--bk-muted);
  font-size: .9rem;
}
.bk-source-pane {
  padding: 4px 0 2px;
}
.bk-source-pane > h3:first-child {
  margin-top: 0;
}
body[data-bk-area="import"] main details > summary {
  list-style: none !important;
  display: grid !important;
  grid-template-columns: 20px minmax(0,1fr) !important;
  align-items: center !important;
  gap: 7px !important;
}
body[data-bk-area="import"] main details > summary::-webkit-details-marker {
  display: none !important;
}
body[data-bk-area="import"] main details > summary::marker {
  content: "" !important;
}
body[data-bk-area="import"] main details > summary::before {
  content: "▸";
  display: block;
  width: 20px;
  font-size: 18px;
  line-height: 1;
  text-align: center;
  color: currentColor;
}
body[data-bk-area="import"] main details[open] > summary::before {
  content: "▾";
}
body[data-bk-area="import"] .drive-actions {
  grid-template-columns: repeat(3,minmax(0,1fr));
  margin-top: 10px;
}
body[data-bk-area="import"] #drive-folder-browser {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--bk-line);
}
@media (max-width: 760px) {
  body[data-bk-area="import"] .drive-actions {
    grid-template-columns: 1fr;
  }
}

body.bibliothekar-redesign .jobs {
  gap: 9px !important;
}
body.bibliothekar-redesign .job {
  position: relative;
  display: grid !important;
  grid-template-columns: 68px minmax(0,1fr);
  column-gap: 14px;
  padding: 12px 14px !important;
}
body.bibliothekar-redesign .job > *:not(.bk-job-thumb) {
  grid-column: 2;
}
.bk-job-thumb {
  grid-column: 1;
  grid-row: 1 / span 6;
  width: 68px;
  height: 68px;
  border-radius: 10px;
  overflow: hidden;
  background: var(--bk-surface-2);
  border: 1px solid var(--bk-line);
  display: grid;
  place-items: center;
  color: var(--bk-muted);
  font-size: 1.35rem;
}
.bk-job-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
body.bibliothekar-redesign .job-description {
  display: none;
}
body.bibliothekar-redesign .job .message {
  margin-top: 6px !important;
}
body.bibliothekar-redesign .job details {
  margin-top: 5px !important;
}

body[data-bk-area="workspace"] .bk-workspace-command,
body[data-bk-area="workspace"] .bk-workspace-job-picker,
body[data-bk-area="workspace"] .bk-workspace-job-picker label,
body[data-bk-area="import"] .bk-metadata-toolbar,
body[data-bk-area="import"] .bk-metadata-toolbar .notice {
  background: transparent !important;
  background-color: transparent !important;
  border: 0 !important;
  outline: 0 !important;
  box-shadow: none !important;
}
body[data-bk-area="workspace"] .bk-workspace-command {
  margin: 0 0 18px !important;
  padding: 0 !important;
}
body[data-bk-area="workspace"] .bk-workspace-job-picker {
  display: block;
  margin: 0 0 16px !important;
  padding: 0 !important;
}
body[data-bk-area="workspace"] .bk-workspace-job-picker label {
  display: grid;
  gap: 6px;
}
body[data-bk-area="import"] .bk-metadata-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .75rem;
  padding: 0 !important;
  margin: 22px 0 24px !important;
}
body[data-bk-area="import"] .diagnostics {
  margin-top: 0 !important;
  margin-bottom: 30px !important;
}
body[data-bk-area="import"] .diagnostics + section {
  margin-top: 0 !important;
}
body[data-bk-area="import"] .diagnostics + section .bk-import-head {
  margin-bottom: 12px !important;
}

@media (min-width: 821px) and (max-width: 1120px) {
  .bk-shell {
    grid-template-columns: 170px minmax(0, 1fr) auto;
    gap: 10px;
    padding-inline: 16px;
  }
  .bk-brand { font-size: 1.08rem; }
  .bk-tabs {
    --bk-tab-overlap: clamp(24px, 3vw, 34px);
    --bk-tab-seam-bleed: clamp(2px, .32vw, 4px);
    --bk-edge-gradient-width: clamp(16px, 2.2vw, 28px);
  }
  .bk-tab {
    flex: 1 1 0;
    min-width: 0;
    padding-inline: 34px;
    font-size: .9rem;
  }
  .bk-task-label { display: none; }
}

@media (min-width: 1500px) {
  .bk-shell {
    grid-template-columns: 250px minmax(0, 1fr) auto;
    padding-inline: 26px;
  }
  .bk-tabs {
    --bk-tab-overlap: clamp(44px, 3vw, 72px);
    --bk-tab-seam-bleed: clamp(3px, .24vw, 5px);
    --bk-edge-gradient-width: clamp(22px, 1.7vw, 36px);
    width: 100%;
    max-width: none;
  }
  .bk-tab {
    flex: 1 1 0;
    min-width: 0;
    padding-inline: 50px;
  }
}

@media (max-width: 820px) {
  body.bibliothekar-redesign main {
    padding-left: 14px !important;
    padding-right: 14px !important;
  }
  .bk-page-heading,
  .bk-workspace-subnav {
    padding-left: 14px;
    padding-right: 14px;
  }

  .bk-shell {
    --bk-page-bridge-height: 10px;
    min-height: 0;
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    align-items: center;
    gap: 8px 10px;
    padding: 10px 12px 0;
  }
  .bk-brand {
    padding-bottom: 0;
    font-size: 1.08rem;
  }
  .bk-mark {
    transform: scale(.9);
    transform-origin: left center;
  }
  .bk-shell-actions {
    padding-bottom: 0;
    gap: 6px;
  }
  .bk-task-label { display: none; }
  .bk-task-button { padding: 8px 9px; }
  .bk-assistant-button,
  .bk-menu-button {
    width: 42px;
    min-width: 42px;
    max-width: 42px;
    height: 42px;
    min-height: 42px;
    max-height: 42px;
    flex-basis: 42px;
  }

  .bk-tabs {
    --bk-tab-overlap: clamp(12px, 4vw, 18px);
    --bk-tab-seam-bleed: clamp(3px, 1vw, 5px);
    --bk-edge-gradient-width: clamp(18px, 5vw, 28px);
    grid-column: 1 / -1;
    grid-row: 2;
    width: 100%;
    margin-top: 7px;
    margin-bottom: 0;
    display: flex;
  }
  .bk-tab {
    min-width: 0;
    max-width: none;
    height: 44px;
    margin-left: calc(0px - var(--bk-tab-overlap));
    padding: 0 16px;
    font-size: .76rem;
  }
  .bk-tab[data-area="import"],
  .bk-tab[data-area="workspace"],
  .bk-tab[data-area="archive"] {
    width: auto;
    flex: 1 1 0;
  }
  .bk-tab:first-child { margin-left: 0; }
  .bk-tab.active,
  .bk-tab.is-active {
    height: 49px;
  }
  .bk-tab::before {
    inset: 0 0 calc(-1 * var(--bk-tab-motion-tail)) 0;
    transform: perspective(88px) rotateX(5deg);
    border-radius: 12px 12px 0 0;
  }
  .bk-tab.active::before,
  .bk-tab.is-active::before {
    bottom: calc(-1 * var(--bk-page-bridge-height));
  }
  .bk-tab:hover:not(.active)::before,
  .bk-tab:active:not(.active)::before,
  .bk-tab.is-navigating:not(.active)::before {
    border-top-left-radius: 12px;
    border-top-right-radius: 12px;
  }
  .bk-tab-label { display: none; }
  .bk-tab-mobile-label {
    display: inline-block;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .bk-menu,
  .bk-task-panel {
    position: fixed;
    z-index: 9000;
    top: 126px;
    right: 12px;
    left: 12px;
    width: auto;
    max-height: calc(100dvh - 96px);
    overflow: auto;
  }

  .bk-page-heading {
    width: auto;
    margin: 18px 16px 6px;
  }
  .bk-page-heading h1 { font-size: clamp(1.9rem, 9vw, 2.35rem); }
  .bk-page-heading p { margin-top: 7px; font-size: .95rem; }

  .bk-workspace-subnav {
    width: auto;
    margin: 10px 16px 0;
  }

  body.bibliothekar-redesign main {
    width: 100% !important;
    padding: 14px 16px 94px !important;
  }

  body.bibliothekar-redesign .grid.summary {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  }

  body.bibliothekar-redesign .selection-bar {
    position: static !important;
    padding: 12px !important;
  }
  body.bibliothekar-redesign .selection-actions {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    width: 100%;
    gap: 8px;
  }
  body.bibliothekar-redesign .selection-actions button {
    min-height: 54px !important;
    padding: 9px 10px !important;
    font-size: .95rem;
  }

  .bk-source-picker {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 7px;
  }
  .bk-source-option {
    min-height: 72px !important;
    grid-template-columns: 1fr;
    justify-items: center;
    gap: 6px;
    padding: 8px 6px !important;
    text-align: center;
  }
  .bk-source-option-icon {
    width: 34px;
    height: 34px;
  }
  .bk-source-option small { display: none; }
  .bk-source-option strong {
    font-size: .78rem;
    line-height: 1.15;
  }

  body.bibliothekar-redesign .sd-actions {
    grid-template-columns: 1fr 1fr !important;
    gap: 8px !important;
  }
  body.bibliothekar-redesign .sd-actions .mount-state {
    grid-column: 1 / -1;
    min-height: 62px !important;
  }
  .bk-action-tile {
    min-height: 60px !important;
    flex-direction: row;
    align-items: center !important;
    justify-content: flex-start;
    gap: 9px;
    font-size: .92rem;
  }
  body.bibliothekar-redesign .bk-action-eject {
    grid-column: 1 / -1;
  }

  .bk-dialog {
    width: min(560px, calc(100vw - 24px));
    max-height: calc(100dvh - 28px);
    overflow: auto;
  }

  body.bibliothekar-redesign .workspace-layout {
    display: block !important;
  }
  body.bibliothekar-redesign .preview {
    position: static !important;
    margin-top: 14px;
  }

  body.bibliothekar-redesign .job {
    grid-template-columns: 54px minmax(0,1fr) !important;
    column-gap: 10px !important;
  }
  .bk-job-thumb { width: 54px; height: 54px; }

  .bk-status-grid { grid-template-columns: 1fr !important; }
  .bk-status-card { min-height: 82px; }

  body.bibliothekar-redesign section { scroll-margin-top: 132px; }
}

@media (max-width: 430px) {
  .bk-brand span:last-child { font-size: 1.02rem; }
  .bk-task-button { min-width: 70px; }
  .bk-tabs {
    --bk-tab-overlap: clamp(12px, 4vw, 18px);
    --bk-tab-seam-bleed: clamp(3px, 1vw, 5px);
    --bk-edge-gradient-width: clamp(18px, 6vw, 28px);
  }
  .bk-tab {
    font-size: .68rem;
    padding-inline: 5px;
  }
  body.bibliothekar-redesign .selection-actions {
    grid-template-columns: 1fr 1fr;
  }
}
"""


BIBLIOTHEKAR_0310_CSS = r"""
.bk-settings-tabs {
  display: flex; gap: 8px; flex-wrap: wrap;
  padding: 0 0 12px; border-bottom: 1px solid var(--bk-line);
}
.bk-settings-tabs button.active {
  background: var(--bk-ink) !important;
  color: var(--bk-paper) !important;
  border-color: var(--bk-ink) !important;
}
.bk-settings-panel[hidden] { display: none !important; }
.bk-library-list { display: grid; gap: 10px; margin-top: 10px; }
.bk-library-card {
  border: 1px solid var(--bk-line); border-radius: 12px;
  padding: 12px; background: var(--bk-surface);
  display: grid; gap: 9px;
}
.bk-library-card-head {
  display: flex; align-items: center; justify-content: space-between;
  gap: 10px; flex-wrap: wrap;
}
.bk-library-meta {
  display: grid; gap: 3px; color: var(--bk-muted);
  font-size: .84rem; overflow-wrap: anywhere;
}
.bk-library-actions { display: flex; gap: 7px; flex-wrap: wrap; }
.bk-library-form {
  display: grid; gap: 9px; margin-top: 10px;
  padding: 12px; border: 1px solid var(--bk-line);
  border-radius: 12px; background: var(--bk-surface);
}
.bk-library-form label { display: grid; gap: 5px; }
.bk-library-form input { width: 100%; box-sizing: border-box; }
.bk-library-status {
  color: var(--bk-muted); font-size: .88rem; line-height: 1.35;
  white-space: pre-wrap;
}
.bk-library-status.is-error { color: var(--bk-danger); }
.bk-library-status.is-ok { color: var(--bk-green); }
.bk-library-switch-list { display: grid; gap: 9px; }
.bk-library-switch {
  width: 100%; display: flex !important; align-items: center;
  justify-content: space-between; gap: 12px; text-align: left;
  padding: 12px !important; border: 1px solid var(--bk-line) !important;
  background: var(--bk-surface) !important;
}
.bk-library-switch.active {
  border-color: var(--bk-green) !important;
}
.bk-library-switch small {
  color: var(--bk-muted); display: block; margin-top: 3px;
}

.bk-brand-copy {
  display: grid;
  align-content: center;
  gap: 1px;
  min-width: 0;
  line-height: 1.04;
}
.bk-brand-title {
  font-size: 1.13rem;
  font-weight: 800;
  letter-spacing: -0.025em;
}
.bk-brand-library {
  max-width: 180px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: rgba(248, 244, 233, .72);
  font-size: .72rem;
  font-weight: 600;
  letter-spacing: .01em;
}

"""



EVENT_PREFERENCES_CSS = r"""
.bk-settings-card {
  margin-top: 12px;
  border: 1px solid var(--bk-line);
  border-radius: 14px;
  background: var(--bk-surface);
  overflow: hidden;
}
.bk-settings-card > summary,
.bk-library-card > summary {
  list-style: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 46px;
  box-sizing: border-box;
  padding: 11px 14px;
  line-height: 1.25;
  font-weight: 800;
}
.bk-settings-card > summary::-webkit-details-marker,
.bk-library-card > summary::-webkit-details-marker { display:none; }
.bk-settings-card > summary::before,
.bk-library-card > summary::before {
  content:"▸";
  flex:0 0 auto;
  transition:transform .16s ease;
}
.bk-settings-card[open] > summary::before,
.bk-library-card[open] > summary::before { transform:rotate(90deg); }
#bk-event-naming-settings .bk-settings-card > summary {
  min-height: 44px;
  padding-block: 8px;
}
.bk-settings-card > summary > span { min-width: 0; }
.bk-settings-card > summary > span:last-child { text-align: right; }
.bk-settings-card-body { padding: 4px 14px 14px; }
.bk-compact-toggle {
  display:inline-flex;
  align-items:center;
  gap:7px;
  white-space:nowrap;
  font-size:.92rem;
}
#bk-project-settings > summary { display:grid; grid-template-columns:minmax(0, 1fr) auto minmax(0, 1fr); }
#bk-project-settings > summary::before { justify-self:start; }
#bk-project-settings > summary > span:last-child { color:var(--bk-muted); font-weight:600; }
.bk-project-settings-fields {
  display:grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items:center;
  gap:6px 12px;
}
.bk-project-settings-fields .bk-project-enabled { justify-self:end; }
.bk-project-settings-fields input[type="text"] { grid-column:1 / -1; }
.bk-project-options { display:flex; flex-wrap:wrap; gap:9px 16px; margin-top:12px; }
@media (max-width:480px) {
  .bk-project-settings-fields { grid-template-columns:minmax(0, 1fr); }
  .bk-project-settings-fields .bk-project-enabled { grid-row:1; justify-self:start; margin-bottom:4px; }
}
#bk-event-naming-settings input[type="checkbox"],
.bk-compact-toggle input[type="checkbox"] {
  width:18px !important;
  min-width:18px !important;
  height:18px !important;
  min-height:18px !important;
  padding:0 !important;
  margin:0 !important;
  flex:0 0 18px;
  border-radius:4px !important;
}
.bk-settings-preview {
  margin-top:12px;
  border:1px solid var(--bk-line);
  border-radius:14px;
  background:var(--bk-surface);
  padding:14px;
}
.bk-settings-preview-grid {
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
  gap:10px;
  margin-top:10px;
}
.bk-settings-preview-case {
  border:1px solid var(--bk-line);
  border-radius:11px;
  background:var(--bk-surface-2);
  padding:11px;
  min-width:0;
}
.bk-settings-preview-case pre {
  margin:8px 0 0;
  padding:0 !important;
  border:0 !important;
  background:transparent !important;
  color:var(--bk-ink) !important;
  white-space:pre-wrap;
  overflow-wrap:anywhere;
  font: .86rem/1.45 ui-monospace, Menlo, Consolas, monospace;
}
#bk-event-naming-settings #bk-event-naming-save {
  background:var(--bk-blue) !important;
  color:var(--bk-on-blue) !important;
  border-color:transparent !important;
}
#bk-event-naming-status:not(:empty) { margin-top:10px; }
#bk-settings-dialog .bk-settings-preview-case {
  background:var(--bk-surface-2) !important;
  color:var(--bk-ink) !important;
}
@media (max-width:700px) {
  .bk-settings-preview-grid { grid-template-columns:1fr; }
  .bk-settings-card > summary { gap:8px; }
}
"""


BIBLIOTHEKAR_0311_CSS = r"""
/* 0.32.7: responsiver Dialog plus dauerhaft sichtbarer Bibliothekskontext. */
.bk-dialog {
  max-height: calc(100dvh - 28px) !important;
  overflow: hidden !important;
}
.bk-dialog-body {
  box-sizing: border-box;
  max-height: calc(100dvh - 30px);
  overflow-y: auto;
  overflow-x: hidden;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
}
#bk-settings-dialog {
  box-sizing: border-box;
  width: min(880px, calc(100vw - 28px));
  padding: 0;
}
#bk-settings-dialog .bk-dialog-head > div > h2 {
  margin: 0;
  font-size: 1.35rem;
  line-height: 1.25;
}
#bk-settings-dialog .bk-settings-tabs {
  display: flex;
  flex-wrap: nowrap;
  gap: 8px;
  overflow-x: auto;
  overflow-y: hidden;
  scrollbar-width: thin;
  overscroll-behavior-inline: contain;
  -webkit-overflow-scrolling: touch;
  padding: 2px 0 6px;
}
#bk-settings-dialog .bk-settings-tabs button {
  min-width: 0 !important;
  flex: 1 1 0;
  white-space: nowrap;
  border-radius: 11px !important;
}
#bk-settings-dialog .bk-settings-group,
#bk-settings-dialog .bk-library-card,
#bk-settings-dialog .bk-library-form,
#bk-settings-dialog .bk-library-add-card {
  border: 1px solid var(--bk-line);
  border-radius: 14px !important;
  background: var(--bk-surface);
  padding: 14px;
}
#bk-settings-dialog .bk-settings-group {
  margin-top: 12px;
}
#bk-settings-dialog .bk-settings-group:first-of-type {
  border-top: 1px solid var(--bk-line);
}
#bk-settings-dialog .bk-library-add-card {
  margin-top: 10px;
}
#bk-settings-dialog .bk-library-add-card > summary {
  cursor: pointer;
  font-weight: 800;
  list-style: none;
}
#bk-settings-dialog .bk-library-add-card > summary::-webkit-details-marker {
  display: none;
}
#bk-settings-dialog .bk-library-add-card > summary::before {
  content: "▸";
  display: inline-block;
  margin-right: 8px;
  transition: transform .16s ease;
}
#bk-settings-dialog .bk-library-add-card[open] > summary::before {
  transform: rotate(90deg);
}
#bk-settings-dialog .bk-library-add-card .bk-library-form {
  margin-top: 12px;
  background: var(--bk-surface-2);
}
#bk-settings-dialog input:not([type="checkbox"]):not([type="radio"]),
#bk-settings-dialog select,
#bk-settings-dialog textarea,
#bk-library-dialog input,
#bk-library-dialog select,
#bk-library-dialog textarea {
  border-radius: 11px !important;
  border: 1px solid var(--bk-line) !important;
  background: var(--bk-surface-2) !important;
  box-shadow: none !important;
}
#bk-library-dialog .bk-library-switch {
  border-radius: 12px !important;
}
#bk-library-management-list,
.bk-settings-panel {
  min-width: 0;
}

""" + EVENT_PREFERENCES_CSS + r"""
#bk-library-management-list .bk-library-card {
  padding:0 !important;
  display:block !important;
}
.bk-library-card > summary .bk-library-card-head {
  flex:1 1 auto;
  min-width:0;
}
.bk-library-card-body {
  display:grid;
  gap:9px;
  padding:0 12px 12px;
}

@media (max-width: 700px) {
  #bk-settings-dialog {
    width: calc(100vw - 18px);
  }
  #bk-settings-dialog .bk-dialog-body {
    padding: 16px;
  }
  #bk-settings-dialog .bk-dialog-head {
    display: grid;
    grid-template-columns: 38px minmax(0, 1fr) 38px;
    align-items: start;
    gap: 8px;
  }
  #bk-settings-dialog .bk-dialog-head > div:first-child {
    grid-column: 2;
    text-align: center;
  }
  #bk-settings-dialog .bk-dialog-close {
    grid-column: 3;
    grid-row: 1;
  }
  #bk-settings-dialog .bk-settings-tabs {
    margin-inline: -4px;
    padding-inline: 4px;
  }
  #bk-settings-dialog .bk-settings-tabs button {
    flex: 0 0 auto;
    min-width: max-content !important;
  }
  #bk-settings-dialog .bk-choice-row {
    justify-content: center;
  }
}
"""


BIBLIOTHEKAR_0350_CSS = r"""
/* 0.35.0: Handy-Layouts werden in Browser und installierter Web-App getrennt.
 * Die PWA übernimmt die mobile Shell aus den iOS-Referenzen; Inhalts-/Dialog-
 * Korrekturen gelten bewusst auch für die mobile Website.
 */
.bk-pwa-dock { display: none; }

@media (max-width: 700px) {
  html,
  body {
    max-width: 100%;
    overflow-x: clip;
  }

  body.bibliothekar-redesign main {
    max-width: 100%;
    overflow-x: clip;
  }

  body.bibliothekar-redesign .card,
  body.bibliothekar-redesign .job,
  body.bibliothekar-redesign .event-card,
  body.bibliothekar-redesign .selection-bar,
  body.bibliothekar-redesign .source-device-card,
  body.bibliothekar-redesign .result,
  body.bibliothekar-redesign .child-event,
  body.bibliothekar-redesign .suggestion-card {
    min-width: 0;
    max-width: 100%;
    box-sizing: border-box;
  }

  .bk-dialog,
  #event-dialog {
    inline-size: calc(100dvw - 18px) !important;
    max-inline-size: calc(100dvw - 18px) !important;
    margin: auto !important;
    box-sizing: border-box;
  }

  .bk-dialog-body,
  #event-dialog > * {
    min-width: 0;
    max-width: 100%;
    box-sizing: border-box;
  }

  .bk-dialog input:not([type="checkbox"]):not([type="radio"]),
  .bk-dialog select,
  .bk-dialog textarea,
  #event-dialog input:not([type="checkbox"]):not([type="radio"]),
  #event-dialog select,
  #event-dialog textarea {
    min-width: 0 !important;
    max-width: 100% !important;
    width: 100%;
    box-sizing: border-box;
  }

  .bk-workspace-subnav {
    width: 100%;
    margin-left: 0;
    margin-right: 0;
    padding-left: 12px;
    padding-right: 12px;
    overflow: hidden;
  }

  .bk-workspace-links {
    width: 100%;
    min-width: 0;
  }

  .bk-metadata-subnav .bk-workspace-links {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0;
  }

  .bk-metadata-subnav .bk-workspace-links a {
    min-width: 0;
    padding: 9px 2px;
    text-align: center;
    font-size: clamp(.64rem, 2.7vw, .74rem);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: clip;
  }

  /* Statuskarten wie in der mobilen Referenz wieder als kompakte Dreierreihe. */
  .bk-status-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
    gap: 7px !important;
  }

  .bk-status-card {
    grid-template-columns: 28px minmax(0, 1fr) !important;
    gap: 6px !important;
    min-height: 82px !important;
    padding: 9px !important;
    border-radius: 13px !important;
  }

  .bk-status-icon {
    width: 28px;
    height: 28px;
    border-radius: 8px;
  }

  .bk-status-icon svg {
    width: 18px;
    height: 18px;
  }

  .bk-status-card .status-label {
    font-size: .62rem;
    line-height: 1.05;
    letter-spacing: .04em;
  }

  .bk-status-card .status-value {
    margin-top: 2px;
    font-size: .84rem;
    line-height: 1.08;
    overflow-wrap: anywhere;
  }

  .bk-status-card .status-detail {
    margin-top: 2px;
    font-size: .69rem;
    line-height: 1.15;
    overflow-wrap: anywhere;
  }

  .bk-source-picker {
    gap: 6px;
  }

  .bk-source-option {
    min-width: 0;
    overflow: hidden;
  }

  /* Ereignisdialog: keine aus dem Rahmen ragenden Unterereignis-Bedienelemente. */
  #event-dialog .create-subevent-head,
  #event-dialog .create-subevent-top {
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) !important;
    align-items: stretch !important;
    gap: 8px !important;
  }

  #event-dialog .create-subevent-name {
    min-width: 0 !important;
    width: 100%;
  }

  #event-dialog .create-subevent-head button,
  #event-dialog .create-subevent-remove {
    width: 100%;
    max-width: 100%;
    white-space: normal !important;
  }

  #event-dialog .create-subevent-boundaries,
  #event-dialog .create-subevent-boundary,
  #event-dialog .event-boundary {
    grid-template-columns: minmax(0, 1fr) !important;
  }

  #event-dialog label > span[style*="grid-template-columns:58px"] {
    grid-template-columns: 52px minmax(0, 1fr) !important;
    width: 100%;
    min-width: 0;
  }
}

/* Installierte iOS-/PWA-Web-App: eigene Shell. Die mobile Website behält
 * weiterhin den bisherigen oberen Registerheader und kann getrennt verfeinert werden.
 */
@media (max-width: 820px) {
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-bottom: calc(76px + env(safe-area-inset-bottom));
  }

  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign main {
    padding-bottom: calc(104px + env(safe-area-inset-bottom)) !important;
  }

  html[data-bk-display-mode="standalone"] .bk-shell {
    position: sticky;
    top: 0;
    z-index: 5000;
    display: flex;
    align-items: center;
    min-height: 0;
    margin-bottom: 0;
    padding:
      max(12px, env(safe-area-inset-top))
      18px
      12px;
    background: #15222c;
  }

  html[data-bk-display-mode="standalone"] .bk-shell::after {
    display: none;
  }

  html[data-bk-display-mode="standalone"] .bk-brand {
    gap: 10px;
    padding: 0;
    font-size: 1.15rem;
  }

  html[data-bk-display-mode="standalone"] .bk-mark {
    transform: none;
  }

  html[data-bk-display-mode="standalone"] .bk-brand-title {
    font-size: 1.15rem;
  }

  html[data-bk-display-mode="standalone"] .bk-brand-library,
  html[data-bk-display-mode="standalone"] .bk-tabs,
  html[data-bk-display-mode="standalone"] .bk-shell-actions {
    display: none !important;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    position: fixed;
    z-index: 8000;
    left: 0;
    right: 0;
    bottom: 0;
    display: grid;
    grid-template-columns:
      minmax(54px, .82fr)
      minmax(74px, 1.18fr)
      minmax(54px, .82fr)
      minmax(92px, 1.28fr)
      50px;
    align-items: stretch;
    gap: 2px;
    padding:
      8px
      8px
      max(7px, env(safe-area-inset-bottom));
    border-top: 1px solid var(--bk-line);
    background: color-mix(in srgb, var(--bk-surface) 97%, transparent);
    box-shadow: 0 -10px 28px rgb(18 32 51 / .08);
    -webkit-backdrop-filter: blur(18px);
    backdrop-filter: blur(18px);
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    position: relative;
    min-width: 0;
    min-height: 54px;
    border: 0 !important;
    border-radius: 12px !important;
    background: transparent !important;
    color: var(--bk-muted) !important;
    text-decoration: none;
    display: grid;
    grid-template-rows: 25px auto;
    place-items: center;
    align-content: center;
    gap: 2px;
    padding: 4px 3px !important;
    font-size: .68rem;
    font-weight: 700;
    line-height: 1;
    white-space: nowrap;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item svg {
    width: 23px;
    height: 23px;
    fill: none;
    stroke: currentColor;
    stroke-width: 1.8;
    stroke-linecap: round;
    stroke-linejoin: round;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item.active {
    color: var(--bk-ink) !important;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item.active::before {
    content: "";
    position: absolute;
    top: -8px;
    left: 12px;
    right: 12px;
    height: 3px;
    border-radius: 3px;
    background: var(--bk-area-accent);
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item[data-area="import"] .bk-pwa-icon {
    color: var(--bk-red);
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item[data-area="workspace"] .bk-pwa-icon {
    color: var(--bk-blue);
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item[data-area="archive"] .bk-pwa-icon {
    color: #c98d00;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle {
    display: flex;
    flex-direction: row;
    justify-content: center;
    gap: 6px;
    border: 1px solid var(--bk-line) !important;
    background: var(--bk-surface) !important;
    padding-inline: 8px !important;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle .bk-pwa-icon {
    width: 23px;
    height: 23px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    background: var(--bk-green);
    color: #10251b;
    font-size: .78rem;
    font-weight: 900;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-task-count {
    min-width: 21px;
    height: 21px;
    border-radius: 999px;
    display: inline-grid;
    place-items: center;
    padding: 0 5px;
    background: var(--bk-yellow);
    color: #202020;
    font-size: .72rem;
    font-weight: 850;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle {
    grid-template-rows: 1fr;
    border: 1px solid var(--bk-line) !important;
    background: var(--bk-surface) !important;
    color: var(--bk-ink) !important;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle .bk-pwa-label {
    display: none;
  }

  html[data-bk-display-mode="standalone"] .bk-page-heading {
    width: auto;
    margin: 18px 16px 8px;
    padding: 0;
  }

  html[data-bk-display-mode="standalone"] .bk-page-heading h1 {
    font-size: clamp(1.95rem, 8.5vw, 2.25rem);
    line-height: 1;
  }

  html[data-bk-display-mode="standalone"] .bk-page-heading p {
    margin-top: 7px;
    font-size: .92rem;
    line-height: 1.35;
  }

  html[data-bk-display-mode="standalone"] .bk-workspace-subnav {
    margin-top: 8px;
  }

  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    top: auto !important;
    right: 12px !important;
    bottom: calc(76px + env(safe-area-inset-bottom)) !important;
    left: 12px !important;
    width: auto !important;
    max-height: min(62dvh, 520px) !important;
  }

  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign section {
    scroll-margin-top: 86px;
  }

  /* Arbeitsbereich der Web-App: kompakte Informationsdichte wie in Referenz 1. */
  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary {
    grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
    gap: 7px !important;
    margin-bottom: 14px !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary .card {
    min-height: 0;
    padding: 9px 8px !important;
    border-radius: 12px !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary .muted {
    font-size: .68rem;
    white-space: nowrap;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary .number {
    margin-top: 3px;
    font-size: 1.18rem;
    line-height: 1;
    white-space: nowrap;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar {
    display: grid !important;
    grid-template-columns: minmax(0, 1fr);
    gap: 7px !important;
    max-height: none !important;
    overflow: visible !important;
    margin-bottom: 12px !important;
    padding: 9px !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-summary {
    font-size: .82rem;
    line-height: 1.15;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-actions {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 7px !important;
    width: 100%;
    margin-top: 0 !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-actions button {
    min-height: 42px !important;
    padding: 7px 8px !important;
    font-size: .82rem;
    white-space: nowrap;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-top-button {
    display: none !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .day-card {
    grid-template-columns: auto minmax(0, 1fr) !important;
    gap: 8px !important;
    padding: 10px !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .day-card > .badge {
    grid-column: 2 !important;
    margin: 0 !important;
    font-size: .7rem;
    padding: 4px 7px;
    white-space: nowrap;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .day-name {
    margin-bottom: 3px;
    font-size: .92rem;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .day-meta {
    gap: 3px 8px;
    font-size: .74rem;
  }
}
"""



BIBLIOTHEKAR_0351_CSS = r"""
/* 0.35.1: mobile Feinkorrekturen nach der ersten iPhone-Abnahme. */
@media (max-width: 700px) {
  body.bibliothekar-redesign main {
    padding: 10px 14px 88px !important;
  }

  body.bibliothekar-redesign .card,
  body.bibliothekar-redesign .job,
  body.bibliothekar-redesign .event-card,
  body.bibliothekar-redesign .selection-bar,
  body.bibliothekar-redesign .source-device-card,
  body.bibliothekar-redesign .result,
  body.bibliothekar-redesign .child-event,
  body.bibliothekar-redesign .suggestion-card {
    border-radius: 12px !important;
  }

  body.bibliothekar-redesign .import-panel {
    padding: 14px !important;
  }

  body.bibliothekar-redesign .job {
    padding: 10px 11px !important;
    grid-template-columns: 48px minmax(0, 1fr) !important;
    column-gap: 9px !important;
  }

  body.bibliothekar-redesign .bk-job-thumb {
    width: 48px;
    height: 48px;
    border-radius: 9px;
  }

  body.bibliothekar-redesign .job .message,
  body.bibliothekar-redesign .job details,
  body.bibliothekar-redesign .section-description,
  body.bibliothekar-redesign .source-detail,
  body.bibliothekar-redesign .source-device-card {
    font-size: .88rem;
    line-height: 1.35;
  }

  .bk-source-picker {
    margin: 11px 0 14px;
  }

  .bk-source-option {
    min-height: 64px !important;
    padding: 7px 5px !important;
  }

  .bk-source-option-icon {
    width: 31px;
    height: 31px;
  }

  .bk-source-option-icon svg {
    width: 21px;
    height: 21px;
  }

  .bk-source-option strong {
    font-size: .72rem;
  }

  .bk-action-tile {
    min-height: 52px !important;
    font-size: .86rem;
  }

  .bk-status-card {
    display: grid !important;
    grid-template-columns: 24px minmax(0, 1fr) !important;
    grid-template-rows: auto auto auto !important;
    align-items: center !important;
    column-gap: 6px !important;
    row-gap: 3px !important;
    min-height: 72px !important;
    padding: 7px !important;
  }

  .bk-status-card > div:last-child {
    display: contents;
  }

  .bk-status-card .status-label {
    grid-column: 1 / -1;
    grid-row: 1;
    min-width: 0;
    font-size: .52rem;
    line-height: 1;
    letter-spacing: .025em;
    white-space: nowrap;
    text-align: left;
  }

  .bk-status-card .bk-status-icon {
    grid-column: 1;
    grid-row: 2;
    width: 24px;
    height: 24px;
    border-radius: 7px;
  }

  .bk-status-card .bk-status-icon svg {
    width: 16px;
    height: 16px;
  }

  .bk-status-card .status-value {
    grid-column: 2;
    grid-row: 2;
    min-width: 0;
    margin: 0;
    font-size: .72rem;
    line-height: 1.05;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: clip;
    overflow-wrap: normal;
    word-break: normal;
  }

  .bk-status-card .status-detail {
    grid-column: 1 / -1;
    grid-row: 3;
    min-width: 0;
    margin: 0;
    font-size: .60rem;
    line-height: 1.12;
    overflow-wrap: anywhere;
  }

  .bk-page-heading h1 {
    font-size: clamp(1.72rem, 7.6vw, 2.02rem);
  }

  .bk-page-heading p {
    font-size: .88rem;
    line-height: 1.32;
  }
}

@media (max-width: 820px) {
  .bk-workspace-subnav {
    position: sticky;
    top: var(--bk-shell-sticky-height, 96px);
    z-index: 4700;
    background: color-mix(in srgb, var(--bk-page-bg) 98%, transparent);
    -webkit-backdrop-filter: blur(14px);
    backdrop-filter: blur(14px);
  }

  html[data-bk-display-mode="standalone"] {
    background: #15222c;
    overscroll-behavior-y: none;
  }

  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-top: var(--bk-shell-sticky-height, 62px) !important;
    padding-bottom: calc(68px + env(safe-area-inset-bottom)) !important;
    overscroll-behavior-y: none;
  }

  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign main {
    padding-bottom: calc(90px + env(safe-area-inset-bottom)) !important;
  }

  html[data-bk-display-mode="standalone"] .bk-shell {
    position: fixed;
    top: 0;
    right: 0;
    left: 0;
    display: flex;
    align-items: center;
    padding:
      max(6px, env(safe-area-inset-top))
      14px
      7px;
    min-height: 0;
    margin: 0;
    background: #15222c;
  }

  html[data-bk-display-mode="standalone"] .bk-brand {
    gap: 8px;
    padding: 0;
    min-height: 32px;
  }

  html[data-bk-display-mode="standalone"] .bk-mark {
    width: 24px;
    height: 24px;
    flex: 0 0 24px;
    transform: none;
  }

  html[data-bk-display-mode="standalone"] .bk-mark span {
    width: 14px;
    height: 14px;
  }

  html[data-bk-display-mode="standalone"] .bk-brand-copy {
    gap: 0;
    line-height: 1;
  }

  html[data-bk-display-mode="standalone"] .bk-brand-title {
    font-size: .98rem;
    line-height: 1.02;
  }

  html[data-bk-display-mode="standalone"] .bk-brand-library {
    display: block !important;
    max-width: min(230px, 62vw);
    color: rgba(248, 244, 233, .72);
    font-size: .64rem;
    line-height: 1.08;
  }

  html[data-bk-display-mode="standalone"] .bk-page-heading {
    margin: 13px 14px 7px;
  }

  html[data-bk-display-mode="standalone"] .bk-page-heading h1 {
    font-size: clamp(1.75rem, 7.7vw, 2rem);
  }

  html[data-bk-display-mode="standalone"] .bk-page-heading p {
    margin-top: 5px;
    font-size: .86rem;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    grid-template-columns:
      minmax(48px, .82fr)
      minmax(68px, 1.18fr)
      minmax(48px, .82fr)
      minmax(82px, 1.24fr)
      46px;
    gap: 2px;
    padding:
      5px
      7px
      max(5px, env(safe-area-inset-bottom));
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    min-height: 48px;
    grid-template-rows: 22px auto;
    gap: 1px;
    padding: 3px 2px !important;
    font-size: .62rem;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item svg {
    width: 21px;
    height: 21px;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle {
    gap: 5px;
    padding-inline: 6px !important;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle .bk-pwa-icon {
    width: 21px;
    min-width: 21px;
    height: 21px;
    flex: 0 0 21px;
    font-size: .72rem;
  }

  html[data-bk-display-mode="standalone"] .bk-pwa-task-count {
    min-width: 20px;
    height: 20px;
    flex: 0 0 auto;
    padding: 0 5px;
    font-size: .68rem;
  }

  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    bottom: calc(68px + env(safe-area-inset-bottom)) !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .bk-workspace-subnav {
    top: var(--bk-shell-sticky-height, 62px);
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 4px;
    width: 100%;
    margin: 0 !important;
    padding: 3px 10px 6px;
    border-radius: 0;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .bk-workspace-links {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    width: 100%;
    gap: 0;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .bk-workspace-links a {
    padding: 7px 7px;
    text-align: center;
    font-size: .78rem;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .bk-workspace-dock {
    display: block;
    width: 100%;
    min-width: 0;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked,
  html[data-bk-display-mode="standalone"][data-bk-theme="light"] body[data-bk-area="workspace"] .selection-bar.is-header-docked {
    position: static !important;
    z-index: auto !important;
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) 32px !important;
    gap: 6px !important;
    width: 100% !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    -webkit-backdrop-filter: none !important;
    backdrop-filter: none !important;
    overflow: visible !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-summary {
    display: none !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-actions {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 6px !important;
    width: 100%;
    margin: 0 !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-actions button {
    min-width: 0 !important;
    min-height: 32px !important;
    height: 32px !important;
    padding: 0 7px !important;
    font-size: .72rem !important;
    line-height: 1 !important;
    white-space: nowrap;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-top-button {
    position: static !important;
    display: grid !important;
    place-items: center;
    width: 32px !important;
    min-width: 32px !important;
    height: 32px !important;
    min-height: 32px !important;
    margin: 0 !important;
    padding: 0 !important;
    transform: none !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary.compact-heading-summary {
    grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
    gap: 5px !important;
    margin: 8px 0 0 !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary.compact-heading-summary .card {
    padding: 7px 5px !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary.compact-heading-summary .muted {
    font-size: .60rem;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .grid.summary.compact-heading-summary .number {
    margin-top: 2px;
    font-size: 1rem;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .bk-metadata-subnav {
    top: var(--bk-shell-sticky-height, 62px);
    width: 100%;
    margin: 0 !important;
    padding: 0 8px;
    border-radius: 0;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .bk-metadata-subnav .bk-workspace-links a {
    padding: 8px 1px;
    font-size: clamp(.60rem, 2.45vw, .70rem);
  }
}
"""


BIBLIOTHEKAR_0352_CSS = r"""
/* 0.35.2: zweite mobile Abnahme – kompaktere Informationsarchitektur,
 * einheitlicher Web-App-Dock und robuste kleine Status-/Summenkarten.
 */
.bk-page-title-row,
.bk-section-title-row {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}
.bk-page-title-row h1,
.bk-section-title-row h2 { min-width: 0; margin-bottom: 0; }
.bk-page-help { flex: 0 0 25px; }

@media (max-width: 700px) {
  body.bibliothekar-redesign main { padding-inline: 14px !important; }

  .bk-status-card .status-value {
    font-size: clamp(.58rem, 2.55vw, .68rem) !important;
    letter-spacing: -.015em;
  }
  .bk-status-card #workspace-status {
    font-size: clamp(.54rem, 2.32vw, .64rem) !important;
  }

  body[data-bk-area="workspace"] .grid.summary {
    display: grid !important;
    grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
    gap: 5px !important;
    margin: 8px 0 12px !important;
  }
  body[data-bk-area="workspace"] .grid.summary .card {
    min-height: 34px !important;
    display: flex !important;
    align-items: baseline !important;
    justify-content: center !important;
    gap: 4px !important;
    padding: 6px 5px !important;
    border-radius: 9px !important;
  }
  body[data-bk-area="workspace"] .grid.summary .muted {
    font-size: .58rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }
  body[data-bk-area="workspace"] .grid.summary .number {
    display: inline !important;
    margin: 0 !important;
    font-size: .88rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }

  body[data-bk-area="archive"] .grid.summary {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 6px !important;
    margin-bottom: 14px !important;
  }
  body[data-bk-area="archive"] .grid.summary .card {
    min-height: 40px !important;
    display: flex !important;
    align-items: baseline !important;
    justify-content: space-between !important;
    gap: 6px !important;
    padding: 7px 9px !important;
    border-radius: 10px !important;
  }
  body[data-bk-area="archive"] .grid.summary .muted {
    font-size: .68rem !important;
    line-height: 1.1 !important;
    white-space: nowrap !important;
  }
  body[data-bk-area="archive"] .grid.summary strong {
    margin: 0 !important;
    font-size: 1rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }
}

@media (max-width: 820px) {
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-top: var(--bk-shell-sticky-height, 54px) !important;
    padding-bottom: calc(62px + env(safe-area-inset-bottom)) !important;
  }

  html[data-bk-display-mode="standalone"] .bk-shell {
    padding: max(4px, env(safe-area-inset-top)) 12px 5px;
  }
  html[data-bk-display-mode="standalone"] .bk-brand { gap: 6px; min-height: 26px; }
  html[data-bk-display-mode="standalone"] .bk-mark { width: 20px; height: 20px; flex-basis: 20px; }
  html[data-bk-display-mode="standalone"] .bk-mark span { width: 12px; height: 12px; }
  html[data-bk-display-mode="standalone"] .bk-brand-copy {
    display: flex; flex-direction: row; align-items: baseline; gap: 7px; min-width: 0;
  }
  html[data-bk-display-mode="standalone"] .bk-brand-title {
    font-size: .86rem; line-height: 1; white-space: nowrap;
  }
  html[data-bk-display-mode="standalone"] .bk-brand-library {
    display: block !important;
    max-width: 46vw;
    min-width: 0;
    font-size: .60rem;
    line-height: 1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  html[data-bk-display-mode="standalone"] .bk-page-heading { margin-top: 11px; }

  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    grid-template-columns: minmax(44px,.78fr) minmax(64px,1.12fr) minmax(44px,.78fr) minmax(88px,1.28fr) 40px;
    gap: 2px;
    padding: 5px 10px max(10px, env(safe-area-inset-bottom));
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    min-height: 44px;
    grid-template-rows: 20px auto;
    padding: 2px !important;
    font-size: .61rem;
    border-radius: 9px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item svg { width: 19px; height: 19px; }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle {
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: center;
    gap: 6px;
    min-width: 0;
    padding-inline: 7px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle .bk-pwa-label {
    display: block; min-width: 0; font-size: .68rem;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-count {
    min-width: 20px; height: 20px; flex: 0 0 auto; font-size: .68rem;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle {
    width: 40px; min-width: 40px; min-height: 44px;
    justify-self: end; border-radius: 9px !important; padding: 0 !important;
  }
  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    bottom: calc(64px + env(safe-area-inset-bottom)) !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .bk-workspace-subnav {
    gap: 8px;
    padding: 4px 10px 7px;
  }
  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .bk-workspace-links {
    width: calc(100% - 38px);
    margin-right: 38px;
  }
  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .bk-workspace-links a {
    padding: 6px 7px 8px;
    font-size: .76rem;
  }
  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked,
  html[data-bk-display-mode="standalone"][data-bk-theme="light"] body[data-bk-area="workspace"] .selection-bar.is-header-docked {
    grid-template-columns: minmax(0, 1fr) 32px !important;
    gap: 6px !important;
  }
  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-actions button {
    min-height: 30px !important;
    height: 30px !important;
    padding-inline: 6px !important;
    font-size: .70rem !important;
    border-radius: 9px !important;
  }
  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-top-button {
    width: 32px !important; min-width: 32px !important;
    height: 30px !important; min-height: 30px !important;
    border-radius: 9px !important;
  }
}
"""


BIBLIOTHEKAR_0353_CSS = r"""
/* 0.35.3: letzte mobile Verdichtung aus der iPhone-Abnahme.
 * Hilfen hängen am Titel selbst; der Web-App-Dock bleibt auf allen Seiten
 * identisch und die Aufnahmen-Kennzahlen folgen der Archiv-Dichte.
 */
.bk-title-help {
  width: fit-content;
  max-width: 100%;
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 8px 10px;
  cursor: help;
}
.bk-title-help::after {
  content: attr(data-help);
  display: none;
  max-width: min(620px, 62vw);
  box-sizing: border-box;
  padding: 6px 9px;
  border: 1px solid var(--bk-line);
  border-radius: 9px;
  background: var(--bk-surface);
  color: var(--bk-muted);
  box-shadow: var(--bk-shadow);
  font-size: .78rem;
  font-weight: 520;
  line-height: 1.3;
  letter-spacing: 0;
  white-space: normal;
}
/* Hilfen werden ausschließlich durch die Klickklasse .is-open geöffnet. */
.bk-title-help.is-open::after {
  display: inline-block;
}

@media (max-width: 700px) {
  .bk-title-help { cursor: pointer; }
  .bk-title-help.is-open::after {
    flex-basis: 100%;
    max-width: min(100%, 520px);
    margin-top: 1px;
  }

  /* Aufnahmen wie Archiv: 2 × 2, klein und direkt unter dem Seitentitel. */
  body[data-bk-area="workspace"] .bk-capture-summary-slot {
    margin-top: 9px !important;
  }
  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 6px !important;
    margin: 0 !important;
  }
  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary .card {
    min-height: 40px !important;
    display: flex !important;
    align-items: baseline !important;
    justify-content: space-between !important;
    gap: 6px !important;
    padding: 7px 9px !important;
    border-radius: 10px !important;
  }
  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary .muted {
    font-size: .68rem !important;
    line-height: 1.1 !important;
    white-space: nowrap !important;
  }
  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary .number {
    display: inline !important;
    margin: 0 !important;
    font-size: 1rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }
}

@media (max-width: 820px) {
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-bottom: 54px !important;
  }

  /* Ein einziger kompakter Dock für Import, Arbeitsbereich, Archiv und Unterseiten. */
  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    padding: 4px 8px 6px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    min-height: 40px !important;
    grid-template-rows: 18px auto;
    padding-block: 1px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle,
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle {
    min-height: 38px !important;
    height: 38px !important;
    align-self: center;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle {
    width: 38px !important;
    min-width: 38px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle {
    border-radius: 8px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle {
    border-radius: 8px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    bottom: 52px !important;
  }
}
"""


BIBLIOTHEKAR_0354_CSS = r"""
/* 0.35.4: Aufnahmen-Kennzahlen auf schmalen Displays exakt wie Archiv.
 * Der ältere Desktop-Grid der Seitenüberschrift darf auf dem Handy nicht
 * nachträglich die mobile Blockanordnung überschreiben.
 */
@media (max-width: 700px) {
  body[data-bk-area="workspace"] .bk-page-heading.bk-capture-heading {
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
    grid-template-columns: none !important;
    gap: 0 !important;
  }

  body[data-bk-area="workspace"] .bk-capture-heading-copy,
  body[data-bk-area="workspace"] .bk-capture-summary-slot {
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    box-sizing: border-box;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot {
    margin: 10px 0 0 !important;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary {
    display: grid !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 6px !important;
    margin: 0 !important;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary .card,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] .bk-page-heading.bk-capture-heading .bk-capture-summary-slot section.grid.summary > .card {
    min-width: 0 !important;
    min-height: 42px !important;
    height: 42px !important;
    max-height: 42px !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 6px !important;
    padding: 7px 9px !important;
    border-radius: 10px !important;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary .muted,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] .bk-page-heading.bk-capture-heading .bk-capture-summary-slot section.grid.summary > .card > .muted {
    display: inline !important;
    margin: 0 !important;
    font-size: .68rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot .grid.summary .number,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] .bk-page-heading.bk-capture-heading .bk-capture-summary-slot section.grid.summary > .card > .number {
    display: inline !important;
    margin: 0 !important;
    font-size: 1rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }
}

@media (max-width: 820px) {
  /* Gleicher Dock auf jeder Seite, nur wenige Pixel weiter über der iPhone-Rundung. */
  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    padding-bottom: 10px !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-bottom: 58px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    bottom: 56px !important;
  }
}
"""


BIBLIOTHEKAR_0355_CSS = r"""
/* 0.35.5: iPhone-Feinschliff.
 * Die Aufnahmen-Zusammenfassung heißt im Quellmarkup nur "summary" und nicht
 * "grid summary". Deshalb wird sie hier direkt angesprochen und exakt wie
 * die kompakte Archiv-Zusammenfassung aufgebaut.
 */
@media (max-width: 700px) {
  body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary {
    display: grid !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 6px !important;
    margin: 0 !important;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary > .card {
    min-width: 0 !important;
    min-height: 40px !important;
    height: 40px !important;
    max-height: 40px !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 6px !important;
    padding: 7px 9px !important;
    border-radius: 10px !important;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary > .card > .muted {
    display: inline !important;
    margin: 0 !important;
    font-size: .68rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }

  body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary > .card > .number {
    display: inline !important;
    margin: 0 !important;
    font-size: 1rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }
}

@media (max-width: 820px) {
  /* Der komplette Web-App-Dock bleibt auf allen Seiten identisch, sitzt aber
   * etwas weiter über der unteren Gerätekante. */
  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    padding-bottom: 16px !important;
  }

  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-bottom: 64px !important;
  }

  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    bottom: 62px !important;
  }
}
"""


BIBLIOTHEKAR_0356_CSS = r"""
/* 0.35.6: ausschließlich mobile Website / schmale Browserfenster.
 * Die installierte Web-App bleibt unverändert.
 */

/* Unterhalb dieses Punktes fällt die Desktop-Anordnung Titel + Kennzahlen
 * in einen bündigen 2×2-Block. Beim weiteren Verkleinern skaliert nur noch
 * die kompakte Blockgeometrie. */
@media (max-width: 920px) {
  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-page-heading.bk-capture-heading {
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
    grid-template-columns: none !important;
    gap: 0 !important;
    width: 100% !important;
    margin: 18px 0 6px !important;
    padding-inline: 18px !important;
    box-sizing: border-box !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-capture-heading-copy,
  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-capture-summary-slot {
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    box-sizing: border-box !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-capture-summary-slot {
    margin: 10px 0 0 !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary {
    display: grid !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: clamp(5px, .9vw, 7px) !important;
    margin: 0 !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary > .card {
    min-width: 0 !important;
    min-height: clamp(36px, 5.2vw, 40px) !important;
    height: clamp(36px, 5.2vw, 40px) !important;
    max-height: 40px !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 6px !important;
    padding: clamp(6px, .9vw, 7px) clamp(8px, 1.2vw, 10px) !important;
    border-radius: 10px !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary > .card > .muted {
    display: inline !important;
    margin: 0 !important;
    font-size: clamp(.60rem, 1.35vw, .68rem) !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-capture-summary-slot > section.summary > .card > .number {
    display: inline !important;
    margin: 0 !important;
    font-size: clamp(.90rem, 2vw, 1rem) !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }
}

@media (max-width: 820px) {
  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-page-heading.bk-capture-heading {
    padding-inline: 16px !important;
  }
}

/* Im Hochformat / sehr schmalen Browser wird der Arbeitsbereich-Kopf genau
 * wie in der Web-App aufgebaut: Reiter oben, Aktionen direkt darunter.
 * Die bisherige separate Karte "0 Gruppen ausgewählt" verschwindet dadurch. */
@media (max-width: 700px) and (orientation: portrait) {
  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-page-heading.bk-capture-heading {
    padding-inline: 14px !important;
  }
  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-workspace-subnav {
    position: sticky !important;
    top: var(--bk-shell-sticky-height, 96px) !important;
    z-index: 4700 !important;
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) !important;
    gap: 8px !important;
    width: 100% !important;
    margin: 0 !important;
    padding: 4px 10px 7px !important;
    border-radius: 0 !important;
    background: color-mix(in srgb, var(--bk-page-bg) 98%, transparent) !important;
    -webkit-backdrop-filter: blur(14px);
    backdrop-filter: blur(14px);
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-workspace-links {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    width: calc(100% - 38px) !important;
    margin-right: 38px !important;
    gap: 0 !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-workspace-links a {
    padding: 6px 7px 8px !important;
    text-align: center !important;
    font-size: .76rem !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .bk-workspace-dock {
    display: block !important;
    width: 100% !important;
    min-width: 0 !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .selection-bar.is-header-docked,
  html[data-bk-display-mode="browser"][data-bk-theme="light"] body[data-bk-area="workspace"] .selection-bar.is-header-docked {
    position: static !important;
    z-index: auto !important;
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) 32px !important;
    gap: 6px !important;
    width: 100% !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    -webkit-backdrop-filter: none !important;
    backdrop-filter: none !important;
    overflow: visible !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-summary {
    display: none !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-actions {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 6px !important;
    width: 100% !important;
    margin: 0 !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-actions button {
    min-width: 0 !important;
    min-height: 30px !important;
    height: 30px !important;
    padding: 0 6px !important;
    border-radius: 9px !important;
    font-size: .70rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
  }

  html[data-bk-display-mode="browser"] body[data-bk-area="workspace"] .selection-bar.is-header-docked .selection-top-button {
    position: static !important;
    display: grid !important;
    place-items: center !important;
    width: 32px !important;
    min-width: 32px !important;
    height: 30px !important;
    min-height: 30px !important;
    margin: 0 !important;
    padding: 0 !important;
    border-radius: 9px !important;
    transform: none !important;
  }
}

"""

BIBLIOTHEKAR_0423_CSS = r"""
/* 0.48.0: animate only an inset shadow, not rounded borders or badges. */
@keyframes bk-pwa-select-wobble {
  0%, 100% { box-shadow: inset 0 0 0 0 rgba(75,155,226,0); }
  45% { box-shadow: inset 0 0 0 2px rgba(75,155,226,.26); }
}

@media (max-width: 820px) {
  html[data-bk-display-mode="standalone"] [data-bk-pwa-select] {
    -webkit-touch-callout: none;
  }

  html[data-bk-display-mode="standalone"] [data-bk-pwa-select].bk-pwa-select-wobble {
    animation: bk-pwa-select-wobble .28s ease-out;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .day-card.review-card {
    grid-template-columns: minmax(0, 1fr) minmax(72px, 88px) !important;
    align-items: center !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="workspace"] .day-card.review-card > .badge {
    min-width: 0 !important;
    max-width: 88px !important;
    white-space: normal !important;
    overflow-wrap: anywhere !important;
    text-align: center !important;
    justify-content: center !important;
    line-height: 1.1 !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-file {
    min-width: 0 !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-file:not(.selectable):not([data-multi-file]) {
    grid-template-columns: minmax(0, 1fr) minmax(72px, 92px) !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-file.selectable {
    grid-template-columns: auto minmax(0, 1fr) minmax(72px, 92px) !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] [data-multi-file].meta-file {
    grid-template-columns: auto minmax(0, 1fr) minmax(72px, 92px) !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-file > span:not(.badge),
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-file strong,
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-file small {
    min-width: 0 !important;
    max-width: 100% !important;
    white-space: normal !important;
    overflow-wrap: anywhere !important;
    word-break: break-word !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-file > .badge {
    min-width: 0 !important;
    max-width: 92px !important;
    white-space: normal !important;
    overflow-wrap: anywhere !important;
    text-align: center !important;
    justify-content: center !important;
    line-height: 1.12 !important;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-detail-card,
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #multi-detail-card {
    display: none;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog #meta-detail-card,
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog #multi-detail-card {
    display: block;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog {
    position: fixed;
    inset: auto 0 0 0;
    width: 100%;
    max-width: none;
    max-height: min(88dvh, 760px);
    margin: 0;
    padding: 0;
    border: 0;
    border-radius: 22px 22px 0 0;
    background: var(--bk-surface, #fff);
    color: var(--bk-ink, #172235);
    box-shadow: 0 -18px 48px rgb(0 0 0 / .20);
    overflow: hidden;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog::backdrop {
    background: rgb(10 20 30 / .38);
    backdrop-filter: blur(2px);
    -webkit-backdrop-filter: blur(2px);
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-mobile-dialog-head {
    position: sticky;
    top: 0;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 14px;
    border-bottom: 1px solid var(--bk-line, #ccd2d8);
    background: color-mix(in srgb, var(--bk-surface, #fff) 96%, transparent);
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-mobile-dialog-head strong {
    min-width: 0;
    overflow-wrap: anywhere;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-mobile-dialog-close {
    flex: 0 0 auto;
    min-width: 42px;
    min-height: 42px;
    padding: 0 12px;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-mobile-dialog-body {
    max-height: calc(min(88dvh, 760px) - 67px);
    overflow-y: auto;
    overscroll-behavior: contain;
    padding: 12px 14px calc(18px + env(safe-area-inset-bottom));
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] .meta-mobile-dialog-body > .meta-card {
    margin: 0;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
  }
}
"""

BIBLIOTHEKAR_BOOTSTRAP_JS = r"""
(() => {
  const isStandalone = Boolean(
    window.matchMedia?.("(display-mode: standalone)")?.matches
    || window.navigator.standalone === true
  );
  document.documentElement.dataset.bkDisplayMode = isStandalone ? "standalone" : "browser";

  const pageUrl = new URL(window.location.href);
  const libraryId = pageUrl.searchParams.get("library") || "main";
  window.__bkLibraryId = libraryId;

  if (window.__bkLibraryFetchInstalled) return;
  const originalFetch = window.fetch.bind(window);
  window.__bkOriginalFetch = originalFetch;

  window.fetch = (input, init={}) => {
    let url;
    try {
      url = new URL(
        input instanceof Request ? input.url : String(input),
        window.location.href,
      );
    } catch (_) {
      return originalFetch(input, init);
    }

    if (url.origin !== window.location.origin || !url.pathname.startsWith("/api/")) {
      return originalFetch(input, init);
    }

    const headers = new Headers(
      input instanceof Request ? input.headers : undefined
    );
    new Headers(init.headers || {}).forEach((value, key) => headers.set(key, value));
    headers.set("X-Bibliothekar-Library", libraryId);

    if (input instanceof Request) {
      return originalFetch(new Request(input, {...init, headers}));
    }
    return originalFetch(input, {...init, headers});
  };

  window.__bkLibraryFetchInstalled = true;
})();
"""


BIBLIOTHEKAR_0424_CSS = r"""
/* 0.48.0: former translating keyframe override removed. */

@media (max-width: 820px) {
  html[data-bk-display-mode="standalone"] [data-bk-pwa-select] {
    position: relative;
    will-change: auto;
  }

  html[data-bk-display-mode="standalone"] [data-bk-pwa-select].bk-pwa-select-wobble {
    animation: bk-pwa-select-wobble .28s ease-out;
  }

  @media (prefers-reduced-motion: reduce) {
    html[data-bk-display-mode="standalone"] [data-bk-pwa-select].bk-pwa-select-wobble {
      animation: none !important;
    }
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog[open] {
    box-sizing: border-box;
    color: var(--bk-ink, #172235);
    background: var(--bk-surface, #fff);
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.full-detail[open] {
    display: flex;
    flex-direction: column;
    position: fixed;
    inset: 0;
    width: 100dvw;
    max-width: none;
    height: 100dvh;
    max-height: none;
    margin: 0;
    padding: 0;
    border: 0;
    border-radius: 0;
    overflow: hidden;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.full-detail::backdrop {
    background: rgb(10 20 30 / .28);
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.compact-selection[open] {
    display: flex;
    flex-direction: column;
    position: fixed;
    inset: auto 10px calc(72px + env(safe-area-inset-bottom)) 10px;
    width: auto;
    max-width: none;
    max-height: 44dvh;
    margin: 0;
    padding: 0;
    border: 1px solid var(--bk-line, #ccd2d8);
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 12px 38px rgb(0 0 0 / .24);
    z-index: 6200;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog .meta-mobile-dialog-head {
    flex: 0 0 auto;
    padding:
      max(12px, env(safe-area-inset-top))
      14px
      12px;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.compact-selection .meta-mobile-dialog-head {
    padding: 10px 12px;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog .meta-mobile-dialog-body {
    flex: 1 1 auto;
    min-height: 0;
    max-height: none;
    overflow-y: auto;
    overflow-x: hidden;
    -webkit-overflow-scrolling: touch;
    overscroll-behavior: auto;
    padding: 12px 14px calc(96px + env(safe-area-inset-bottom));
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.compact-selection .meta-mobile-dialog-body {
    padding: 10px 12px 14px;
  }

  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.compact-selection #meta-detail-card > strong:first-child,
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.compact-selection #multi-detail-card > strong:first-child,
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.full-detail #meta-detail-card > strong:first-child,
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"] #meta-mobile-dialog.full-detail #multi-detail-card > strong:first-child {
    display: none;
  }
}
"""

BIBLIOTHEKAR_0425_CSS = r"""
@media (max-width: 820px) {
  /* 0.48.0: never promote a selectable card's rounded border. */
  html[data-bk-display-mode="standalone"] [data-bk-pwa-select] {
    will-change: auto;
  }

  html[data-bk-display-mode="standalone"] [data-bk-pwa-select].bk-pwa-select-wobble {
    will-change: auto;
  }

  /* A non-modal selection sheet must never make the last metadata rows
   * unreachable. JS writes the measured sheet height into the CSS variable.
   */
  html[data-bk-display-mode="standalone"] body[data-bk-area="metadata"].bk-meta-selection-sheet-open main {
    padding-bottom:
      calc(
        90px
        + env(safe-area-inset-bottom)
        + var(--bk-meta-selection-sheet-height, 44dvh)
        + 18px
      ) !important;
  }
}
"""

SETTINGS_REQUEST_JS = r"""
  function bkEscape(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  async function bkJson(url, options={}) {
    const response = await fetch(url, options);
    const raw = await response.text();
    let data = {};
    try { data = raw ? JSON.parse(raw) : {}; }
    catch (_) { throw new Error("Ungültige Serverantwort."); }
    if (!response.ok) {
      const detail = data.detail;
      if (detail && typeof detail === "object") {
        throw new Error((detail.errors || []).join("\n") || detail.reason || (detail.issues || detail.storage_health?.issues || []).map(i=>String(i.path||'')+': '+String(i.detail||i.code||'')).join('\n') || "Prüfung fehlgeschlagen.");
      }
      throw new Error(String(detail || "Anfrage fehlgeschlagen."));
    }
    return data;
  }

"""

EVENT_PREFERENCES_JS = r"""
function bkEventPreferences(bkJson, bkEscape) {
  const folderSettings = document.getElementById("bk-folder-layout-settings");
  if(!folderSettings)return {load:()=>{}};
  let folderLayoutState = null;

  const {nodeId:bkNodeId, flatten:bkFlattenLayout} = window.BibliothekarFolderLayout;
  function bkRenderFolderLayout() {
    if(!folderSettings || !folderLayoutState) return;
    const enabled=document.getElementById("bk-folder-layout-enabled");
    if(enabled) enabled.checked=Boolean(folderLayoutState.structure_enabled);
    window.BibliothekarFolderLayout.render({
      state:folderLayoutState,
      host:document.getElementById("bk-folder-layout-tree"),
      exportSelect:document.getElementById("bk-folder-export-node"),
      onChange:bkUpdateSettingsPreview,
      manageExport:false,
    });
    bkUpdateSettingsPreview();
  }

  document.getElementById("bk-folder-layout-enabled")?.addEventListener("change",event=>{
    if(folderLayoutState)folderLayoutState.structure_enabled=Boolean(event.target.checked);
    bkUpdateSettingsPreview();
  });
  document.getElementById("bk-folder-export-node")?.addEventListener("change",event=>{
    if(!folderLayoutState)return;
    const selected=String(event.target.value||"");
    for(const item of bkFlattenLayout(folderLayoutState.layout?.nodes||[])){
      if(String(item.node?.role||"").toLowerCase()==="export")delete item.node.role;
      if(selected && String(item.node?.id||"")===selected)item.node.role="export";
    }
    bkUpdateSettingsPreview();
  });
  document.getElementById("bk-folder-add-root")?.addEventListener("click",()=>{
    if(!folderLayoutState)return;
    folderLayoutState.layout.nodes.push({id:bkNodeId(),name:"Neuer Ordner",children:[]});
    bkRenderFolderLayout();
  });
  const eventNamingSettings = document.getElementById("bk-event-naming-settings");
  let savedNaming = null;
  let savedLayout = null;
  const projectFields = ["enabled", "include_label", "include_year", "include_month", "include_day"];
  const projectField = key => document.getElementById("bk-project-" + key.replaceAll("_", "-"));

  function bkRenderEventNaming(data) {
    if (!eventNamingSettings || !data) return;
    const label=document.getElementById("bk-no-event-label");
    const range=document.getElementById("bk-event-date-range");
    const year=document.getElementById("bk-event-include-year");
    const time=document.getElementById("bk-event-include-time");
    const collectionYear=document.getElementById("bk-no-event-include-year");
    const subeventRange=document.getElementById("bk-subevent-date-range");
    const subeventYear=document.getElementById("bk-subevent-include-year");
    const subeventTime=document.getElementById("bk-subevent-include-time");
    const subeventEnabled=document.getElementById("bk-subevent-prefix-enabled");
    if(label)label.value=String(data.no_event_label||(document.documentElement.dataset.bkLocale==="de"?"Ohne Ereignis":"No Event"));
    if(range)range.checked=String(data.date_mode||"start")==="range";
    if(year)year.checked=Boolean(data.include_year);
    if(time)time.checked=Boolean(data.include_time);
    if(collectionYear)collectionYear.checked=Boolean(data.no_event_include_year);
    if(subeventRange)subeventRange.checked=String(data.subevent_date_mode||"start")==="range";
    if(subeventYear)subeventYear.checked=Boolean(data.subevent_include_year);
    if(subeventTime)subeventTime.checked=Boolean(data.subevent_include_time);
    if(subeventEnabled)subeventEnabled.checked=data.subevent_prefix_enabled!==false;
    for (const key of projectFields) projectField(key).checked = data["project_"+key] ?? (key==="include_label");
    projectField("label").value = data.project_label ?? "Project";
    bkUpdateSettingsPreview();
  }

  function bkPreviewStructure(parentFolder, childFolder="") {
    const enabled=Boolean(folderLayoutState?.structure_enabled);
    const nodes=folderLayoutState?.layout?.nodes||[];
    const inputPath=String(folderLayoutState?.input_path||"");
    const lines=["2026"];
    const parentInput=enabled && !inputPath && !childFolder ? "  [Input]" : "";
    lines.push("└── "+parentFolder+parentInput);
    if(childFolder){
      const childInput=enabled && !inputPath ? "  [Input]" : "";
      lines.push("    └── "+childFolder+childInput);
    }
    if(!enabled || !nodes.length)return lines.join("\n");

    function walk(items,prefix,pathPrefix){
      (items||[]).forEach((node,index)=>{
        const last=index===items.length-1;
        const path=pathPrefix ? pathPrefix+"/"+node.name : node.name;
        const roles=[];
        if(path===inputPath)roles.push("Input");
        if(String(node.role||"").toLowerCase()==="export")roles.push("Export");
        lines.push(prefix+(last?"└── ":"├── ")+String(node.name||"Ordner")+(roles.length?"  ["+roles.join(", ")+"]":""));
        walk(node.children||[],prefix+(last?"    ":"│   "),path);
      });
    }
    walk(nodes,childFolder?"        ":"    ","");
    return lines.join("\n");
  }

  function bkUpdateSettingsPreview() {
    const preview=document.getElementById("bk-event-naming-preview");
    if(!preview)return;
    const defaultCollectionLabel=document.documentElement.dataset.bkLocale==="de"?"Ohne Ereignis":"No Event";
    const label=String(document.getElementById("bk-no-event-label")?.value||defaultCollectionLabel).trim()||defaultCollectionLabel;
    const range=Boolean(document.getElementById("bk-event-date-range")?.checked);
    const year=Boolean(document.getElementById("bk-event-include-year")?.checked);
    const time=Boolean(document.getElementById("bk-event-include-time")?.checked);
    const collectionYear=Boolean(document.getElementById("bk-no-event-include-year")?.checked);
    const subeventRange=Boolean(document.getElementById("bk-subevent-date-range")?.checked);
    const subeventYear=Boolean(document.getElementById("bk-subevent-include-year")?.checked);
    const subeventTime=Boolean(document.getElementById("bk-subevent-include-time")?.checked);
    const subeventEnabled=Boolean(document.getElementById("bk-subevent-prefix-enabled")?.checked);

    const d1=year?"2026-07-20":"07-20";
    const d2=year?"2026-07-21":"07-21";
    let datePart=range ? d1+"–"+d2 : d1;
    if(time){
      datePart=range
        ? d1+" 14-00–"+d2+" 18-30"
        : d1+" · 14-00–18-30";
    }
    const englishExample=document.documentElement.dataset.bkLocale !== "de";
    const normal=datePart+" - "+(englishExample?"Vacation":"Urlaub");

    const sd1=subeventYear?"2026-07-20":"07-20";
    const sd2=subeventYear?"2026-07-21":"07-21";
    let subeventPart=subeventRange ? sd1+"–"+sd2 : sd1;
    if(subeventTime){
      subeventPart=subeventRange
        ? sd1+" 14-00–"+sd2+" 18-30"
        : sd1+" · 14-00–18-30";
    }
    const subevent=(subeventEnabled ? subeventPart+" - " : "")+(englishExample?"City visit":"Stadtbesuch");
    const collection=(collectionYear?"2026-07":"07")+" - "+label;
    const projectDate=["year","month","day"].flatMap((key,index)=>
      projectField("include_"+key).checked ? [["2026","07","20"][index]] : []).join("-");
    const projectLabel=projectField("include_label").checked ? projectField("label").value.trim() : "";
    const project=[projectDate,projectLabel,englishExample?"Coastal film":"Küstenfilm"].filter(Boolean).join(" - ");

    preview.innerHTML=
      '<div class="bk-settings-preview-grid">'
      +'<div class="bk-settings-preview-case"><strong>Normales Ereignis</strong><pre>'+bkEscape(bkPreviewStructure(normal,subevent))+'</pre></div>'
      +'<div class="bk-settings-preview-case"><strong>Sammelordner</strong><pre>'+bkEscape(bkPreviewStructure(collection))+'</pre></div>'
      +(projectField("enabled").checked ? '<div class="bk-settings-preview-case"><strong>Projektordner</strong><pre>'+bkEscape(bkPreviewStructure(project))+'</pre></div>' : '')
      +'</div>';
  }
  window.addEventListener("bk-language-changed", bkUpdateSettingsPreview);
  ["bk-no-event-label","bk-event-date-range","bk-event-include-year","bk-event-include-time","bk-no-event-include-year","bk-subevent-date-range","bk-subevent-include-year","bk-subevent-include-time","bk-subevent-prefix-enabled"].forEach(id=>{
    document.getElementById(id)?.addEventListener("input",bkUpdateSettingsPreview);
    document.getElementById(id)?.addEventListener("change",bkUpdateSettingsPreview);
  });
  [...projectFields,"label"].forEach(key=>projectField(key)?.addEventListener("input",bkUpdateSettingsPreview));
  function namingValues() {
    return {
      no_event_label:document.getElementById("bk-no-event-label")?.value||"",
      date_mode:Boolean(document.getElementById("bk-event-date-range")?.checked)?"range":"start",
      include_year:Boolean(document.getElementById("bk-event-include-year")?.checked),
      include_time:Boolean(document.getElementById("bk-event-include-time")?.checked),
      no_event_include_year:Boolean(document.getElementById("bk-no-event-include-year")?.checked),
      subevent_date_mode:Boolean(document.getElementById("bk-subevent-date-range")?.checked)?"range":"start",
      subevent_include_year:Boolean(document.getElementById("bk-subevent-include-year")?.checked),
      subevent_include_time:Boolean(document.getElementById("bk-subevent-include-time")?.checked),
      subevent_prefix_enabled:Boolean(document.getElementById("bk-subevent-prefix-enabled")?.checked),
      ...Object.fromEntries(projectFields.map(key=>["project_"+key,Boolean(projectField(key)?.checked)])),
      project_label:projectField("label")?.value||"Project",
    };
  }

  const namingURL = "/api/settings/event-naming";
  const layoutURL = "/api/settings/event-folder-layout";
  const namingStatus = document.getElementById("bk-event-naming-status");
  const saveButton = document.getElementById("bk-event-naming-save");
  let pendingSave = null;
  function layoutNodes(nodes) {
    return nodes.map(({id, name, role, children})=>({
      id, name:name.trim(), role:role||"", children:layoutNodes(children||[]),
    }));
  }
  const stateOfLayout = ({structure_enabled, layout, input_path}) =>
    JSON.stringify({structure_enabled, input_path, nodes:layoutNodes(layout.nodes)});
  const sameNaming = (expected, actual) =>
    Object.entries(expected).every(([key, value])=>actual[key]===value);
  function requireSaved(matches) {
    if(!matches)throw Error("Die gespeicherten Einstellungen stimmen nicht überein.");
  }

  function setNaming(data) {
    bkRenderEventNaming(data);
    savedNaming = namingValues();
  }

  function setLayout(data) {
    folderLayoutState = data;
    savedLayout = stateOfLayout(data);
    bkRenderFolderLayout();
  }

  function read(url) { return bkJson(url, {cache:"no-store"}); }
  function put(url, data) {
    return bkJson(url, {
      method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)
    });
  }

  async function saveLayout() {
    if(!folderLayoutState)return;
    const expected = stateOfLayout(folderLayoutState);
    const data = await put(layoutURL, folderLayoutState);
    requireSaved(stateOfLayout(data)===expected);
    setLayout(data);
    document.dispatchEvent(new CustomEvent("bibliothekar:folder-layout-updated",{detail:data}));
  }

  async function saveNaming() {
    if(!savedNaming)return;
    const values = namingValues();
    const data = await put(namingURL, values);
    const expected = {...values,no_event_label:values.no_event_label.trim().replace(/\s+/g," "),
      project_label:values.project_label.trim().replace(/\s+/g," ")};
    requireSaved(sameNaming(expected, data));
    setNaming(data);
    document.dispatchEvent(new CustomEvent("bibliothekar:event-naming-updated",{detail:data}));
  }

  async function load({strict=false}={}) {
    saveButton.disabled=true;
    namingStatus.textContent="";
    try {
      const [naming, layout] = await Promise.all([read(namingURL), read(layoutURL)]);
      setNaming(naming);
      setLayout(layout);
      saveButton.disabled=false;
    } catch(error) {
      namingStatus.textContent=error.message;
      if(strict)throw error;
    }
  }

  async function saveSettings() {
    if(!savedNaming || !folderLayoutState)throw Error("Die Einstellungen sind noch nicht geladen.");
    if(!sameNaming(savedNaming, namingValues()))await saveNaming();
    if(stateOfLayout(folderLayoutState)!==savedLayout)await saveLayout();
    const [naming, layout] = await Promise.all([read(namingURL), read(layoutURL)]);
    requireSaved(sameNaming(savedNaming, naming) && stateOfLayout(layout)===savedLayout);
  }

  function saveAndVerify() {
    if(!pendingSave){
      saveButton.disabled=true;
      pendingSave=saveSettings().finally(()=>{
        pendingSave=null;
        saveButton.disabled=false;
      });
    }
    return pendingSave;
  }

  saveButton.addEventListener("click",async()=>{
    namingStatus.textContent="Wird gespeichert …";
    try {
      await saveAndVerify();
      namingStatus.textContent="Gespeichert. Die Einstellung gilt nur für neue Ereignisse, Unterereignisse, Sammelordner und Projektordner.";
    } catch(error) {
      namingStatus.textContent=error.message;
    }
  });
  return {load, saveAndVerify};
}
"""

EVENT_PREFERENCES_MARKUP = r"""
      <div id="bk-event-naming-settings">
        <details class="bk-settings-card" id="bk-folder-layout-settings">
          <summary><span>Ordnerstruktur</span><span style="color:var(--bk-muted);font-weight:600">Vorlage für neue Ereignisse</span></summary>
          <div class="bk-settings-card-body">
            <label class="bk-folder-layout-toggle"><input id="bk-folder-layout-enabled" type="checkbox"> <span>Unterordner standardmäßig erstellen</span></label>
            <div id="bk-folder-layout-tree" style="margin-top:12px"></div>
            <label style="display:grid;gap:6px;margin-top:11px">
              <span><strong>Exportordner</strong> <span style="color:var(--bk-muted)">· optional</span></span>
              <select id="bk-folder-export-node">
                <option value="">Kein Ordner fest als Exportordner klassifiziert</option>
              </select>
              <span style="color:var(--bk-muted);font-size:.86rem;line-height:1.35">Dateien in diesem Ordner gelten als Exporte. Die Einstellung wird für neue Ereignisse eingefroren.</span>
            </label>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">
              <button id="bk-folder-add-root" type="button">＋ Ordner</button>
            </div>
          </div>
        </details>

        <details class="bk-settings-card">
          <summary><span>Normale Ereignisse</span><span style="color:var(--bk-muted);font-weight:600">Standardbenennung</span></summary>
          <div class="bk-settings-card-body">
            <div style="display:flex;gap:14px;flex-wrap:wrap">
              <label class="bk-compact-toggle"><input id="bk-event-include-year" type="checkbox"> <span>Jahr einbeziehen</span></label>
              <label class="bk-compact-toggle"><input id="bk-event-include-time" type="checkbox"> <span>Uhrzeit einbeziehen</span></label>
              <label class="bk-compact-toggle"><input id="bk-event-date-range" type="checkbox"> <span>Von–bis im Namen</span></label>
            </div>
            <div class="bk-language-note">Der eingegebene Ereignisname bleibt Bestandteil des Ordnernamens. Bestehende Ereignisse behalten ihren gespeicherten Benennungsstand.</div>
          </div>
        </details>

        <details class="bk-settings-card">
          <summary><span>Unterereignisse</span><span style="color:var(--bk-muted);font-weight:600">Standardbenennung</span></summary>
          <div class="bk-settings-card-body">
            <div style="display:flex;gap:14px;flex-wrap:wrap">
              <label class="bk-compact-toggle"><input id="bk-subevent-include-year" type="checkbox"> <span>Jahr einbeziehen</span></label>
              <label class="bk-compact-toggle"><input id="bk-subevent-include-time" type="checkbox"> <span>Uhrzeit einbeziehen</span></label>
              <label class="bk-compact-toggle"><input id="bk-subevent-date-range" type="checkbox"> <span>Von–bis im Namen</span></label>
            </div>
            <label class="bk-compact-toggle" style="margin-top:10px">
              <input id="bk-subevent-prefix-enabled" type="checkbox">
              <span>Standardmäßig verwenden</span>
            </label>
            <div class="bk-language-note">Der eingegebene Unterereignisname bleibt immer erhalten. Jahr, Uhrzeit und Von–bis lassen sich frei kombinieren. Im Ereignisfenster kann der Standard pro Ereignis mit „Präfix: an/aus“ überschrieben werden.</div>
          </div>
        </details>

        <details class="bk-settings-card">
          <summary><span>Sammelordner</span><span style="color:var(--bk-muted);font-weight:600">bisher „No Event“</span></summary>
          <div class="bk-settings-card-body">
            <label style="display:grid;gap:6px"><span>Bezeichnung für Sammelordner</span><input id="bk-no-event-label" value="Ohne Ereignis"></label>
            <label class="bk-compact-toggle" style="margin-top:10px"><input id="bk-no-event-include-year" type="checkbox"> <span>Jahr einbeziehen</span></label>
            <div class="bk-language-note">Sammelordner werden monatsweise gebildet. Von–bis und Uhrzeit gehören deshalb nicht in ihre Ordnerbenennung.</div>
          </div>
        </details>

        <details class="bk-settings-card" id="bk-project-settings">
          <summary><span>Projektordner</span><span>Standard „Project“</span></summary>
          <div class="bk-settings-card-body">
            <div class="bk-project-settings-fields">
              <label for="bk-project-label">Projektzusatz</label>
              <label class="bk-compact-toggle bk-project-enabled"><input id="bk-project-enabled" type="checkbox"> <span>Projektordner verwenden</span></label>
              <input id="bk-project-label" type="text" value="Project">
            </div>
            <div class="bk-project-options">
              <label class="bk-compact-toggle"><input id="bk-project-include-label" type="checkbox" checked> <span>Projektzusatz verwenden</span></label>
              <label class="bk-compact-toggle"><input id="bk-project-include-year" type="checkbox"> <span>Jahr einbeziehen</span></label>
              <label class="bk-compact-toggle"><input id="bk-project-include-month" type="checkbox"> <span>Monat einbeziehen</span></label>
              <label class="bk-compact-toggle"><input id="bk-project-include-day" type="checkbox"> <span>Tag einbeziehen</span></label>
            </div>
            <div class="bk-language-note">Der erste Aufnahmetag bei der Anlage bestimmt das Datum im Ordnernamen.</div>
          </div>
        </details>

        <section class="bk-settings-preview">
          <strong>Vorschau</strong>
          <div style="color:var(--bk-muted);font-size:.86rem;margin-top:4px">So sehen Ordnerstruktur und Standardbenennung für neue Inhalte aus.</div>
          <div id="bk-event-naming-preview"></div>
          <div class="bk-library-actions" style="margin-top:11px"><button id="bk-event-naming-save" type="button" disabled>Benennung speichern</button></div>
          <div id="bk-event-naming-status" class="bk-library-status" role="status"></div>
        </section>
      </div>
"""


BIBLIOTHEKAR_JS = EVENT_PREFERENCES_JS + r"""
(() => {
  const root = document.documentElement;
  const pageUrl = new URL(window.location.href);
  const bkLibraryId = window.__bkLibraryId || pageUrl.searchParams.get("library") || "main";

  const bkPwaQuickSelectEnabled = () => (
    root.dataset.bkDisplayMode === "standalone"
    && Boolean(window.matchMedia?.("(max-width: 820px)")?.matches)
  );
  let bkPwaSelectGesture = null;
  let bkPwaSuppressClickUntil = 0;

  function bkPwaCardKey(card) {
    if (!card) return "";
    return String(
      card.dataset.bkPwaKey
      || card.dataset.bkSelectionKey
      || card.dataset.metaFile
      || card.dataset.multiFile
      || ""
    );
  }

  function bkPwaGroupCards(group) {
    return [...document.querySelectorAll("[data-bk-pwa-select]")]
      .filter(card => String(card.dataset.bkPwaSelect || "") === String(group || ""));
  }

  function bkPwaFindCard(group, key) {
    return bkPwaGroupCards(group)
      .find(card => bkPwaCardKey(card) === String(key || "")) || null;
  }

  function bkPwaCardSelected(card) {
    if (!card) return false;
    if (card.classList.contains("selected")) return true;
    if (card.getAttribute("aria-selected") === "true") return true;
    const checkbox = card.querySelector('input[type="checkbox"]');
    return Boolean(checkbox?.checked);
  }

  function bkPwaSelectPulse(card) {
    if (!card) return;
    card.classList.remove("bk-pwa-select-wobble");
    void card.offsetWidth;
    card.classList.add("bk-pwa-select-wobble");
    window.setTimeout(() => card.classList.remove("bk-pwa-select-wobble"), 320);
  }

  function bkPwaDispatchSelect(card, phase, selected=null) {
    if (!card) return;
    card.dispatchEvent(new CustomEvent("bk:pwa-select", {
      bubbles: false,
      detail: {
        phase,
        selected,
        key: bkPwaCardKey(card)
      }
    }));
    if (phase !== "end") {
      const live = bkPwaFindCard(
        String(card.dataset.bkPwaSelect || ""),
        bkPwaCardKey(card)
      ) || card;
      bkPwaSelectPulse(live);
    }
  }

  function bkPwaSelectionSafeBounds() {
    const stickyHeight = Number.parseFloat(
      getComputedStyle(root).getPropertyValue("--bk-shell-sticky-height")
    ) || 62;
    return {
      top: Math.max(92, stickyHeight + 34),
      bottom: window.innerHeight - 104
    };
  }

  function bkPwaNearestCard(group, x, y) {
    const bounds = bkPwaSelectionSafeBounds();
    const cards = bkPwaGroupCards(group)
      .map(card => ({card, rect: card.getBoundingClientRect()}))
      .filter(item => (
        item.rect.bottom > 0
        && item.rect.top < window.innerHeight
      ));
    if (!cards.length) return null;

    const safeCards = cards.filter(item => (
      item.rect.top >= bounds.top
      && item.rect.bottom <= bounds.bottom
    ));
    const direct = document.elementFromPoint(x, y)
      ?.closest?.("[data-bk-pwa-select]");
    if (
      direct
      && String(direct.dataset.bkPwaSelect || "") === String(group || "")
    ) {
      const directRect = direct.getBoundingClientRect();
      if (
        directRect.top >= bounds.top
        && directRect.bottom <= bounds.bottom
      ) {
        return direct;
      }
    }

    const candidates = safeCards.length ? safeCards : cards;
    candidates.sort((a, b) => {
      const aY = Math.max(a.rect.top, Math.min(y, a.rect.bottom));
      const bY = Math.max(b.rect.top, Math.min(y, b.rect.bottom));
      const aX = Math.max(a.rect.left, Math.min(x, a.rect.right));
      const bX = Math.max(b.rect.left, Math.min(x, b.rect.right));
      return (
        Math.hypot(x - aX, y - aY)
        - Math.hypot(x - bX, y - bY)
      );
    });
    return candidates[0]?.card || null;
  }

  function bkPwaApplyRange(gesture, currentKey) {
    if (!gesture?.active || !currentKey) return;
    const cards = bkPwaGroupCards(gesture.group);
    const keys = cards.map(bkPwaCardKey);
    const startIndex = keys.indexOf(gesture.startKey);
    const currentIndex = keys.indexOf(String(currentKey));
    if (startIndex < 0 || currentIndex < 0) return;

    const lo = Math.min(startIndex, currentIndex);
    const hi = Math.max(startIndex, currentIndex);
    const nextRange = new Set(keys.slice(lo, hi + 1));
    const changedKeys = new Set([
      ...gesture.rangeKeys,
      ...nextRange
    ]);

    for (const key of changedKeys) {
      const wasInRange = gesture.rangeKeys.has(key);
      const isInRange = nextRange.has(key);
      if (wasInRange === isInRange) continue;

      const card = bkPwaFindCard(gesture.group, key);
      if (!card) continue;
      const desired = isInRange
        ? true
        : Boolean(gesture.baseline.get(key));
      bkPwaDispatchSelect(card, "set", desired);
    }

    gesture.rangeKeys = nextRange;
    gesture.lastKey = String(currentKey);
  }

  function bkPwaUpdateGesturePoint(gesture) {
    if (!gesture?.active) return;
    const card = bkPwaNearestCard(
      gesture.group,
      gesture.lastX,
      gesture.lastY
    );
    if (!card) return;
    const key = bkPwaCardKey(card);
    if (!key) return;
    bkPwaApplyRange(gesture, key);
  }

  function bkPwaAutoScrollSpeed(y) {
    const topEdge = Math.max(
      92,
      Number.parseFloat(
        getComputedStyle(root).getPropertyValue("--bk-shell-sticky-height")
      ) || 92
    ) + 34;
    const bottomEdge = window.innerHeight - 104;
    if (y < topEdge) {
      const ratio = Math.min(1, (topEdge - y) / 92);
      return -(5 + ratio * 17);
    }
    if (y > bottomEdge) {
      const ratio = Math.min(1, (y - bottomEdge) / 92);
      return 5 + ratio * 17;
    }
    return 0;
  }

  function bkPwaSelectionFrame() {
    const gesture = bkPwaSelectGesture;
    if (!gesture?.active) return;
    const speed = bkPwaAutoScrollSpeed(gesture.lastY);
    if (speed) {
      window.scrollBy(0, speed);
    }
    bkPwaUpdateGesturePoint(gesture);
    gesture.frame = window.requestAnimationFrame(bkPwaSelectionFrame);
  }

  function bkPwaFinishGesture() {
    const gesture = bkPwaSelectGesture;
    if (!gesture) return;
    window.clearTimeout(gesture.timer);
    if (gesture.frame) window.cancelAnimationFrame(gesture.frame);
    if (gesture.active) {
      const card = bkPwaFindCard(
        gesture.group,
        gesture.lastKey || gesture.startKey
      ) || bkPwaFindCard(gesture.group, gesture.startKey);
      bkPwaDispatchSelect(card, "end", null);
      bkPwaSuppressClickUntil = Date.now() + 650;
      document.body?.classList.remove("bk-pwa-selecting");
    }
    bkPwaSelectGesture = null;
  }

  document.addEventListener("touchstart", event => {
    if (!bkPwaQuickSelectEnabled() || event.touches.length !== 1) return;
    if (event.target.closest("button,input,select,textarea,a")) return;
    const card = event.target.closest("[data-bk-pwa-select]");
    if (!card) return;
    const touch = event.touches[0];
    const group = String(card.dataset.bkPwaSelect || "");
    const startKey = bkPwaCardKey(card);
    if (!group || !startKey) return;

    const gesture = {
      group,
      startKey,
      lastKey: startKey,
      startX: touch.clientX,
      startY: touch.clientY,
      lastX: touch.clientX,
      lastY: touch.clientY,
      active: false,
      timer: null,
      frame: null,
      baseline: new Map(),
      rangeKeys: new Set()
    };
    gesture.timer = window.setTimeout(() => {
      if (bkPwaSelectGesture !== gesture) return;
      gesture.active = true;
      for (const item of bkPwaGroupCards(group)) {
        gesture.baseline.set(
          bkPwaCardKey(item),
          bkPwaCardSelected(item)
        );
      }
      gesture.rangeKeys = new Set([startKey]);
      document.body?.classList.add("bk-pwa-selecting");
      bkPwaDispatchSelect(
        bkPwaFindCard(group, startKey) || card,
        "start",
        true
      );
      gesture.frame = window.requestAnimationFrame(bkPwaSelectionFrame);
      try { window.navigator.vibrate?.(12); } catch (_) {}
    }, 380);
    bkPwaSelectGesture = gesture;
  }, {passive: true, capture: true});

  document.addEventListener("touchmove", event => {
    const gesture = bkPwaSelectGesture;
    if (!gesture || event.touches.length !== 1) return;
    const touch = event.touches[0];
    gesture.lastX = touch.clientX;
    gesture.lastY = touch.clientY;
    if (!gesture.active) {
      const dx = touch.clientX - gesture.startX;
      const dy = touch.clientY - gesture.startY;
      if (Math.hypot(dx, dy) > 11) {
        window.clearTimeout(gesture.timer);
        bkPwaSelectGesture = null;
      }
      return;
    }
    event.preventDefault();
    bkPwaUpdateGesturePoint(gesture);
  }, {passive: false, capture: true});

  document.addEventListener("touchend", bkPwaFinishGesture, {passive: true, capture: true});
  document.addEventListener("touchcancel", bkPwaFinishGesture, {passive: true, capture: true});
  document.addEventListener("click", event => {
    if (Date.now() >= bkPwaSuppressClickUntil) return;
    if (!event.target.closest("[data-bk-pwa-select]")) return;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);

  function bkLibraryHref(href, libraryId=bkLibraryId) {
    try {
      const url = new URL(String(href || "/"), window.location.href);
      if (url.origin !== window.location.origin) return String(href || "/");
      if (!url.pathname.startsWith("/api/")) {
        url.searchParams.set("library", libraryId || "main");
      }
      return url.pathname + url.search + url.hash;
    } catch (_) {
      return String(href || "/");
    }
  }

  document.querySelectorAll('a[href^="/"]').forEach(link => {
    link.setAttribute("href", bkLibraryHref(link.getAttribute("href")));
  });

  const bkTitleHelpTriggers = [...document.querySelectorAll("[data-bk-title-help]")];

  function bkCloseTitleHelps(except=null) {
    bkTitleHelpTriggers.forEach(trigger => {
      if (trigger === except) return;
      trigger.classList.remove("is-open");
      trigger.setAttribute("aria-expanded", "false");
    });
  }

  function bkToggleTitleHelp(trigger) {
    if (!trigger) return;
    const opening = !trigger.classList.contains("is-open");
    bkCloseTitleHelps(opening ? trigger : null);
    trigger.classList.toggle("is-open", opening);
    trigger.setAttribute("aria-expanded", opening ? "true" : "false");
  }

  bkTitleHelpTriggers.forEach(trigger => {
    trigger.addEventListener("click", event => {
      event.preventDefault();
      event.stopPropagation();
      bkToggleTitleHelp(trigger);
    });
    trigger.addEventListener("keydown", event => {
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      bkToggleTitleHelp(trigger);
    });
  });

  document.addEventListener("click", event => {
    if (!event.target.closest("[data-bk-title-help]")) bkCloseTitleHelps();
  });

  const currentLibraryName = document.getElementById("bk-current-library-name");
  async function bkRefreshCurrentLibraryName() {
    if (!currentLibraryName) return;
    try {
      const response = await fetch("/api/libraries/current", {cache:"no-store"});
      if (!response.ok) throw new Error();
      const data = await response.json();
      const name = String(data.display_name || data.library_id || bkLibraryId || "Bibliothek");
      currentLibraryName.textContent = name;
      currentLibraryName.title = name;
    } catch (_) {
      // Serverseitig eingeblendeten Bibliotheksnamen bei Netzfehler beibehalten.
      currentLibraryName.title = currentLibraryName.textContent;
    }
  }
  bkRefreshCurrentLibraryName();

  const stored = localStorage.getItem("bibliothekar-theme") || "light";

  function applyTheme(choice) {
    const resolved = choice === "system"
      ? (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
      : choice;
    root.dataset.bkTheme = resolved;
    root.dataset.bkThemeChoice = choice;
    document.querySelectorAll("[data-bk-theme-choice]").forEach(button => {
      button.classList.toggle("active", button.dataset.bkThemeChoice === choice);
    });
  }

  applyTheme(stored);
  matchMedia("(prefers-color-scheme: dark)").addEventListener?.("change", () => {
    if ((localStorage.getItem("bibliothekar-theme") || "light") === "system") applyTheme("system");
  });

  document.querySelectorAll("[data-bk-theme-choice]").forEach(button => {
    button.addEventListener("click", () => {
      const choice = button.dataset.bkThemeChoice;
      localStorage.setItem("bibliothekar-theme", choice);
      applyTheme(choice);
    });
  });

  const menuButton = document.getElementById("bk-menu-button");
  const menu = document.getElementById("bk-menu");
  const tasksButton = document.getElementById("bk-task-button");
  const pwaMenuButton = document.getElementById("bk-pwa-menu-button");
  const pwaTasksButton = document.getElementById("bk-pwa-task-button");
  const taskPanel = document.getElementById("bk-task-panel");
  const taskPanelHome = taskPanel?.parentNode || null;
  const taskPanelHomeNext = taskPanel?.nextSibling || null;
  const menuHome = menu?.parentNode || null;
  const menuHomeNext = menu?.nextSibling || null;

  function restoreMenu() {
    if (!menu) return;
    menu.setAttribute("hidden", "");
    menu.classList.remove("bk-menu-portaled");
    menu.style.removeProperty("top");
    menu.style.removeProperty("right");
    menu.style.removeProperty("left");
    if (menuHome) menuHome.insertBefore(menu, menuHomeNext);
  }

  function openMenu() {
    const anchor = arguments[0] || menuButton;
    if (!menu || !anchor) return;
    const rect=anchor.getBoundingClientRect();
    document.body.appendChild(menu);
    menu.classList.add("bk-menu-portaled");
    menu.style.top=Math.round(rect.bottom + 8)+"px";
    menu.style.right=Math.max(10,Math.round(window.innerWidth - rect.right))+"px";
    menu.removeAttribute("hidden");
  }

  function restoreTaskPanel() {
    if (!taskPanel) return;
    taskPanel.setAttribute("hidden", "");
    taskPanel.classList.remove("bk-task-panel-portaled");
    taskPanel.style.removeProperty("top");
    taskPanel.style.removeProperty("right");
    taskPanel.style.removeProperty("left");
    if (taskPanelHome) taskPanelHome.insertBefore(taskPanel, taskPanelHomeNext);
  }

  function openTaskPanel() {
    const anchor = arguments[0] || tasksButton;
    if (!taskPanel || !anchor) return;
    const rect=anchor.getBoundingClientRect();
    document.body.appendChild(taskPanel);
    taskPanel.classList.add("bk-task-panel-portaled");
    taskPanel.style.top=Math.round(rect.bottom + 8)+"px";
    taskPanel.style.right=Math.max(10,Math.round(window.innerWidth - rect.right))+"px";
    taskPanel.removeAttribute("hidden");
  }

  function closePopovers(except) {
    if (except !== menu) restoreMenu();
    if (except !== taskPanel) restoreTaskPanel();
  }

  function toggleMenu(event, anchor) {
    event?.preventDefault?.();
    event?.stopPropagation?.();
    const willOpen = menu?.hasAttribute("hidden");
    closePopovers(willOpen ? menu : null);
    if (willOpen) openMenu(anchor); else restoreMenu();
  }

  function toggleTaskPanel(event, anchor) {
    event?.preventDefault?.();
    event?.stopPropagation?.();
    const willOpen = taskPanel?.hasAttribute("hidden");
    closePopovers(willOpen ? taskPanel : null);
    if (willOpen) openTaskPanel(anchor); else restoreTaskPanel();
  }

  menuButton?.addEventListener("click", event => toggleMenu(event, menuButton));
  tasksButton?.addEventListener("click", event => toggleTaskPanel(event, tasksButton));
  pwaMenuButton?.addEventListener("click", event => toggleMenu(event, pwaMenuButton));
  pwaTasksButton?.addEventListener("click", event => toggleTaskPanel(event, pwaTasksButton));

  document.addEventListener("click", (event) => {
    if (
      !event.target.closest(".bk-shell-actions")
      && !event.target.closest(".bk-pwa-task-toggle")
      && !event.target.closest(".bk-pwa-menu-toggle")
      && !event.target.closest(".bk-task-panel")
      && !event.target.closest(".bk-menu")
    ) closePopovers(null);
  });

  function openDialog(id) {
    closePopovers(null);
    document.getElementById(id)?.showModal?.();
  }

  const archiveScanButton = document.getElementById("bk-archive-scan-start");
  const archiveScanCancel = document.getElementById("bk-archive-scan-cancel");
  const archiveScanProgress = document.getElementById("bk-archive-scan-progress");
  const archiveScanState = document.getElementById("bk-archive-scan-state");
  const archiveScanLast = document.getElementById("bk-archive-scan-last");
  const archiveScanResult = document.getElementById("bk-archive-scan-result");
  const archiveScanDialog = document.getElementById("bk-settings-dialog");
  let archiveScanTimer;
  let archiveScanRequest = 0;
  let archiveScanId;
  const archiveScanActive = new Set(["queued", "running", "interrupted", "cancelling"]);
  function archiveScanText(de, en) {
    return document.documentElement.dataset.bkLocale === "de" ? de : en;
  }
  const archiveScanKinds = {
    added: ["Neu", "New"], missing: ["Fehlend", "Missing"],
    moved: ["Verschoben oder umbenannt", "Moved or renamed"], changed: ["Inhalt geändert", "Content changed"],
    unassigned: ["Nicht eindeutig zugeordnet", "Unassigned"],
  };

  function renderArchiveScan(state) {
    const active = archiveScanActive.has(state.status);
    const cancelling = state.status === "cancelling";
    archiveScanId = state.id;
    archiveScanButton.disabled = active;
    archiveScanCancel.hidden = !active;
    archiveScanCancel.disabled = !state.id || cancelling;
    archiveScanCancel.textContent = archiveScanText("Scan abbrechen", "Cancel scan");
    archiveScanProgress.hidden = !active;
    if (state.percent == null) archiveScanProgress.removeAttribute("value");
    else archiveScanProgress.value = state.percent;
    const phases = {
      idle: ["Bereit", "Ready"], queued: ["Scan wartet", "Scan queued"],
      discovery: ["Archivdateien werden erfasst", "Discovering archive files"],
      hashing: ["Dateien werden per SHA-256 geprüft", "Checking files with SHA-256"],
      completed: ["Scan abgeschlossen", "Scan complete"],
      failed: ["Scan fehlgeschlagen", "Scan failed"],
      interrupted: ["Unterbrochen · wird erneut gestartet", "Interrupted · restarting"],
      cancelling: ["Scan wird abgebrochen", "Cancelling scan"],
      cancelled: ["Scan abgebrochen", "Scan cancelled"],
    };
    const status = state.status === "running" ? state.phase : state.status;
    const counters = Number.isInteger(state.total)
      ? " · " + state.checked + " / " + state.total + " " + archiveScanText("Dateien", "files")
        + (state.percent == null ? "" : " · " + state.percent + " %"
          + (state.total_bytes > 0 ? archiveScanText(" der Daten", " of data") : ""))
      : "";
    const eta = state.eta_seconds == null
      ? archiveScanText("Wird berechnet", "Calculating")
      : state.eta_seconds < 60
        ? archiveScanText("Weniger als eine Minute", "Less than a minute")
        : archiveScanText("Ca. ", "About ") + Math.ceil(state.eta_seconds / 60) + " min";
    archiveScanState.textContent = archiveScanText(...phases[status]) + counters
      + (state.status === "running" && state.phase === "hashing"
        ? " · " + archiveScanText("Restzeit", "Time remaining") + " · " + eta : "")
      + (state.status === "failed" && state.error ? " · " + state.error : "");
    archiveScanLast.textContent = archiveScanText("Letzter erfolgreicher Scan", "Last successful scan") + " · "
      + (state.last_success_at ? new Date(state.last_success_at).toLocaleString(document.documentElement.lang)
        : archiveScanText("Noch keiner", "None yet"));
    const findings = Object.entries(state.result || {}).filter(([, count]) => count);
    archiveScanResult.textContent = findings.length
      ? findings.map(([kind, count]) => archiveScanText(...archiveScanKinds[kind]) + " " + count).join(" · ")
        + " · " + archiveScanText("Details unter Aufgaben", "See Tasks for details")
      : state.result ? archiveScanText("Keine Abweichungen gefunden.", "No differences found.") : "";
    if (state.technical_backups) {
      archiveScanResult.textContent += " · " + archiveScanText("Technische Übernahmesicherungen", "Technical adoption backups")
        + " " + state.technical_backups;
    }
    const pending = archiveScanDialog?.open && !archiveScanButton.closest(".bk-settings-panel").hidden;
    if (pending && active) archiveScanTimer = setTimeout(() => refreshArchiveScan(), 2000);
  }

  async function refreshArchiveScan(method="GET", scanId=null) {
    if (!archiveScanButton) return;
    const request = ++archiveScanRequest;
    clearTimeout(archiveScanTimer);
    if (method==="POST") {
      archiveScanButton.disabled = true;
      archiveScanCancel.disabled = true;
    }
    try {
      const path = "/api/settings/archive-inventory" + (scanId ? "/" + encodeURIComponent(scanId) + "/cancel" : "");
      const state = await bkJson(path, {method, cache:"no-store"});
      if (request === archiveScanRequest) {
        renderArchiveScan(state);
        if (state.status === "completed") window.dispatchEvent(new Event("bk-activity-refresh"));
      }
    } catch (error) {
      if (request !== archiveScanRequest) return;
      archiveScanState.textContent = error.message;
      if (archiveScanDialog?.open && !archiveScanButton.closest(".bk-settings-panel").hidden) {
        archiveScanTimer = setTimeout(() => refreshArchiveScan(), 3000);
      }
    }
  }
  archiveScanButton?.addEventListener("click", () => refreshArchiveScan("POST"));
  archiveScanCancel?.addEventListener("click", () => {
    if (archiveScanId) refreshArchiveScan("POST", archiveScanId);
  });
  archiveScanDialog?.addEventListener("close", () => clearTimeout(archiveScanTimer));
  window.addEventListener("bk-language-changed", () => {
    if (archiveScanDialog?.open && archiveScanButton && !archiveScanButton.closest(".bk-settings-panel").hidden) {
      refreshArchiveScan();
    }
  });

  function setSettingsArea(area) {
    document.querySelectorAll("[data-bk-settings-area]").forEach(button => {
      button.classList.toggle("active", button.dataset.bkSettingsArea === area);
    });
    document.querySelectorAll("[data-bk-settings-panel]").forEach(panel => {
      panel.hidden = panel.dataset.bkSettingsPanel !== area;
    });
    if (area === "general") refreshArchiveScan();
    else clearTimeout(archiveScanTimer);
  }
  document.querySelectorAll("[data-bk-settings-area]").forEach(button => {
    button.addEventListener("click", () => setSettingsArea(button.dataset.bkSettingsArea));
  });
  setSettingsArea("appearance");
  if (new URLSearchParams(location.search).get("settings") === "libraries") {
    setSettingsArea("libraries");
    openDialog("bk-settings-dialog");
    bkRefreshLibraryManagement();
  }

  document.querySelector("[data-bk-open-settings]")?.addEventListener("click", () => {
    openDialog("bk-settings-dialog");
    bkRefreshLibraryManagement();
    if (archiveScanButton && !archiveScanButton.closest(".bk-settings-panel").hidden) refreshArchiveScan();
  });
  document.querySelector("[data-bk-open-library]")?.addEventListener("click", () => {
    openDialog("bk-library-dialog");
    bkRefreshLibrarySwitcher();
  });
  document.querySelector("[data-bk-open-about]")?.addEventListener("click", () => openDialog("bk-about-dialog"));
  document.querySelectorAll("[data-bk-dialog-close]").forEach(button => {
    button.addEventListener("click", () => button.closest("dialog")?.close());
  });

""" + SETTINGS_REQUEST_JS + r"""  async function bkRefreshLibrarySwitcher() {
    const host = document.getElementById("bk-library-switch-list");
    if (!host) return;
    host.innerHTML = '<div style="color:var(--bk-muted)">Bibliotheken werden geladen …</div>';
    try {
      const [listData, currentData] = await Promise.all([
        bkJson("/api/libraries"),
        bkJson("/api/libraries/current"),
      ]);
      const current = String(currentData.library_id || bkLibraryId);
      const libraries = listData.libraries || [];
      host.innerHTML = libraries.map(row => {
        const id = String(row.library_id || "");
        const active = id === current;
        return '<button type="button" class="bk-library-switch '+(active?'active':'')+'" data-bk-library-switch="'+bkEscape(id)+'">'
          +'<span><strong>'+bkEscape(row.display_name || id)+'</strong><small>'
          +(row.is_main?'Hauptbibliothek':'Bibliothek')
          +(active?' · aktuell':'')
          +'</small></span>'
          +'<span class="badge '+(active?'success':'')+'">'+(active?'Aktiv':'Öffnen')+'</span>'
          +'</button>';
      }).join("") || '<div style="color:var(--bk-muted)">Keine aktive Bibliothek gefunden.</div>';
      host.querySelectorAll("[data-bk-library-switch]").forEach(button => {
        button.addEventListener("click", () => {
          const target = String(button.dataset.bkLibrarySwitch || "main");
          const next = new URL(window.location.href);
          next.searchParams.set("library", target);
          window.location.assign(next.pathname + next.search + next.hash);
        });
      });
    } catch (error) {
      host.innerHTML = '<div style="color:var(--bk-danger)">'+bkEscape(error.message)+'</div>';
    }
  }

  function bkLibraryCard(row, open=false) {
    const id = String(row.library_id || "");
    const inactive = !row.is_active;
    return '<details class="bk-library-card" data-bk-library-card="'+bkEscape(id)+'" '+(open?'open':'')+'>'
      +'<summary><div class="bk-library-card-head"><div><strong>'+bkEscape(row.display_name || id)+'</strong>'
      +'<div style="color:var(--bk-muted);font-size:.84rem;margin-top:3px">'+(row.is_main?'Hauptbibliothek':'Bibliothek')
      +(inactive?' · deaktiviert':' · aktiv')+'</div></div>'
      +'<span class="badge '+(!inactive?'success':'')+'">'+(!inactive?'Aktiv':'Inaktiv')+'</span></div></summary>'
      +'<div class="bk-library-card-body">'
      +'<label style="display:grid;gap:5px"><span>Anzeigename</span>'
      +'<input data-bk-library-name value="'+bkEscape(row.display_name || id)+'"></label>'
      +'<label style="display:grid;gap:5px"><span>Arbeitsbereich · RW</span>'
      +'<input data-bk-library-work value="'+bkEscape(row.work_root || "")+'"></label>'
      +'<label style="display:grid;gap:5px"><span>Archiv · eigener RO-Mount</span>'
      +'<input data-bk-library-archive value="'+bkEscape(row.archive_root || "")+'"></label>'
      +'<div class="bk-library-meta"><span>Technische ID: '+bkEscape(id)+'</span>'
      +'<span>Pfadänderungen verschieben keine Dateien. Ein externer Pfad muss zuvor in TrueNAS gemountet sein.</span></div>'
      +'<div class="bk-library-actions">'
      +'<button type="button" data-bk-library-save>Speichern</button>'
      +'<button type="button" data-bk-library-check>Prüfen</button>'
      +(!inactive?'<button type="button" data-bk-library-adopt>Bestehende Sammlung übernehmen</button>'
        +'<a href="/legacy-adoption/history?library='+encodeURIComponent(id)+'">Übernahmehistorie</a>':'')
      +(row.is_main?'':(
        inactive
          ? '<button type="button" data-bk-library-activate class="bk-positive-action">Aktivieren</button>'
          : '<button type="button" data-bk-library-deactivate>Deaktivieren</button>'
      ))
      +(row.is_main?'':'<button type="button" data-bk-library-unregister class="danger-button">Bibliothek entfernen</button>')
      +'</div><div class="bk-library-status" data-bk-library-status></div></div></details>';
  }

  async function bkRefreshLibraryManagement() {
    const host = document.getElementById("bk-library-management-list");
    if (!host) return;
    const openIds = new Set(
      [...host.querySelectorAll("[data-bk-library-card][open]")]
        .map(card => String(card.dataset.bkLibraryCard || ""))
    );
    host.innerHTML = '<div style="color:var(--bk-muted)">Bibliotheken werden geladen …</div>';
    try {
      const data = await bkJson("/api/libraries?include_inactive=true");
      host.innerHTML = (data.libraries || []).map(row => (
        bkLibraryCard(row, openIds.has(String(row.library_id || "")))
      )).join("");
      bindLibraryManagementActions(host);
    } catch (error) {
      host.innerHTML = '<div style="color:var(--bk-danger)">'+bkEscape(error.message)+'</div>';
    }
  }

  function setLibraryCardStatus(card, message, ok=false) {
    const node = card?.querySelector("[data-bk-library-status]");
    if (!node) return;
    node.textContent = message || "";
    node.classList.toggle("is-ok", Boolean(ok));
    node.classList.toggle("is-error", Boolean(message) && !ok);
  }

  function bindLibraryManagementActions(host) {
    host.querySelectorAll("[data-bk-library-card]").forEach(card => {
      const id = String(card.dataset.bkLibraryCard || "");
      const name = card.querySelector("[data-bk-library-name]");
      const work = card.querySelector("[data-bk-library-work]");
      const archive = card.querySelector("[data-bk-library-archive]");
      const adopt = card.querySelector("[data-bk-library-adopt]");
      adopt?.addEventListener("click", async () => {
        adopt.disabled = true;
        try {
          const params = new URLSearchParams({library:id,mode:"library"});
          const result = await bkJson("/api/legacy-adoption/eligibility?"+params);
          if (result.eligible) {
            window.location.assign("/legacy-adoption?"+params);
            return;
          }
          const translate = text => window.BibliothekarI18n?.t(text) || text;
          const messages = result.blockers.map(text => {
            const separator = text.indexOf(": ");
            return separator === -1 ? translate(text) : translate(text.slice(0,separator))+text.slice(separator);
          });
          setLibraryCardStatus(card, messages.join("\n"));
        } catch (error) {
          setLibraryCardStatus(card, error.message);
        } finally {
          adopt.disabled = false;
        }
      });
      card.querySelector("[data-bk-library-save]")?.addEventListener("click", async () => {
        try {
          await bkJson("/api/libraries/"+encodeURIComponent(id), {
            method:"PATCH", headers:{"Content-Type":"application/json"},
            body:JSON.stringify({
              display_name:name?.value || "",
              work_root:work?.value || "",
              archive_root:archive?.value || "",
            }),
          });
          setLibraryCardStatus(card, "Bibliothekseinstellungen gespeichert. Es wurden keine Dateien verschoben.", true);
          await bkRefreshLibrarySwitcher();
          await bkRefreshLibraryManagement();
        } catch (error) { setLibraryCardStatus(card, error.message); }
      });
      card.querySelector("[data-bk-library-check]")?.addEventListener("click", async () => {
        try {
          const result = await bkJson("/api/libraries/check", {
            method:"POST", headers:{"Content-Type":"application/json"},
            body:JSON.stringify({
              library_id:id,
              work_root:work?.value || "",
              archive_root:archive?.value || "",
            }),
          });
          const hardlink = result.hardlink_to_central_stock;
          const suffix = hardlink === true
            ? " · Hardlinks zum Zentralbestand möglich."
            : hardlink === false
              ? " · Unterschiedliche Dateisysteme: Kopieren/Verschieben erforderlich."
              : "";
          setLibraryCardStatus(card, result.valid ? "Prüfung PASS"+suffix : (result.errors || []).join("\n"), result.valid);
        } catch (error) { setLibraryCardStatus(card, error.message); }
      });
      card.querySelector("[data-bk-library-deactivate]")?.addEventListener("click", async () => {
        if (!(await window.BibliothekarI18n.confirmAsync("Bibliothek deaktivieren? Dateien, Datenbank und Archiv bleiben erhalten."))) return;
        try {
          await bkJson("/api/libraries/"+encodeURIComponent(id)+"/deactivate", {method:"POST"});
          if (id === bkLibraryId) {
            window.location.assign(bkLibraryHref(window.location.pathname, "main"));
            return;
          }
          await bkRefreshLibraryManagement();
        } catch (error) { setLibraryCardStatus(card, error.message); }
      });
      card.querySelector("[data-bk-library-activate]")?.addEventListener("click", async () => {
        try {
          await bkJson("/api/libraries/"+encodeURIComponent(id)+"/activate", {method:"POST"});
          await bkRefreshLibraryManagement();
        } catch (error) { setLibraryCardStatus(card, error.message); }
      });
      card.querySelector("[data-bk-library-unregister]")?.addEventListener("click", async () => {
        if (!(await window.BibliothekarI18n.confirmAsync("Bibliothek entfernen? Archiv, Datenbank und Arbeitsordner bleiben erhalten. Historische Besitznachweise werden aufbewahrt. Späterer Wiedereinzug nur über Folder Import."))) return;
        try {
          await bkJson("/api/libraries/"+encodeURIComponent(id)+"/unregister", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({confirmation:'REMOVE LIBRARY'})});
          if (id === bkLibraryId) {
            window.location.assign(bkLibraryHref(window.location.pathname, "main"));
            return;
          }
          await bkRefreshLibraryManagement();
        } catch (error) { setLibraryCardStatus(card, error.message); }
      });
    });
  }

  const newLibraryName = document.getElementById("bk-new-library-name");
  const newLibraryWork = document.getElementById("bk-new-library-work");
  const newLibraryArchive = document.getElementById("bk-new-library-archive");
  const newLibraryCreate = document.getElementById("bk-new-library-create");
  const newLibraryStatus = document.getElementById("bk-new-library-status");
  let newLibraryChecked = false;

  function resetNewLibraryCheck() {
    newLibraryChecked = false;
    if (newLibraryCreate) newLibraryCreate.disabled = true;
    if (newLibraryStatus) {
      newLibraryStatus.textContent = "";
      newLibraryStatus.className = "bk-library-status";
    }
  }
  [newLibraryName,newLibraryWork,newLibraryArchive].forEach(input => input?.addEventListener("input", resetNewLibraryCheck));

  document.getElementById("bk-new-library-check")?.addEventListener("click", async () => {
    if (!newLibraryStatus) return;
    newLibraryStatus.textContent = "Mountpfade werden geprüft …";
    newLibraryStatus.className = "bk-library-status";
    try {
      const result = await bkJson("/api/libraries/check", {
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
          work_root:newLibraryWork?.value || "",
          archive_root:newLibraryArchive?.value || "",
          default_library_id:(newLibraryWork?.value || "").trim() ? "" : "__preview__new-library",
        }),
      });
      newLibraryChecked = Boolean(result.valid);
      newLibraryCreate.disabled = !newLibraryChecked;
      newLibraryStatus.textContent = result.valid
        ? "Prüfung PASS. Die Bibliothek kann erstellt werden."
        : (result.errors || []).join("\n");
      newLibraryStatus.className = "bk-library-status "+(result.valid?"is-ok":"is-error");
    } catch (error) {
      newLibraryChecked = false;
      newLibraryCreate.disabled = true;
      newLibraryStatus.textContent = error.message;
      newLibraryStatus.className = "bk-library-status is-error";
    }
  });

  newLibraryCreate?.addEventListener("click", async () => {
    if (!newLibraryChecked) return;
    newLibraryCreate.disabled = true;
    try {
      const result = await bkJson("/api/libraries", {
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
          display_name:newLibraryName?.value || "",
          work_root:newLibraryWork?.value || "",
          archive_root:newLibraryArchive?.value || "",
        }),
      });
      const created = result.library || {};
      newLibraryStatus.textContent = "Bibliothek „"+String(created.display_name || "")+"“ wurde erstellt.";
      newLibraryStatus.className = "bk-library-status is-ok";
      newLibraryName.value = "";
      newLibraryWork.value = "";
      newLibraryArchive.value = "";
      newLibraryChecked = false;
      await bkRefreshLibraryManagement();
      await bkRefreshLibrarySwitcher();
    } catch (error) {
      newLibraryStatus.textContent = error.message;
      newLibraryStatus.className = "bk-library-status is-error";
    }
  });

  const storageSettings = document.getElementById("bk-storage-path-settings");

  function bkRenderStorageSettings(data) {
    if (!storageSettings || !data) return;
    const setText=(id,value)=>{const node=document.getElementById(id);if(node)node.textContent=String(value||"");};
    setText("bk-storage-workspace-root", data.workspace_root || "/workspace");
    const t=value=>window.BibliothekarI18n?.t?.(value)||value;
    const descriptions = [
      ["backup", "SD-Kartensicherungen", data.backup_root, "Zentraler Aufnahmebestand und geprüfte Rückkehrkopien aus dem Archiv."],
      ["workspaces", "Bibliotheks-Arbeitsbereiche", data.workspaces_root, "Unabhängige Arbeitsordner der registrierten Bibliotheken."],
      ["metadata", "Metadatenkorrektur", data.metadata_root, "Temporäre, geprüfte Metadatenkorrekturen; Allgemein und Stapelkorrektur."],
      ["trash", "Papierkorb", data.trash_root, "Zurückgehaltene Dateien bis zur ausdrücklich bestätigten endgültigen Löschung."]
    ];
    for (const [id,label,path,purpose] of descriptions) {
      const node=document.getElementById("bk-storage-"+id+"-preview");
      if(!node)continue;
      const title=document.createElement("strong"),code=document.createElement("code"),help=document.createElement("small");
      title.textContent=t(label);code.textContent=String(path||"");help.textContent=t(purpose);
      node.replaceChildren(title,document.createElement("br"),code,document.createElement("br"),help);
    }
  }

  async function bkLoadStorageSettings() {
    if (!storageSettings) return;
    const status=document.getElementById("bk-storage-status");
    try {
      const data=await bkJson("/api/settings/storage-paths");
      bkRenderStorageSettings(data);
      if(status){status.textContent="";status.className="bk-library-status";}
    } catch(error) {
      if(status){status.textContent=error.message;status.className="bk-library-status is-error";}
    }
  }

  document.querySelector("[data-bk-open-settings]")?.addEventListener("click", bkLoadStorageSettings);

  const eventPreferences = bkEventPreferences(bkJson, bkEscape);
  document.querySelector("[data-bk-open-settings]")?.addEventListener("click", eventPreferences.load);

  // Quellenwahl 0.22.1: drei gleichwertige Quellkarten im Importbereich.
  const sourcePicker = document.getElementById("bk-source-picker");
  if (sourcePicker) {
    const otherPanel = document.querySelector(".other-source-panel");

    const setSourceMode = (mode) => {
      sourcePicker.querySelectorAll("[data-source-mode]").forEach(button => {
        button.classList.toggle("active", button.dataset.sourceMode === mode);
        button.setAttribute("aria-pressed", button.dataset.sourceMode === mode ? "true" : "false");
      });

      document.querySelectorAll("[data-source-pane]").forEach(pane => {
        pane.hidden = pane.dataset.sourcePane !== mode;
      });

      // Die drei Quellkarten sind echte exklusive Ansichten. Insbesondere darf
      // der SD-Kartenstatus nicht unter Laufwerk oder Ordner/Sicherung stehen.
      document.body.dataset.bkSourceMode = mode;

      if (mode === "sd") {
        if (otherPanel) otherPanel.open = false;
      } else {
        if (otherPanel) otherPanel.open = true;
        const target = mode === "drive"
          ? document.getElementById("device-select")
          : document.getElementById("folder-root-select");
        setTimeout(() => target?.scrollIntoView({behavior:"smooth", block:"center"}), 30);
      }
    };

    sourcePicker.querySelectorAll("[data-source-mode]").forEach(button => {
      button.addEventListener("click", () => setSourceMode(button.dataset.sourceMode));
    });
    setSourceMode("sd");
  }

  let structureTaskAutoOpened = false;

  async function refreshTasks() {
    const countNodes = document.querySelectorAll("[data-bk-task-count]");
    const panel = document.getElementById("bk-task-panel");
    try {
      const response = await fetch("/api/tasks", {cache:"no-store", headers:{"X-Bibliothekar-Library":bkLibraryId}});
      if (!response.ok) throw new Error();
      const data = await response.json();
      const tasks = data.tasks || [];
      const count = Number(data.count || 0);
      countNodes.forEach(node => { node.textContent = String(count); });
      if (panel) {
        const escTask = value => String(value ?? "")
          .replaceAll("&", "&amp;")
          .replaceAll("<", "&lt;")
          .replaceAll('"', "&quot;");

        const taskEntry = task => {
          let detail=String(task.detail||"");
          if(document.documentElement.dataset.bkLocale!=="de" && task.kind==="event_structure_change"){
            detail=detail.replace("manuelle Ordner-/Dateiänderung erkannt","manual folder/file change detected")
              .replace("Archiv · event.json ersetzen und prüfen","Archive · replace and verify event.json")
              .replace("Prüfung erforderlich","review required");
          }
          return '<a class="bk-task-entry" href="' +
            bkLibraryHref(task.href || "/events")
              .replaceAll("&", "&amp;")
              .replaceAll('"', "&quot;") +
            '" style="display:block;padding:10px;border-radius:10px;color:inherit;text-decoration:none"><strong style="display:block">' +
            escTask(task.title || "Aufgabe") +
            '</strong><span style="color:var(--bk-muted);font-size:.9rem">' +
            escTask(detail) +
            '</span></a>';
        };

        panel.innerHTML = count
          ? '<strong style="display:block;padding:7px 9px">Offene Aufgaben · ' +
            count +
            '</strong>' +
            tasks.map(taskEntry).join("")
          : '<div style="padding:10px"><strong>Keine offenen Aufgaben</strong><div style="color:var(--bk-muted);margin-top:5px">Alles erledigt.</div></div>';

      }
      const hasStructureTask = tasks.some(task => task.kind === "event_structure_change");
      if (hasStructureTask && !structureTaskAutoOpened) {
        structureTaskAutoOpened = true;
        if (taskPanel?.hasAttribute("hidden")) openTaskPanel();
      }
    } catch (_) {
      countNodes.forEach(node => { node.textContent = "–"; });
    }
  }
  refreshTasks();
  setInterval(refreshTasks, 5000);

  const externalChangeDialog = document.getElementById("bk-external-change-dialog");
  const externalChangeTitle = document.getElementById("bk-external-change-title");
  const externalChangeLead = document.getElementById("bk-external-change-lead");
  const externalChangeList = document.getElementById("bk-external-change-list");
  const externalChangeActions = document.getElementById("bk-external-change-actions");
  // Prevent a concurrently scheduled poll from reopening the modal while
  // the acknowledgement request is still in flight.
  let bkExternalDismissInFlight = false;
  let bkExternalNoticeGeneration = 0;

  function bkEscapeNotice(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  async function bkExternalState() {
    const response = await fetch(
      "/api/external-change-notices/state",
      {cache: "no-store"}
    );
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(
        data.detail || "Dateisystemhinweise konnten nicht geladen werden."
      );
    }
    return data;
  }

  async function bkAcknowledgeNotices(ids) {
    const response = await fetch(
      "/api/external-change-notices/acknowledge",
      {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({notice_ids: ids})
      }
    );
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(
        data.detail || "Hinweis konnte nicht bestätigt werden."
      );
    }
    return data;
  }

  // Keep persisted German notices and their structured paths in SQLite intact.
  // Render known notice codes in English; unknown legacy diagnostics remain
  // accessible as an original technical record rather than being mistranslated.
  function bk0511NoticeLanguage(de,en) {
    return document.documentElement.dataset.bkLocale === "de" ? de : en;
  }

  function bk0511NoticePresentation(row,field) {
    const source=String(row[field]||"");
    const kind=String(row.kind||"");
    const details=row.details||{};
    // Structured identity is authoritative in BOTH locales. This also
    // distinguishes a filename change from a genuine placement conflict.
    if(kind==="filename_rename") {
      if(field==="title") return bk0511NoticeLanguage("Datei umbenannt","File renamed");
      const oldPath=String(details.expected_relative_path||"");
      const newPath=String(details.observed_relative_path||row.relative_path||"");
      const oldName=oldPath.split("/").pop();
      const newName=newPath.split("/").pop();
      return bk0511NoticeLanguage(
        "Die Datei wurde im gleichen Ordner umbenannt. Alter Dateiname: ","The file was renamed in the same folder. Previous filename: "
      )+oldName+bk0511NoticeLanguage(". Neuer Dateiname: ",". Current filename: ")+newName+".";
    }
    if(document.documentElement.dataset.bkLocale === "de") return source;
    const translated=window.BibliothekarI18n?.t?.(source) || source;
    if(translated !== source) return translated;
    if(field==="title") {
      const titles={
        placement_conflict:"File assigned to the wrong location",
        filename_rename:"File renamed",
        archive_transfer_candidate:"Potential archive transfer detected",
        missing_file:"File missing from inventory",
        external_event_deleted:"Event folder deleted externally"
      };
      return titles[kind] || "File inventory notice";
    }
    const observed=String(details.observed_relative_path||row.relative_path||"");
    const expected=String(details.expected_relative_path||"");
    if(kind==="filename_rename"){
      return "A known file was renamed externally. Confirm whether to accept the filename or restore it."
        +(expected ? " Previous: "+expected+"." : "")
        +(observed ? " Current: "+observed+"." : "");
    }
    if(kind==="placement_conflict"){
      return "This file is in a location inconsistent with its event assignment."
        +(observed ? " Actual: "+observed+"." : "")
        +(expected ? " Expected: "+expected+"." : "");
    }
    if(kind==="archive_transfer_candidate")
      return "Camera files have been found in the archive. Verify the archive before completing this event.";
    return "An external file inventory change was detected.";
  }

  function bkNoticeRows(rows, required) {
    if (!rows.length) return "";
    const visible = rows.slice(0, 8);
    const items = visible.map(row => {
      const detail = bkEscapeNotice(bk0511NoticePresentation(row,"detail"));
      const archiveButton = (
        !required
        && row.kind === "archive_transfer_candidate"
        && row.details?.event_id
        && row.details?.job_id
      ) ? (
        '<button type="button" class="bk-positive-action" ' +
        'data-bk-archive-review="' +
        bkEscapeNotice(row.id) +
        '" data-bk-archive-job="' +
        bkEscapeNotice(row.details.job_id) +
        '" data-bk-archive-event="' +
        bkEscapeNotice(row.details.event_id) +
        '">Archiv prüfen</button>'
      ) : "";
      const inventoryDetails = row.kind === "archive_inventory_scan" && Array.isArray(row.details?.examples)
        ? '<details><summary>' + bk0511NoticeLanguage("Gefundene Pfade", "Paths found") + '</summary>'
          + '<ul style="overflow-wrap:anywhere">' + row.details.examples.map(example =>
            '<li>' + bkEscapeNotice(archiveScanText(...archiveScanKinds[example.kind])) + ' · <span data-bk-preserve-language>'
            + bkEscapeNotice(example.path + (example.observed_path ? " → " + example.observed_path : "")) + '</span></li>'
          ).join("") + '</ul>'
          + (row.details.event_id
            ? '<a href="/events?event=' + encodeURIComponent(row.details.event_id) + '">'
              + bk0511NoticeLanguage("Ereignis öffnen", "Open event") + '</a>' : '')
          + '</details>'
        : "";
      const renameButtons = required && row.kind === "filename_rename"
        ? (["shared_workspace","central_stock"].includes(row.root_kind)
          ? '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:9px">' +
            '<button type="button" class="bk-positive-action" data-bk-rename-accept="' +
               bkEscapeNotice(row.id) + '">' +
               bk0511NoticeLanguage("Umbenennung übernehmen","Accept rename") + '</button>' +
            '<button type="button" data-bk-rename-undo="' + bkEscapeNotice(row.id) + '">' +
               bk0511NoticeLanguage("Rückgängig machen","Undo rename") + '</button></div>'
          : '<p style="margin-top:8px;color:var(--bk-muted)">' +
            bk0511NoticeLanguage(
              "Archiv schreibgeschützt: bitte Dateinamen manuell korrigieren und Bestand erneut prüfen.",
              "Archive is read-only: correct the filename manually, then rescan."
            ) + '</p>')
        : "";
      return (
        '<div style="padding:10px 0;border-bottom:1px solid var(--bk-line)">' +
        '<strong style="display:block">' +
        bkEscapeNotice(bk0511NoticePresentation(row,"title")) +
        '</strong>' +
        '<span style="display:block;color:var(--bk-muted);font-size:.9rem;line-height:1.4;margin-top:3px">' +
        detail +
        '</span>' +
        (archiveButton
          ? '<div style="margin-top:8px">' + archiveButton + '</div>'
          : '') +
        renameButtons +
        inventoryDetails +
        '</div>'
      );
    }).join("");
    if (rows.length <= visible.length) return items;
    return (
      items +
      '<details style="margin-top:8px"><summary>' +
      (rows.length - visible.length) +
      bk0511NoticeLanguage(' weitere anzeigen',' more notices')+'</summary><div style="margin-top:6px">' +
      // Keep action controls available for every row, not only the first
      // eight. Nested chunks still terminate because each consumes 8 items.
      bkNoticeRows(rows.slice(visible.length), required) +
      '</div></details>'
    );
  }

  async function bkRenderExternalChanges({
    forceRequired = false
  } = {}) {
    if (!externalChangeDialog || bkExternalDismissInFlight) return;
    const generation = bkExternalNoticeGeneration;
    const state = await bkExternalState();
    if(bkExternalDismissInFlight || generation !== bkExternalNoticeGeneration) return;
    const requiredRows = state.required || [];
    const unseenRequired = state.unseen_required || [];
    const infoRows = state.unseen_informational || [];

    const showRequired = Boolean(
      requiredRows.length
      && (forceRequired || unseenRequired.length)
    );
    const showInfo = Boolean(infoRows.length);
    if (!showRequired && !showInfo) {
      if (externalChangeDialog.open) externalChangeDialog.close();
      return;
    }

    const displayedRequired = showRequired ? requiredRows : [];
    const displayedInfo = showInfo ? infoRows : [];
    const allRows = [...displayedRequired, ...displayedInfo];
    const combined = displayedRequired.length && displayedInfo.length;

    externalChangeTitle.textContent = combined
      ? bk0511NoticeLanguage("Dateibestand und Zuordnung prüfen","Review file inventory and assignments")
      : displayedRequired.length
        ? bk0511NoticeLanguage("Dateizuordnung prüfen","Review file assignments")
        : (
          displayedInfo.some(row => row.kind === "archive_transfer_candidate")
            ? bk0511NoticeLanguage("Änderung im Dateibestand erkannt","File inventory change detected")
            : bk0511NoticeLanguage("Dateibestand aktualisiert","File inventory updated")
        );
    externalChangeLead.textContent = combined
      ? bk0511NoticeLanguage("Bibliothekar hat gleichzeitig fachliche Zuordnungsabweichungen und weitere externe Bestandsänderungen erkannt.","Bibliothekar detected both assignment conflicts and other external inventory changes.")
      : displayedRequired.length
        ? (
          displayedRequired.every(row=>row.kind==="filename_rename")
            ? bk0511NoticeLanguage(
                "Datei umbenannt. Die Änderung bleibt als Aufgabe offen, bis du sie übernimmst oder rückgängig machst.",
                "File renamed. The change remains an open task until you accept or undo it."
              )
            : displayedRequired.length === 1
              ? bk0511NoticeLanguage("Eine Datei liegt an einem fachlich unpassenden Ort. Der physische IST-Zustand wurde erkannt; die Zuordnung bleibt als Aufgabe offen.","One file is in the wrong location. The actual location was detected; an assignment task remains open.")
              : bk0511NoticeLanguage(displayedRequired.length + " Dateien liegen an fachlich unpassenden Orten. Der physische IST-Zustand wurde erkannt; die Zuordnung bleibt als eine Aufgabe offen.",displayedRequired.length + " files are in the wrong locations. The actual state was detected; an assignment task remains open.")
        )
        : (
          displayedInfo.length === 1
            ? bk0511NoticeLanguage("Bibliothekar hat eine externe Änderung übernommen.","Bibliothekar accepted one external change.")
            : bk0511NoticeLanguage("Bibliothekar hat " + displayedInfo.length + " externe Änderungen übernommen.","Bibliothekar accepted " + displayedInfo.length + " external changes.")
        );

    externalChangeList.innerHTML = (
      displayedRequired.length
        ? (
          (combined ? '<div style="font-weight:800;margin:2px 0 4px">Zuordnung prüfen</div>' : '') +
          bkNoticeRows(displayedRequired, true)
        )
        : ""
    ) + (
      displayedInfo.length
        ? (
          (combined ? '<div style="font-weight:800;margin:14px 0 4px">Weitere Bestandsänderungen</div>' : '') +
          bkNoticeRows(displayedInfo, false)
        )
        : ""
    );

    // File renames stay unresolved until the user chooses one of these two
    // explicit actions. Neither the inventory scan nor acknowledgement adopts.
    for (const control of externalChangeList.querySelectorAll(
      "[data-bk-rename-accept], [data-bk-rename-undo]"
    )) {
      control.addEventListener("click", async event => {
        const button = event.currentTarget;
        const accept = button.hasAttribute("data-bk-rename-accept");
        const noticeId = button.getAttribute(
          accept ? "data-bk-rename-accept" : "data-bk-rename-undo"
        );
        button.disabled = true;
        try {
          const endpoint = accept ? "accept-rename" : "repair";
          const response = await fetch(
            "/api/external-change-notices/" + encodeURIComponent(noticeId) + "/" + endpoint,
            {method:"POST"}
          );
          const data = await response.json().catch(() => ({}));
          if (!response.ok) throw new Error(data.detail || "Dateiumbenennung konnte nicht geprüft werden.");
          await refreshTasks();
          await bkRenderExternalChanges({forceRequired:true});
        } catch (error) {
          button.disabled = false;
          externalChangeLead.textContent = String(error.message || error);
        }
      });
    }

    const forcedRepair = displayedRequired.some(
      row => Boolean(row.details?.force_repair) && row.kind !== "filename_rename"
    );
    const onlyRenames=displayedRequired.length>0 && !displayedInfo.length
      && displayedRequired.every(row=>row.kind==="filename_rename");
    const closeRename=document.getElementById("bk-external-rename-close");
    if(closeRename) closeRename.hidden=!onlyRenames;

    if (displayedRequired.length) {
      const repairable = displayedRequired.some(row => row.repairable);
      externalChangeActions.innerHTML = onlyRenames ? "" : (
        (repairable
          ? '<button type="button" class="bk-positive-action" id="bk-external-repair-all">Änderungen rückgängig machen</button>'
          : '') +
        (!forcedRepair
          ? '<button type="button" id="bk-external-ignore">Ignorieren</button>'
          : '')
      );

      document.getElementById("bk-external-repair-all")?.addEventListener(
        "click",
        async event => {
          const repairButton = event.currentTarget;
          repairButton.disabled = true;
          repairButton.classList.add("bk-busy");
          repairButton.setAttribute("aria-busy", "true");
          try {
            const response = await fetch(
              "/api/external-change-notices/repair-all",
              {method: "POST"}
            );
            const data = await response.json().catch(() => ({}));
            if (!response.ok) {
              throw new Error(
                data.detail || "Die Änderungen konnten nicht vollständig zurückgesetzt werden."
              );
            }
            const failed = Array.isArray(data.skipped) ? data.skipped : [];
            if (failed.length) {
              const rootLabel = kind => kind === "central_stock"
                ? "SD-Kartensicherungen"
                : kind === "shared_workspace"
                  ? "Arbeitsbereich"
                  : "Archiv";
              externalChangeLead.textContent =
                "Automatisches Rückgängigmachen fehlgeschlagen. Die Aufgabe bleibt offen.";
              const failureHtml = failed.map(item => {
                const expected = [rootLabel(item.expected_root_kind), item.expected_relative_path]
                  .filter(Boolean).join(" / ");
                return '<div style="padding:11px;border:1px solid var(--bk-danger);border-radius:11px;margin-bottom:9px">' +
                  '<strong style="display:block;color:var(--bk-danger)">Nicht automatisch zurückgesetzt</strong>' +
                  '<span style="display:block;margin-top:5px">' + bkEscapeNotice(item.reason || "Unbekannter Fehler") + '</span>' +
                  (expected
                    ? '<span style="display:block;color:var(--bk-muted);margin-top:5px">Erwarteter Sollort: <code>' + bkEscapeNotice(expected) + '</code></span>'
                    : '') +
                  '<span style="display:block;color:var(--bk-muted);margin-top:5px">Du kannst die Datei notfalls selbst an den Sollort zurücklegen und danach erneut prüfen.</span>' +
                  '</div>';
              }).join("");
              externalChangeList.insertAdjacentHTML("afterbegin", failureHtml);
              repairButton.textContent = "Erneut prüfen";
              repairButton.disabled = false;
              await refreshTasks();
              return;
            }
            if (displayedInfo.length) {
              await bkAcknowledgeNotices(displayedInfo.map(row => row.id));
            }
            externalChangeDialog.close();
            await refreshTasks();
          } catch (error) {
            externalChangeLead.textContent =
              "Automatisches Rückgängigmachen fehlgeschlagen. Die Aufgabe bleibt offen.";
            externalChangeList.insertAdjacentHTML(
              "afterbegin",
              '<div style="padding:11px;border:1px solid var(--bk-danger);border-radius:11px;margin-bottom:9px">' +
              '<strong style="display:block;color:var(--bk-danger)">Reparatur fehlgeschlagen</strong>' +
              '<span style="display:block;margin-top:5px">' + bkEscapeNotice(error.message) + '</span>' +
              '<span style="display:block;color:var(--bk-muted);margin-top:5px">Bitte den angezeigten Sollort prüfen, die Datei bei Bedarf manuell zurücklegen und danach erneut prüfen.</span>' +
              '</div>'
            );
            repairButton.textContent = "Erneut prüfen";
            repairButton.disabled = false;
          } finally {
            repairButton.classList.remove("bk-busy");
            repairButton.removeAttribute("aria-busy");
          }
        }
      );

      (document.getElementById("bk-external-ignore") || (onlyRenames ? closeRename : null))?.addEventListener(
        "click",
        async event => {
          // currentTarget is cleared by DOM after the first await. Capture
          // it synchronously to prevent a silent TypeError on Confirm.
          const dismissButton = event.currentTarget;
          const renameOnly = displayedRequired.length > 0 &&
            displayedRequired.every(row => row.kind === "filename_rename");
          const ok = await window.BibliothekarI18n.confirmAsync(
            renameOnly
              ? bk0511NoticeLanguage(
                "Dialog schließen? Die Dateiumbenennung bleibt unter Aufgaben offen und kann später übernommen oder rückgängig gemacht werden.",
                "Dismiss this dialog? The rename stays in Tasks and can still be accepted or undone later."
              )
              : bk0511NoticeLanguage(
                "Die physische Ablage bleibt vorerst bestehen. Die Aufgabe bleibt bis zur Korrektur offen. Wirklich ignorieren?",
                "Keep the current file location for now? The task remains open until the problem is corrected. Dismiss?"
              )
          );
          if (!ok) return;
          dismissButton.disabled = true;
          bkExternalDismissInFlight = true;
          ++bkExternalNoticeGeneration;
          // Immediate visible response after the user's Confirm. A rejected
          // acknowledgement restores the dialog, never silently loses tasks.
          externalChangeDialog.close();
          try {
            const after = await bkAcknowledgeNotices(allRows.map(row => row.id));
            const remainingUnseen = new Set((after.unseen_required||[]).map(row=>String(row.id)));
            if(allRows.some(row=>remainingUnseen.has(String(row.id)))){
              throw new Error(bk0511NoticeLanguage(
                "Der Hinweis konnte nicht dauerhaft bestätigt werden.",
                "The notice could not be acknowledged persistently."
              ));
            }
            // A task deeplink must not force the same acknowledged modal
            // open again after a page reload. The task itself is preserved.
            const url = new URL(window.location.href);
            if(url.searchParams.get("task")==="placement-conflicts"){
              url.searchParams.delete("task");
              history.replaceState(null,"",url.pathname+(url.search||"")+url.hash);
            }
            await refreshTasks();
          } catch (error) {
            dismissButton.disabled = false;
            alert(error.message);
            if(!externalChangeDialog.open) externalChangeDialog.showModal();
          } finally {
            bkExternalDismissInFlight = false;
          }
        }
      );
    } else {
      externalChangeActions.innerHTML =
        '<button type="button" class="bk-positive-action" id="bk-external-info-close">Hinweis schließen</button>';
      document.getElementById("bk-external-info-close")?.addEventListener(
        "click",
        async event => {
          event.currentTarget.disabled = true;
          try {
            await bkAcknowledgeNotices(displayedInfo.map(row => row.id));
            externalChangeDialog.close();
          } catch (error) {
            event.currentTarget.disabled = false;
            alert(error.message);
          }
        }
      );
    }

    externalChangeList.querySelectorAll(
      "[data-bk-archive-review]"
    ).forEach(button => {
      button.addEventListener("click", async () => {
        button.disabled = true;
        try {
          await bkAcknowledgeNotices(allRows.map(row => row.id));
        } catch (_) {}
        const job = button.dataset.bkArchiveJob || "";
        const eventId = button.dataset.bkArchiveEvent || "";
        const target = bkLibraryHref(
          "/transfer?verify_job=" +
          encodeURIComponent(job) +
          "&verify_event=" +
          encodeURIComponent(eventId)
        );
        window.location.assign(target);
      });
    });

    externalChangeDialog.addEventListener(
      "cancel",
      event => event.preventDefault(),
      {once: true}
    );
    if (!externalChangeDialog.open) externalChangeDialog.showModal();
  }

  const externalTaskRequested = (
    new URLSearchParams(location.search).get("task")
    === "placement-conflicts"
  );
  bkRenderExternalChanges({
    forceRequired: externalTaskRequested
  }).catch(() => {});

  window.bkForceExternalChangeCheck = () => bkRenderExternalChanges({forceRequired:true});

  // Der eigentliche Dateisystemscan läuft seitenbezogen (z. B. beim Laden
  // des Arbeitsbestands). Deshalb wird der Hinweiszustand kurz danach noch
  // einmal beobachtet: ein beim selben Reload neu erkannter Ordnerverlust
  // oder Zuordnungskonflikt erscheint ohne einen zweiten Browser-Reload.
  setInterval(() => {
    if (!externalChangeDialog?.open) {
      bkRenderExternalChanges().catch(() => {});
    }
  }, 2500);

  function syncShellStickyHeight() {
    const shell=document.querySelector(".bk-shell");
    if(!shell)return;
    const standalone=root.dataset.bkDisplayMode === "standalone";
    const compactPwa=standalone && Boolean(window.matchMedia?.("(max-width: 820px)")?.matches);
    const bridge=standalone
      ? 0
      : (parseFloat(getComputedStyle(shell).getPropertyValue("--bk-page-bridge-height"))||0);
    // Die PWA hat keinen sichtbaren Markenkopf mehr. Auch die Sticky-
    // Höhenvariable muss null sein, sonst bleiben unsichtbare Abstände.
    const shellHeight=compactPwa ? 0 : Math.ceil(shell.getBoundingClientRect().height + bridge);
    root.style.setProperty("--bk-shell-sticky-height", shellHeight + "px");

    const subnav=document.querySelector(".bk-workspace-subnav");
    const subnavHeight=subnav
      ? Math.ceil(subnav.getBoundingClientRect().height)
      : 0;
    root.style.setProperty(
      "--bk-secondary-sticky-bottom",
      (shellHeight + subnavHeight) + "px"
    );
  }
  syncShellStickyHeight();
  window.addEventListener("resize", syncShellStickyHeight);
  if(typeof ResizeObserver==="function"){
    const stickyObserver=new ResizeObserver(()=>syncShellStickyHeight());
    const shell=document.querySelector(".bk-shell");
    const subnav=document.querySelector(".bk-workspace-subnav");
    if(shell)stickyObserver.observe(shell);
    if(subnav)stickyObserver.observe(subnav);
  }
  if(document.fonts?.ready)document.fonts.ready.then(syncShellStickyHeight).catch(()=>{});

  // Der gehoverte Reiter wird beim Pressen nicht mehr auf seine Ruhelage entlassen.
  // Touch: 0 -> -8px; Maus: Hover -3px -> Klick -8px.
  // 0.55.1: iPhone's bottom dock activates when touched, before page loading.
  let bkDockNavigationStarted = false;
  const bkDockLinks = [...document.querySelectorAll(".bk-pwa-dock a.bk-pwa-nav-item[data-area]")];
  const bkDockCurrentArea = document.body?.dataset.bkArea || "";
  const bkDockPwa = () => root.dataset.bkDisplayMode === "standalone";
  function bkDockReset() {
    bkDockLinks.forEach(item => {
      item.classList.remove("is-navigating");
      item.classList.toggle("active", item.dataset.area === bkDockCurrentArea);
    });
  }
  function bkDockActivate(link) {
    if (!bkDockPwa() || link.dataset.area === bkDockCurrentArea || bkDockNavigationStarted) return;
    bkDockLinks.forEach(item => {
      item.classList.toggle("active", item === link);
      item.classList.toggle("is-navigating", item === link);
    });
  }
  bkDockLinks.forEach(link => {
    link.addEventListener("pointerdown", event => {
      if (event.button!==0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      bkDockActivate(link);
    }, {passive:true});
    let start=null;
    link.addEventListener("touchstart", event => {
      if (event.touches.length!==1) return;
      start={x:event.touches[0].clientX,y:event.touches[0].clientY};
      bkDockActivate(link);
    }, {passive:true});
    link.addEventListener("touchmove", event => {
      if (!start || event.touches.length!==1) return;
      const t=event.touches[0];
      if (Math.hypot(t.clientX-start.x,t.clientY-start.y)>12) {
        start=null;
        if (!bkDockNavigationStarted) bkDockReset();
      }
    }, {passive:true});
    link.addEventListener("touchcancel",()=>{start=null;if(!bkDockNavigationStarted)bkDockReset();},{passive:true});
    link.addEventListener("pointercancel",()=>{if(!bkDockNavigationStarted)bkDockReset();});
    link.addEventListener("click",event=>{
      if (!bkDockPwa() || event.defaultPrevented || event.button!==0
          || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if(link.dataset.area===bkDockCurrentArea){event.preventDefault();bkDockReset();return;}
      event.preventDefault();
      if(bkDockNavigationStarted)return;
      const href=link.href;
      if(!href){bkDockReset();return;}
      bkDockActivate(link);
      bkDockNavigationStarted=true;
      root.dataset.bkNavLoading="true";
      try{sessionStorage.setItem("bk-tab-navigation-0451",JSON.stringify({
        href,area:link.dataset.area,at:Date.now()
      }));}catch(_){}
      // One frame to paint the highlighted dock; no fetch or timeout gate.
      requestAnimationFrame(()=>window.location.assign(href));
    });
  });
  window.addEventListener("pageshow",event=>{
    if(!event.persisted)return;
    bkDockNavigationStarted=false;
    bkDockReset();
  });

  let bkTabNavigationStarted = false;
  const bkTabReducedMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".bk-tab").forEach(tab => {
    let pressReset = null;
    const cancelPress = () => {
      if (pressReset) window.clearTimeout(pressReset);
      pressReset = null;
      if (!tab.classList.contains("is-navigating")) tab.classList.remove("bk-tab-pressing");
    };
    tab.addEventListener("pointerdown", event => {
      if (tab.classList.contains("active") || event.button !== 0 || bkTabReducedMotion()
          || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      tab.classList.add("bk-tab-pressing");
      if (pressReset) window.clearTimeout(pressReset);
    });
    tab.addEventListener("pointerup", () => {
      // Klick wird unmittelbar nach pointerup ausgelöst; danach erst zurücksetzen.
      if (pressReset) window.clearTimeout(pressReset);
      pressReset = window.setTimeout(cancelPress, 450);
    });
    tab.addEventListener("pointercancel", cancelPress);
    tab.addEventListener("dragstart", cancelPress);
    tab.addEventListener("click", event => {
      if (
        tab.classList.contains("active") || bkTabNavigationStarted
        || event.defaultPrevented || event.button !== 0
        || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey
      ) return;
      const href = tab.href;
      if (!href) return;
      event.preventDefault();
      bkTabNavigationStarted = true;
      const pwa = root.dataset.bkDisplayMode === "standalone";
      if (pwa) root.dataset.bkNavLoading = "true";
      tab.classList.add("is-navigating", "bk-tab-pressing");
      try {
        sessionStorage.setItem("bk-tab-navigation-0451", JSON.stringify({
          href, area: tab.dataset.area, at: Date.now()
        }));
      } catch (_) {}
      // Do not hold back page navigation for animation: iPhone PWA must respond instantly.
      // Yield one visible animation frame for the loading indicator, then navigate.
      // No network fetch or page-readiness gate is introduced here.
      if (pwa) {
        requestAnimationFrame(() => requestAnimationFrame(() => window.location.assign(href)));
      } else {
        // Desktop retains its classic hover/press/arrival transitions, with no overlay.
        window.location.assign(href);
      }
    });
  });

  // Der Zielreiter startet hoch und fährt erst nach dem ersten Paint auf seine
  // reguläre aktive Position. Das verhindert einen zweiten Hoch-Runter-Hub.
  if (root.dataset.bkNavArriving) {
    const area = root.dataset.bkNavArriving;
    const target = document.querySelector('.bk-tab.active[data-area="' + area + '"]');
    if (!target || bkTabReducedMotion()) {
      delete root.dataset.bkNavArriving;
    } else {
      requestAnimationFrame(() => requestAnimationFrame(() => {
        delete root.dataset.bkNavArriving;
      }));
    }
  }
  window.addEventListener("pageshow", event => {
    if (!event.persisted) return;
    bkTabNavigationStarted = false;
    document.querySelectorAll(".bk-tab").forEach(tab => {
      tab.classList.remove("is-navigating", "bk-tab-pressing");
    });
    delete root.dataset.bkNavArriving;
    delete root.dataset.bkNavLoading;
    try { sessionStorage.removeItem("bk-tab-navigation-0451"); } catch (_) {}
  });

})();
"""


def _shell_markup(active_area: str, subarea: str | None) -> str:
    active = active_area if active_area in {"import", "workspace", "archive", "assistant", "metadata", "trash"} else "import"
    heading_map = {
        ("import", None): (
            "Import & Prüfung",
            "Quellen einlesen, sicher prüfen und für den Arbeitsbereich vorbereiten.",
        ),
        ("workspace", "captures"): (
            "Medien",
            "Freie Aufnahmen ordnen und Ereignisse aus dem Arbeitsbestand bilden.",
        ),
        ("workspace", "events"): (
            "Ereignisse",
            "Geplante, angewendete und archivierte Ereignisse verwalten.",
        ),
        ("archive", None): (
            "Archiv",
            "Archivierung prüfen, abschließen und spätere Änderungen nachvollziehen.",
        ),
        ("trash", None): (
            "Papierkorb",
            "Manuell ausgesonderte Dateien und Ordner im gemeinsamen Kamera-Arbeitsbereich.",
        ),
        ("assistant", None): (
            "Bibliothekar Assistent",
            "Bibliothekar fragen, Vorschläge erhalten und später Aktionen nachvollziehbar auslösen.",
        ),
        ("metadata", None): (
            "Metadatenkorrektion",
            "Metadaten aus externen Quellen prüfen und später gezielt ergänzen oder korrigieren.",
        ),
    }
    heading_title, heading_subtitle = heading_map.get(
        (active, subarea),
        heading_map.get((active, None), ("Bibliothekar", "")),
    )
    def tab(area: str, href: str, label: str, mobile_label: str) -> str:
        klass = "bk-tab active" if area == active else "bk-tab"
        return (
            f'<a class="{klass}" data-area="{area}" href="{href}">'
            f'<span class="bk-tab-label">{escape(label)}</span>'
            f'<span class="bk-tab-mobile-label">{escape(mobile_label)}</span>'
            f'</a>'
        )

    subnav = ""
    if active == "metadata":
        metadata_area = subarea or "library"
        subnav = f"""
<div class="bk-workspace-subnav bk-metadata-subnav" data-bk-metadata-area="{escape(metadata_area)}" aria-label="Metadatenkorrektur">
  <div class="bk-workspace-links">
    <a href="/metadata-correction?area=library" class="{'active' if metadata_area == 'library' else ''}">Bibliothek</a>
    <a href="/metadata-correction?area=general" class="{'active' if metadata_area == 'general' else ''}">Allgemein</a>
    <a href="/metadata-correction?area=multiple" class="{'active' if metadata_area == 'multiple' else ''}">Mehrfachkorrektur</a>
  </div>
</div>
"""

    if active == "workspace":
        dock_slot = (
            '<div id="bk-workspace-dock" class="bk-workspace-dock"></div>'
            if subarea == "captures"
            else ""
        )
        subnav = f"""
<div class="bk-workspace-subnav" data-bk-workspace-subarea="{escape(subarea or 'root')}" aria-label="Arbeitsbereich">
  <div class="bk-workspace-links">
    <a href="/workspace" class="{'active' if subarea == 'captures' else ''}">Medien</a>
    <a href="/events" class="{'active' if subarea == 'events' else ''}">Ereignisse</a>
  </div>
  {dock_slot}
</div>
"""

    compact_help_areas = {"import", "workspace", "archive", "metadata", "trash"}
    heading_title_markup = (
        f'<h1 class="bk-title-help" tabindex="0" role="button" aria-expanded="false" '
        f'data-bk-title-help data-help="{escape(heading_subtitle)}">{escape(heading_title)}</h1>'
        if active in compact_help_areas
        else f"<h1>{escape(heading_title)}</h1>"
    )
    heading_subtitle_markup = "" if active in compact_help_areas else f"<p>{escape(heading_subtitle)}</p>"

    if active == "workspace" and subarea == "captures":
        heading = f"""
<section class="bk-page-heading bk-capture-heading">
  <div class="bk-capture-heading-copy">
    <div class="bk-page-title-row">{heading_title_markup}</div>
    {heading_subtitle_markup}
  </div>
  <div id="bk-capture-summary-slot" class="bk-capture-summary-slot"></div>
</section>
"""
    else:
        heading = f"""
<section class="bk-page-heading">
  <div class="bk-page-title-row">{heading_title_markup}</div>
  {heading_subtitle_markup}
</section>
"""

    if subarea == "adoption":
        heading = ""  # The full-page workflow provides its own step heading.

    return f"""
<header class="bk-shell">
  <a class="bk-brand bk-brand-new" href="/" aria-label="Bibliothekar Startseite">
    <span class="bk-brand-art">
      <img class="bk-brand-image"
           src="/assets/bibliothekar-logo-v3.svg?v=0.56.2"
           width="165" height="45" alt="Bibliothekar"
           decoding="async" draggable="false">
      <span id="bk-current-library-name" class="bk-brand-library">{escape((get_current_library().display_name if get_current_library() else "Hauptbibliothek"))}</span>
    </span>
  </a>

  <nav class="bk-tabs bk-tabs-active-{active}" aria-label="Hauptbereiche">
    {tab('import', '/', 'Import & Prüfung', 'Import')}
    {tab('workspace', '/workspace', 'Arbeitsbereich', 'Arbeitsbereich')}
    {tab('archive', '/transfer', 'Archiv', 'Archiv')}
  </nav>

  <div class="bk-shell-actions">
    <button id="bk-task-button" class="bk-shell-button bk-task-button" type="button">
      <span class="bk-task-dot">✓</span>
      <span class="bk-task-label">Aufgaben</span>
      <span id="bk-task-count" class="bk-task-count" data-bk-task-count>0</span>
    </button>
    <button id="bk-menu-button" class="bk-shell-button bk-menu-button" type="button" aria-label="Menü">☰</button>

    <div id="bk-task-panel" class="bk-task-panel" hidden></div>

    <div id="bk-menu" class="bk-menu" hidden>
      <button type="button" data-bk-open-settings>
        <span class="bk-menu-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.1-1l2-1.6-2-3.4-2.4 1a8 8 0 0 0-1.7-1L14.5 3h-5L9.2 6a8 8 0 0 0-1.7 1L5 6 3 9.4 5.1 11a7 7 0 0 0 0 2L3 14.6 5 18l2.5-1a8 8 0 0 0 1.7 1l.3 3h5l.3-3a8 8 0 0 0 1.7-1l2.5 1 2-3.4-2.1-1.6a7 7 0 0 0 .1-1z"/></svg></span>
        <span>Einstellungen</span>
      </button>
      <button type="button" data-bk-open-library>
        <span class="bk-menu-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 4h14v16H5z"/><path d="M8 8h8M8 12h8M8 16h5"/></svg></span>
        <span>Bibliothek wechseln</span>
      </button>
      <a href="/trash">
        <span class="bk-menu-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 7h16M9 7V4h6v3M7 7l1 13h8l1-13M10 10v7M14 10v7"/></svg></span>
        <span>Papierkorb</span>
      </a>
      <a href="/metadata-correction">
        <span class="bk-menu-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 5h16v14H4z"/><path d="M8 9h8M8 13h5M16.5 13.5l2 2M18.5 13.5l-2 2"/></svg></span>
        <span>Metadatenkorrektion</span>
      </a>
      <div class="bk-menu-separator"></div>
      <button type="button" data-bk-open-about>
        <span class="bk-menu-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 10v6M12 7h.01"/></svg></span>
        <span>Über Bibliothekar</span>
      </button>
    </div>
  </div>
</header>

<nav class="bk-pwa-dock" aria-label="Web-App-Navigation">
  <a class="bk-pwa-nav-item{' active' if active == 'import' else ''}" data-area="import" href="/">
    <span class="bk-pwa-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M4 14.5h16M7.5 17h.01M11 17h.01M7 9h10"/></svg></span>
    <span class="bk-pwa-label">Import</span>
  </a>
  <a class="bk-pwa-nav-item{' active' if active == 'workspace' else ''}" data-area="workspace" href="/workspace">
    <span class="bk-pwa-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M3 7h7l2 2h9v10H3z"/><path d="M3 7V5h7l2 2"/></svg></span>
    <span class="bk-pwa-label">Arbeitsbereich</span>
  </a>
  <a class="bk-pwa-nav-item{' active' if active == 'archive' else ''}" data-area="archive" href="/transfer">
    <span class="bk-pwa-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 8h14v11H5z"/><path d="M8 8V5h8v3M9 12h6"/></svg></span>
    <span class="bk-pwa-label">Archiv</span>
  </a>
  <button id="bk-pwa-task-button" class="bk-pwa-nav-item bk-pwa-task-toggle" type="button" aria-label="Aufgaben öffnen">
    <span class="bk-pwa-label">Aufgaben</span>
    <span class="bk-pwa-task-count" data-bk-task-count>0</span>
  </button>
  <button id="bk-pwa-menu-button" class="bk-pwa-nav-item bk-pwa-menu-toggle" type="button" aria-label="Menü öffnen">
    <span class="bk-pwa-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 7h14M5 12h14M5 17h14"/></svg></span>
    <span class="bk-pwa-label">Menü</span>
  </button>
</nav>

{subnav}
{heading}

<dialog id="bk-external-change-dialog" class="bk-dialog">
  <div class="bk-dialog-body" style="max-width:720px">
    <div class="bk-dialog-head">
      <div>
        <h2 id="bk-external-change-title">Dateibestand</h2>
        <div id="bk-external-change-lead" style="color:var(--bk-muted);margin-top:5px;line-height:1.45"></div>
      </div>
      <button type="button" id="bk-external-rename-close" hidden aria-label="Close notice"
        title="Close notice" style="align-self:flex-start;min-width:30px;min-height:30px">×</button>
    </div>
    <div id="bk-external-change-list" style="margin-top:12px;max-height:min(52vh,520px);overflow:auto"></div>
    <div id="bk-external-change-actions" style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px"></div>
  </div>
</dialog>

<dialog id="bk-settings-dialog" class="bk-dialog">
  <div class="bk-dialog-body">
    <div class="bk-dialog-head">
      <div><h2>Einstellungen</h2><div style="color:var(--bk-muted);margin-top:5px">Darstellung, Sprache, Ordner, Speicherpfade und Bibliotheken</div></div>
      <button class="bk-dialog-close" type="button" data-bk-dialog-close aria-label="Schließen">×</button>
    </div>
    <div class="bk-settings-tabs" role="tablist" aria-label="Einstellungsbereiche">
      <button type="button" class="active" data-bk-settings-area="appearance">Erscheinungsbild</button>
      <button type="button" data-bk-settings-area="general">Allgemein</button>
      <button type="button" data-bk-settings-area="folders">Ereignisordner</button>
      <button type="button" data-bk-settings-area="paths">Pfade</button>
      <button type="button" data-bk-settings-area="libraries">Bibliotheken</button>
    </div>

    <div class="bk-settings-panel" data-bk-settings-panel="appearance">
      <section class="bk-settings-group">
        <strong>Erscheinungsbild</strong>
        <div class="bk-choice-row">
          <button type="button" data-bk-theme-choice="light">Hell</button>
          <button type="button" data-bk-theme-choice="dark">Dunkel</button>
          <button type="button" data-bk-theme-choice="system">System</button>
        </div>
      </section>
    </div>

    <div class="bk-settings-panel" data-bk-settings-panel="general" hidden>
      <section class="bk-settings-group">
        <strong>Sprache</strong>
        <div class="bk-choice-row">
          <button type="button" data-bk-language-choice="de" aria-pressed="false">Deutsch</button>
          <button type="button" class="active" data-bk-language-choice="en" aria-pressed="true">English</button>
        </div>
        <div class="bk-language-note">Die Sprache betrifft die Oberfläche. Vorhandene Ordnernamen, Benutzereingaben und Dateipfade bleiben unverändert.</div>
      </section>
      <section class="bk-settings-group">
        <strong>Archivbestand</strong>
        <div class="bk-library-actions" style="margin-top:12px">
          <button id="bk-archive-scan-start" type="button">Archiv neu scannen</button>
        </div>
        <p id="bk-archive-scan-last" class="bk-language-note" data-bk-preserve-language></p>
        <p id="bk-archive-scan-state" class="bk-language-note" role="status" data-bk-preserve-language></p>
        <div class="bk-library-actions">
          <progress id="bk-archive-scan-progress" max="100" aria-label="Fortschritt des Archivscans" hidden></progress>
          <button id="bk-archive-scan-cancel" type="button" data-bk-preserve-language hidden>Scan abbrechen</button>
        </div>
        <p id="bk-archive-scan-result" class="bk-language-note" data-bk-preserve-language></p>
      </section>
      <section class="bk-settings-group">
        <strong>Sitzung</strong>
        <div class="bk-library-actions" style="margin-top:12px">
          <button id="bk-sign-out" type="button">Abmelden</button>
        </div>
      </section>
    </div>

    <div class="bk-settings-panel" data-bk-settings-panel="folders" hidden>
      {EVENT_PREFERENCES_MARKUP}
    </div>

    <div class="bk-settings-panel" data-bk-settings-panel="paths" hidden>
      <section class="bk-settings-group" id="bk-storage-path-settings">
        <div><strong>Verwaltete Pfade · nur zur Information</strong><div style="color:var(--bk-muted);margin-top:4px">Ordner innerhalb des gemeinsamen Kamera-Arbeitsbereichs</div></div>
        <div class="bk-library-meta" style="margin-top:10px">
          <span>Workspace-Mount: <code id="bk-storage-workspace-root">/workspace</code></span>
          <span>TrueNAS stellt nur diesen RW-Stamm bereit. Bibliothekar verwaltet die folgenden Unterordner.</span>
        </div>
        <div class="bk-library-meta" style="margin-top:10px">
          <span id="bk-storage-backup-preview"></span>
          <span id="bk-storage-workspaces-preview"></span>
          <span id="bk-storage-metadata-preview"></span>
          <span id="bk-storage-trash-preview"></span>
        </div>
        <p style="margin-top:24px">Verwaltungsordnernamen sind fest vorgegeben. Neue Installationen verwenden englische Namen. Bestehende Ordner und gespeicherte Pfade bleiben unverändert.</p>
        <p><code>SD Card Backups</code> · <code>Library Workspaces</code> · <code>Metadata Correction</code> · <code>Trash</code></p>
        <div id="bk-storage-status" class="bk-library-status"></div>
      </section>
    </div>

    <div class="bk-settings-panel" data-bk-settings-panel="libraries" hidden>
      <section class="bk-settings-group" id="bk-library-settings">
        <div><strong>Bibliotheken</strong><div style="color:var(--bk-muted);margin-top:4px">Anzeigenamen, Arbeitsbereiche und einzeln gemountete Archive verwalten</div></div>
        <div id="bk-library-management-list" class="bk-library-list"></div>

        <details class="bk-library-add-card">
          <summary>Bibliothek hinzufügen</summary>
          <div class="bk-library-form">
            <div style="color:var(--bk-muted);font-size:.88rem;line-height:1.45">Standardmäßig legt Bibliothekar den Arbeitsbereich unter dem konfigurierten Stamm „Bibliotheks-Arbeitsbereiche“ an. Nur für einen externen Arbeitsbereich ist ein zusätzlicher RW-Host-Path in TrueNAS nötig. Das Archiv wird aus Sicherheitsgründen pro Bibliothek separat als Read Only Host Path eingebunden.</div>
            <label><span>Anzeigename</span><input id="bk-new-library-name" placeholder="z. B. Business"></label>
            <label><span>Arbeitsbereich · optional</span><input id="bk-new-library-work" placeholder="Leer = automatisch im gemeinsamen Workspace"></label>
            <label><span>Archiv · eigener RO-Mount</span><input id="bk-new-library-archive" placeholder="/libraries/business/archive"></label>
            <div class="bk-library-actions">
              <button id="bk-new-library-check" type="button">Prüfen</button>
              <button id="bk-new-library-create" type="button" class="bk-positive-action" disabled>Bibliothek hinzufügen</button>
            </div>
            <div id="bk-new-library-status" class="bk-library-status"></div>
          </div>
        </details>
      </section>
    </div>
  </div>
</dialog>

<dialog id="bk-library-dialog" class="bk-dialog">
  <div class="bk-dialog-body">
    <div class="bk-dialog-head">
      <div><h2>Bibliothek wechseln</h2><div style="color:var(--bk-muted);margin-top:5px">Jeder Tab kann unabhängig in einer anderen Bibliothek arbeiten.</div></div>
      <button class="bk-dialog-close" type="button" data-bk-dialog-close aria-label="Schließen">×</button>
    </div>
    <div id="bk-library-switch-list" class="bk-library-switch-list">
      <div style="color:var(--bk-muted)">Bibliotheken werden geladen …</div>
    </div>
  </div>
</dialog>

<dialog id="bk-about-dialog" class="bk-dialog">
  <div class="bk-dialog-body">
    <div class="bk-dialog-head">
      <div class="bk-about-title">
        <h2 class="bk-about-logo-heading"><img src="/assets/bibliothekar-logo-v3.svg?v=0.56.2" alt="Bibliothekar" width="190" height="52" decoding="async"></h2>
        <div class="bk-about-tagline">Sichern · Ordnen · Bewahren</div>
      </div>
      <button class="bk-dialog-close" type="button" data-bk-dialog-close aria-label="Schließen">×</button>
    </div>
    <p style="line-height:1.55">Bibliothekar organisiert Kameraimporte sicher vom ersten Einlesen bis in die dauerhafte Kamerabibliothek.</p>
    <p style="color:var(--bk-muted)">Version <span data-bk-version>{escape(__version__)}</span></p>
  </div>
</dialog>


"""


BIBLIOTHEKAR_0441_CSS = r"""
/* 0.44.4: neutraler Papierkorb ohne Eingriff in den eingefrorenen App-Stil. */
body[data-bk-area="trash"] {
  --bk-area-accent: #7c8790;
  --bk-page-bg: #f1f2ef;
}
html[data-bk-theme="dark"] body[data-bk-area="trash"] {
  --bk-page-bg: #0f1418;
}
.bk-tabs-active-trash .bk-tab[data-area="workspace"],
.bk-tabs-active-trash .bk-tab[data-area="archive"] {
  --bk-tab-edge-gradient:
    linear-gradient(
      to right,
      var(--bk-stack-blend) 0,
      transparent calc(var(--bk-tab-overlap) + var(--bk-edge-gradient-width)),
      transparent 100%
    );
}
body[data-bk-area="trash"] main {
  min-height: 0 !important;
}
"""


BIBLIOTHEKAR_0443_CSS = r"""
/* Bibliotheksübergreifend sichtbarer Status persistenter Verwerfaufträge. */
#bk-background-cancel-notice {
  position:fixed;right:18px;top:74px;z-index:1250;
  box-sizing:border-box;max-width:min(440px,calc(100vw - 32px));
  border:1px solid var(--bk-line);border-radius:12px;
  background:var(--bk-surface);color:var(--bk-ink);
  box-shadow:0 7px 24px rgba(0,0,0,.17);
  padding:12px 15px;display:flex;gap:11px;align-items:center;
  font-size:.89rem;line-height:1.4;
}
#bk-background-cancel-notice[hidden]{display:none!important}
#bk-background-cancel-notice[data-status="failed"]{border-color:var(--bk-danger)}
#bk-background-cancel-notice .bk-cancel-retry{margin-left:auto;padding:6px 10px;font-size:.8rem;white-space:nowrap}
#bk-background-cancel-notice .bk-cancel-spinner{
  width:17px;height:17px;flex:0 0 17px;
  border:2px solid var(--bk-blue);border-right-color:transparent;
  border-radius:50%;animation:bk-cancel-spin .75s linear infinite;
}
@keyframes bk-cancel-spin{to{transform:rotate(360deg)}}
@media(max-width:700px){
  #bk-background-cancel-notice{top:75px;left:12px;right:12px;max-width:none}
}
"""

BIBLIOTHEKAR_0443_JS = r"""
(function(){
  const box=document.createElement("div");
  box.id="bk-background-cancel-notice";
  box.hidden=true;
  box.setAttribute("role","status");
  box.setAttribute("aria-live","polite");
  box.innerHTML='<span class="bk-cancel-spinner" aria-hidden="true"></span><span class="bk-cancel-message"></span><button class="bk-cancel-retry" type="button" hidden>Erneut versuchen</button>';
  document.body.appendChild(box);
  const message=box.querySelector(".bk-cancel-message");
  const retry=box.querySelector(".bk-cancel-retry");
  let inFlight=false;
  let lastOperation="";
  async function refresh(){
    if(inFlight || document.hidden) return;
    inFlight=true;
    try{
      const library=encodeURIComponent(window.__bkLibraryId || "main");
      const response=await fetch("/api/background-cancellations?library="+library,{cache:"no-store"});
      if(!response.ok) return;
      const data=await response.json();
      const jobs=Array.isArray(data.operations)?data.operations:[];
      const active=jobs.find(x=>x.status==="running"||x.status==="queued");
      const item=active||jobs[0];
      if(!item){box.hidden=true;return;}
      box.hidden=false;
      box.dataset.status=item.status;
      const spinner=box.querySelector(".bk-cancel-spinner");
      spinner.hidden=!(item.status==="running"||item.status==="queued");
      if(item.status==="queued") message.textContent="Änderung zum Verwerfen vorgemerkt. Du kannst in andere Bereiche wechseln.";
      else if(item.status==="running") message.textContent="Änderung wird im Hintergrund verworfen. Bitte betroffene Dateien noch nicht bearbeiten.";
      else if(item.status==="completed") message.textContent="Änderung erfolgreich verworfen. Der ursprüngliche Zustand ist wiederhergestellt.";
      else message.textContent="Verwerfen fehlgeschlagen: "+String(item.error_message||"Unbekannter Fehler")+". Du kannst die Änderung erneut verwerfen.";
      retry.hidden=item.status!=="failed";
      retry.onclick=async()=>{
        retry.disabled=true;
        try{
          const lib=encodeURIComponent(window.__bkLibraryId || "main");
          const url="/api/jobs/"+encodeURIComponent(item.job_id)+"/event-mutations/"+encodeURIComponent(item.mutation_id)+"/cancel?library="+lib;
          const response=await fetch(url,{method:"POST"});
          if(!response.ok){const data=await response.json().catch(()=>({}));throw new Error(data.detail||"Auftrag konnte nicht erneut vorgemerkt werden.");}
          await refresh();
        }catch(error){message.textContent=String(error.message||error);}
        finally{retry.disabled=false;}
      };
      if(lastOperation!==item.id) lastOperation=item.id;
    }catch(_){}
    finally{inFlight=false;}
  }
  window.addEventListener("bk-cancellation-queued",refresh);
  window.addEventListener("pageshow",refresh);
  document.addEventListener("visibilitychange",()=>{if(!document.hidden)refresh()});
  refresh();
  window.setInterval(refresh,1500);
})();
"""


BIBLIOTHEKAR_0444_CSS = r"""
/* 0.44.4: bewusst kompakter Desktop-Dock, außerhalb des Headers. */
#bk-background-cancel-notice {
  position:fixed;
  top:auto;
  left:auto;
  right:22px;
  bottom:22px;
  z-index:900;
  display:block;
  width:290px;
  max-width:calc(100vw - 44px);
  padding:0;
  border:0;
  border-radius:13px;
  background:transparent;
  box-shadow:none;
  color:var(--bk-ink);
  font-size:.83rem;
  line-height:1.4;
}
#bk-background-cancel-notice[hidden],
#bk-background-cancel-notice [hidden] {display:none!important}
#bk-background-cancel-notice[data-collapsed="true"] {width:48px;}
#bk-background-cancel-notice .bk-activity-card {
  border:1px solid var(--bk-line);
  border-radius:13px;
  background:var(--bk-surface);
  box-shadow:0 6px 22px rgba(0,0,0,.13);
  overflow:hidden;
}
#bk-background-cancel-notice .bk-activity-header {
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:8px;
  padding:9px 11px 7px 13px;
  border-bottom:1px solid var(--bk-line);
}
#bk-background-cancel-notice .bk-activity-actions {
  display:flex;
  align-items:center;
  justify-content:flex-end;
  gap:6px;
  flex:0 0 auto;
}
#bk-background-cancel-notice .bk-activity-clear {
  border:1px solid var(--bk-line);
  border-radius:8px;
  padding:5px 8px;
  min-height:30px;
  background:var(--bk-surface-2);
  color:var(--bk-ink);
  cursor:pointer;
  font-size:.75rem;
}
#bk-background-cancel-notice .bk-activity-header strong {
  font-size:.83rem;
}
#bk-background-cancel-notice .bk-activity-collapse {
  flex:0 0 30px;
  width:30px;
  height:30px;
  min-width:30px;
  min-height:30px;
  display:inline-flex;
  align-items:center;
  justify-content:center;
  border:1px solid var(--bk-line);
  border-radius:9px;
  padding:0;
  background:var(--bk-surface-2);
  color:var(--bk-ink);
  cursor:pointer;
}
#bk-background-cancel-notice .bk-activity-collapse svg {
  width:16px;
  height:16px;
  fill:none;
  stroke:currentColor;
  stroke-width:2.5;
  stroke-linecap:round;
  stroke-linejoin:round;
}
#bk-background-cancel-notice .bk-activity-list {
  padding:6px 9px 9px;
  display:grid;
  gap:4px;
}
#bk-background-cancel-notice .bk-activity-item {
  display:flex;
  align-items:center;
  gap:8px;
  min-width:0;
  padding:7px 5px;
  border-radius:8px;
}
#bk-background-cancel-notice .bk-activity-item + .bk-activity-item {
  border-top:1px solid var(--bk-line);
  border-radius:0;
}
#bk-background-cancel-notice .bk-activity-link {
  flex:1 1 auto;
  min-width:0;
  color:var(--bk-ink);
  text-decoration:none;
  overflow-wrap:anywhere;
}
#bk-background-cancel-notice .bk-activity-link:hover {text-decoration:underline}
#bk-background-cancel-notice .bk-activity-link strong {display:block;font-size:.83rem}
#bk-background-cancel-notice .bk-activity-link small {display:block;color:var(--bk-muted);font-size:.76rem}
#bk-background-cancel-notice .bk-activity-progress {flex:0 0 auto;font-size:.78rem;font-weight:700;font-variant-numeric:tabular-nums;color:var(--bk-blue)}
#bk-background-cancel-notice .bk-activity-retry {
  font-size:.73rem;
  padding:4px 7px;
  border:1px solid var(--bk-line);
  border-radius:7px;
  background:var(--bk-surface-2);
  color:var(--bk-ink);
  cursor:pointer;
}
#bk-background-cancel-notice .bk-activity-icon {
  width:17px;
  flex:0 0 17px;
  display:inline-flex;
  align-items:center;
  justify-content:center;
  font-weight:700;
}
#bk-background-cancel-notice .bk-activity-icon[data-busy="true"] {
  height:17px;
  border:2px solid var(--bk-blue);
  border-right-color:transparent;
  border-radius:50%;
  animation:bk-cancel-spin .75s linear infinite;
}
#bk-background-cancel-notice .bk-activity-mini {
  background:var(--bk-surface)!important;
  background-image:none!important;
  margin-left:auto;
  box-sizing:border-box !important;
  display:flex;
  align-items:center;
  justify-content:center;
  gap:5px;
  flex:0 0 48px;
  width:48px;
  min-width:48px;
  max-width:48px;
  height:48px;
  min-height:48px;
  padding:0;
  border:1px solid var(--bk-line);
  border-radius:14px;
  background:var(--bk-surface);
  color:var(--bk-ink);
  box-shadow:0 5px 18px rgba(0,0,0,.13);
  cursor:pointer;
}
/* Zentrum ist fuer !, Haken, Spinner und 100%-Anzeige identisch. */
#bk-background-cancel-notice .bk-activity-mini {
  display:grid;
  place-items:center;
}
#bk-background-cancel-notice .bk-activity-center {
  position:relative;
  display:grid;
  place-items:center;
  width:36px;
  height:36px;
  min-width:0;
  flex:none;
}
#bk-background-cancel-notice .bk-activity-mini .bk-activity-icon {
  width:27px;
  height:27px;
  flex:0 0 27px;
  margin:0;
  display:grid;
  place-items:center;
  box-sizing:border-box;
  font-size:1.05rem;
  line-height:1;
}
#bk-background-cancel-notice .bk-activity-mini .bk-activity-icon[data-busy="true"] {
  width:27px;
  height:27px;
}
#bk-background-cancel-notice .bk-activity-mini-count {
  position:absolute;
  top:50%;
  left:50%;
  transform:translate(-50%,-50%);
  padding:1px 3px;
  border-radius:4px;
  background:var(--bk-surface);
  color:var(--bk-ink);
  white-space:nowrap;
  font-size:.63rem;
  line-height:1.2;
  font-weight:750;
  font-variant-numeric:tabular-nums;
}
#bk-background-cancel-notice .bk-activity-mini[data-status="failed"] .bk-activity-icon {color:var(--bk-danger)}
#bk-background-cancel-notice [data-status="failed"] .bk-activity-icon {color:var(--bk-danger)}
#bk-background-cancel-notice [data-status="completed"] .bk-activity-icon {color:var(--bk-green)}
#bk-background-cancel-notice button:focus-visible,
#bk-background-cancel-notice a:focus-visible {
  outline:2px solid var(--bk-blue);
  outline-offset:2px;
}
.bk-page-activity{border:1px solid var(--bk-line,#ccd2d8);border-radius:12px;padding:10px;margin-bottom:14px}
.bk-page-activity[hidden]{display:none}
@media(min-width:901px){.bk-page-activity{display:none}}
.bk-page-activity-dismiss{float:right;min-width:36px;min-height:36px;border:0;background:transparent;color:inherit;font-size:1.3rem;cursor:pointer}
.bk-page-activity .bk-activity-item{display:flex;gap:10px;align-items:center;padding:6px 0}
.bk-page-activity .bk-activity-link{display:grid;gap:4px;min-width:0;overflow-wrap:anywhere;color:inherit;text-decoration:none}
.bk-page-activity [data-status="failed"]{color:var(--bk-danger,#c33)}
/* Background operations must remain discoverable on desktop, mobile web and PWA. */
@media (max-width:900px), (max-height:520px), (hover:none), (pointer:coarse) {
  #bk-background-cancel-notice {
    width:min(390px,calc(100vw - 24px));right:12px;left:auto;
    bottom:calc(12px + env(safe-area-inset-bottom,0px));
    max-height:min(60dvh,440px);
  }
  #bk-background-cancel-notice .bk-activity-card {max-height:min(60dvh,440px);overflow:auto}
}
"""

BIBLIOTHEKAR_0444_JS = r"""
(function() {
  const desktop = window.matchMedia("(min-width: 0px)");
  document.body.insertAdjacentHTML("beforeend",
    '<aside id="bk-background-cancel-notice" aria-label="Hintergrundvorgänge" hidden></aside>');
  const box = document.getElementById("bk-background-cancel-notice");

  const mini = document.createElement("button");
  mini.type = "button";
  mini.className = "bk-activity-mini";
  mini.setAttribute("aria-label", "Hintergrundvorgänge anzeigen");
  mini.setAttribute("title", "Hintergrundvorgänge anzeigen");
  mini.innerHTML = '<span class="bk-activity-center"><span class="bk-activity-icon" aria-hidden="true"></span><span class="bk-activity-mini-count" aria-hidden="true"></span></span>';
  mini.hidden = true;

  const card = document.createElement("section");
  card.className = "bk-activity-card";
  card.innerHTML = '<div class="bk-activity-header"><strong>Hintergrundvorgänge</strong><div class="bk-activity-actions"><button class="bk-activity-clear" type="button" title="Beendete Meldungen ausblenden">Leeren</button><button class="bk-activity-collapse" type="button" aria-label="Hintergrundvorgänge verkleinern" title="Hintergrundvorgänge verkleinern"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 9 7 7 7-7"/></svg></button></div></div><div class="bk-activity-list"></div>';
  const collapse = card.querySelector(".bk-activity-collapse");
  const clear = card.querySelector(".bk-activity-clear");
  const list = card.querySelector(".bk-activity-list");
  // Reuse the same persisted activity feed on the operation's page. A queued
  // entry stays queued; only a terminal server state receives a success icon.
  const pageActivity = document.createElement("section");
  pageActivity.className = "bk-page-activity";
  pageActivity.setAttribute("aria-label", "Auftragsstatus auf dieser Seite");
  pageActivity.setAttribute("aria-live", "polite");
  pageActivity.hidden = true;
  document.querySelector("main")?.prepend(pageActivity);

  const dismissedPageActivities=new Set();
  try {for(const id of JSON.parse(sessionStorage.getItem("bk-dismissed-page-activities")||"[]"))dismissedPageActivities.add(id)}catch(_){}
  function renderPageActivity(operations) {
    const route = location.pathname;
    const relevant = operations.filter(item => {
      // SD progress/results already live in the task dock and near the button.
      if ((route === "/" && item.kind === "sd_check")
          || (route === "/trash" && item.kind === "trash_restore")) return false;
      if(dismissedPageActivities.has(String(item.id)))return false;
      const target = destination(item).split("?")[0];
      return target === route || (route === "/workspace" && target === "/events");
    });
    pageActivity.hidden = relevant.length === 0;
    if(!relevant.length){pageActivity.replaceChildren();return;}
    const dismiss=document.createElement("button");dismiss.type="button";dismiss.className="bk-page-activity-dismiss";
    dismiss.textContent="×";dismiss.setAttribute("aria-label",window.BibliothekarI18n?.t?.("Statusanzeige ausblenden")||"Statusanzeige ausblenden");
    dismiss.addEventListener("click",()=>{
      for(const item of relevant)dismissedPageActivities.add(String(item.id));
      try{sessionStorage.setItem("bk-dismissed-page-activities",JSON.stringify([...dismissedPageActivities]))}catch(_){}
      pageActivity.hidden=true;
    });
    pageActivity.replaceChildren(dismiss,...relevant.map(makeItem));
  }
  box.append(card, mini);
  document.body.appendChild(box);

  const library = () => encodeURIComponent(window.__bkLibraryId || "main");
  let collapsed = window.matchMedia("(max-width: 900px), (pointer: coarse)").matches;
  try { const saved = sessionStorage.getItem("bk-activity-collapsed"); if (saved !== null) collapsed = saved === "1"; } catch (_) {}
  let waiting = false;
  let lastSeen = [];
  function viewState() {
    box.dataset.collapsed = String(collapsed);
    card.hidden = collapsed;
    mini.hidden = !collapsed;
    mini.setAttribute("aria-expanded", String(!collapsed));
    clear.hidden = !lastSeen.some(item => !item.active);
    if (collapsed) {
      const active = lastSeen.filter(item => item.active);
      const icon = mini.querySelector(".bk-activity-icon");
      const busy = active.length > 0;
      icon.dataset.busy = String(busy);
      const hasFailure = lastSeen.some(item => ["failed", "interrupted"].includes(item.status));
      mini.dataset.status = busy ? "running" : hasFailure ? "failed" : "completed";
      icon.textContent = busy ? "" : hasFailure ? "!" : "✓";
      const single = active.length === 1 ? active[0] : null;
      const hasPercent = !!(single && single.progress_percent !== null
        && single.progress_percent !== undefined
        && Number.isFinite(Number(single.progress_percent)));
      const count = mini.querySelector(".bk-activity-mini-count");
      count.hidden = !hasPercent && !(busy && active.length > 1);
      count.textContent = hasPercent ? Math.round(Number(single.progress_percent)) + "%"
        : busy && active.length > 1 ? String(active.length) : "";
      mini.setAttribute("aria-label", hasPercent
        ? "Hintergrundvorgänge: " + Math.round(Number(single.progress_percent)) + " %"
        : "Hintergrundvorgänge anzeigen");
    }
  }
  function setCollapsed(value) {
    collapsed = value;
    try { sessionStorage.setItem("bk-activity-collapsed", value ? "1" : "0"); } catch (_) {}
    viewState();
  }
  collapse.addEventListener("click", () => setCollapsed(true));
  mini.addEventListener("click", () => setCollapsed(false));
  clear.addEventListener("click", async () => {
    clear.disabled = true;
    try {
      const response = await fetch("/api/background-activity/clear?library=" + library(),
        {method:"POST"});
      if (!response.ok) throw new Error("Meldungen konnten nicht entfernt werden.");
      await refresh();
    } catch (error) {
      clear.title = String(error.message || error);
    } finally {
      clear.disabled = false;
    }
  });

  function destination(item) {
    const lib = library();
    if (item.kind === "import") return "/?library=" + lib;
    if (item.kind === "sd_check") return "/?library=" + lib;
    if (item.kind === "trash_restore") return "/trash?library=" + lib;
    if (item.kind === "release") return "/archive?library=" + lib;
    if (item.kind === "archive_batch") return "/archive?library=" + lib + "&archive_batch=" + encodeURIComponent(item.id);
    const job = item.job_id ? "&job=" + encodeURIComponent(item.job_id) : "";
    return "/events?library=" + lib + job;
  }
  function makeItem(item) {
    const row = document.createElement("div");
    row.className = "bk-activity-item";
    row.dataset.status = item.status;
    const icon = document.createElement("span");
    icon.className = "bk-activity-icon";
    icon.setAttribute("aria-hidden", "true");
    icon.dataset.busy = String(!!item.active);
    icon.textContent = item.active ? "" : ["completed", "applied"].includes(item.status) ? "✓" : "!";
    const link = document.createElement("a");
    link.className = "bk-activity-link";
    link.href = destination(item);
    link.title = "Zum Vorgang wechseln";
    const name = document.createElement("strong");
    const label = String(item.label || "Hintergrundvorgang");
    const t = value => window.BibliothekarI18n?.t?.(value) || value;
    name.setAttribute("data-bk-preserve-language", "");
    if (item.kind === "import" || item.kind === "sd_check") name.textContent = label;
    else if (item.kind === "apply" && item.job_id && label.endsWith(" anwenden")) {
      // The event name is user data, even if it equals a dictionary key.
      name.textContent = t("Anwenden") + ": " + label.slice(0, -9);
    } else name.textContent = t(label);
    const detail = document.createElement("small");
    detail.textContent = item.detail || "";
    link.append(name, detail);
    row.append(icon, link);
    if ((item.kind === "apply" || item.kind === "release" || item.kind === "archive_batch" || item.kind === "trash_restore") && item.progress_percent !== null
        && item.progress_percent !== undefined
        && Number.isFinite(Number(item.progress_percent))) {
      const progress = document.createElement("span");
      progress.className = "bk-activity-progress";
      progress.textContent = Math.round(Number(item.progress_percent)) + " %";
      progress.setAttribute("aria-label", "Fortschritt " + progress.textContent);
      row.appendChild(progress);
    }
    if (item.kind === "sd_check" && item.active) {
      const cancel=document.createElement("button");
      cancel.type="button";cancel.className="bk-activity-retry";cancel.textContent=t("Prüfung abbrechen");
      cancel.addEventListener("click",async()=>{
        cancel.disabled=true;
        try{
          const response=await fetch("/api/jobs/"+encodeURIComponent(item.id)+"/cancel",{method:"POST"});
          if(!response.ok){const data=await response.json();throw new Error(data.detail);}
          await refresh();
        }catch(error){detail.textContent=String(error.message||error);cancel.disabled=false;}
      });
      row.appendChild(cancel);
    }
    if (item.kind === "cancel" && item.can_retry) {
      const retry = document.createElement("button");
      retry.type = "button";
      retry.className = "bk-activity-retry";
      retry.textContent = "Wiederholen";
      retry.addEventListener("click", async () => {
        retry.disabled = true;
        try {
          const url = "/api/jobs/" + encodeURIComponent(item.job_id) +
            "/event-mutations/" + encodeURIComponent(item.mutation_id) +
            "/cancel?library=" + library();
          const response = await fetch(url, {method:"POST"});
          if (!response.ok) {
            const data = await response.json().catch(() => ({}));
            throw new Error(data.detail || "Auftrag konnte nicht erneut vorgemerkt werden.");
          }
          await refresh();
        } catch (error) {
          detail.textContent = String(error.message || error);
        } finally {
          retry.disabled = false;
        }
      });
      row.appendChild(retry);
    }
    return row;
  }
  async function refresh() {
    if (waiting || document.hidden || !desktop.matches) return;
    waiting = true;
    try {
      const res = await fetch("/api/background-activity?library=" + library(), {cache:"no-store"});
      if (!res.ok) return;
      const data = await res.json();
      const ops = Array.isArray(data.operations) ? data.operations : [];
      renderPageActivity(ops);
      window.dispatchEvent(new CustomEvent("bk-activity-updated", {detail: ops}));
      const active = ops.filter(item => item.active);
      const finished = ops.filter(item => !item.active && !["completed","applied"].includes(item.status))
        .concat(ops.filter(item => !item.active && ["completed","applied"].includes(item.status)));
      lastSeen = active.concat(finished).slice(0,5);
      box.hidden = lastSeen.length === 0;
      if (!box.hidden) {
        list.replaceChildren(...lastSeen.map(makeItem));
        viewState();
      }
    } catch (_) {
      // Kurzzeitige Netzfehler verändern die serverseitigen Aufträge nicht.
    } finally {
      waiting = false;
    }
  }
  const mediaChange = () => { box.hidden = !desktop.matches || !lastSeen.length; if (desktop.matches) refresh(); };
  desktop.addEventListener?.("change", mediaChange);
  window.addEventListener("bk-cancellation-queued", refresh);
  window.addEventListener("bk-activity-refresh", refresh);
  window.addEventListener("pageshow", refresh);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
  refresh();
  window.setInterval(refresh, 2500);
})();
"""


BIBLIOTHEKAR_0450_CSS = r"""
/* 0.45.0: typografischer App-Standard ohne eingebundene Fontdateien.
 * Der Browser benutzt die erste lokal verfügbare Schrift. */
body.bibliothekar-redesign,
body.bibliothekar-redesign button,
body.bibliothekar-redesign input,
body.bibliothekar-redesign select,
body.bibliothekar-redesign textarea,
body.bibliothekar-redesign code,
body.bibliothekar-redesign pre,
body.bibliothekar-redesign kbd,
body.bibliothekar-redesign samp {
  font-family: Futura, "Helvetica Neue", Helvetica, Arial, sans-serif;
}

#bk-settings-dialog .bk-settings-preview-case pre {
  font-family: Futura, "Helvetica Neue", Helvetica, Arial, sans-serif;
}

/* Fixed-width glyphs are required for the unicode connector lines. */
body.bibliothekar-redesign :is(
  .plan-tree, .inspect-structure, .change-target-tree,
  .structure-lines, .tree:not(.rich-preview), .bk-settings-preview-case pre
) {
  font-family: Menlo, Monaco, Consolas, "Liberation Mono", monospace !important;
  letter-spacing:0;
}
/* Keine zusätzlichen Umbrüche durch abweichende Glyphenbreiten in der Navigation. */
.bk-brand-copy,
.bk-brand-title,
.bk-brand-library,
.bk-tab-label,
.bk-tab-mobile-label {
  min-width: 0;
}
.bk-brand-title {
  display: block;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.bk-tab-label,
.bk-tab-mobile-label,
.bk-pwa-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.bk-shell-actions { flex-shrink: 0; }
@media (max-width: 820px) {
  .bk-shell { grid-template-columns: minmax(0, 1fr) auto; }
  .bk-brand { min-width: 0; }
  .bk-brand-copy { min-width: 0; overflow: hidden; }
  .bk-shell-actions { min-width: 0; }
}
@media (max-width: 400px) {
  .bk-shell { gap: 6px; }
  .bk-brand { gap: 7px; }
  .bk-tab { padding-inline: 10px; }
}
"""


BIBLIOTHEKAR_0451_HEAD_JS = r"""
/* Vor den Styles und dem ersten Paint: iOS Safari darf kein helles Default-Theme zeichnen. */
(() => {
  const root = document.documentElement;
  let choice = "light";
  try { choice = localStorage.getItem("bibliothekar-theme") || "light"; } catch (_) {}
  let systemDark = false;
  try { systemDark = Boolean(window.matchMedia("(prefers-color-scheme: dark)").matches); } catch (_) {}
  root.dataset.bkTheme = choice === "dark" || (choice === "system" && systemDark) ? "dark" : "light";
  root.dataset.bkThemeChoice = choice;
  root.dataset.bkDisplayMode = (
    window.matchMedia?.("(display-mode: standalone)")?.matches || window.navigator.standalone === true
  ) ? "standalone" : "browser";
  // Sessionzustand gilt nur für den exakt angesteuerten neuen Bereich.
  try {
    const key = "bk-tab-navigation-0451";
    const raw = sessionStorage.getItem(key);
    if (!raw) return;
    sessionStorage.removeItem(key);
    const saved = JSON.parse(raw);
    const next = new URL(saved.href, location.href);
    const expected = {"/": "import", "/workspace": "workspace", "/transfer": "archive"}[location.pathname];
    if (expected && saved.area === expected && next.pathname === location.pathname
        && Date.now() - Number(saved.at) < 30000 && Date.now() >= Number(saved.at)) {
      root.dataset.bkNavArriving = saved.area;
    }
  } catch (_) {}
})();
"""

BIBLIOTHEKAR_0470_HEAD_JS = r"""
/* Statusleiste in der installierten Handy-PWA passend zum Seitenhintergrund,
   damit Uhrzeit und Systemicons auch ohne dunklen Markenheader lesbar sind. */
(() => {
  const root=document.documentElement;
  if(root.dataset.bkDisplayMode!=="standalone"
      || !window.matchMedia?.("(max-width: 820px)")?.matches) return;
  const pathname=location.pathname;
  const area=pathname==="/" ? "import"
    : (pathname==="/workspace" || pathname==="/events") ? "workspace"
    : pathname==="/transfer" ? "archive"
    : (pathname==="/metadata-correction" || pathname.startsWith("/metadata-correction/")) ? "metadata"
    : "neutral";
  const palettes={
    import:["#f8efec","#120f11"],
    workspace:["#eef4f8","#0c1217"],
    archive:["#f8f4e8","#14120c"],
    metadata:["#f1f2ef","#0f1418"],
    neutral:["#f1f2ef","#0f1418"]
  };
  const apply=()=>{
    const dark=root.dataset.bkTheme==="dark";
    const color=palettes[area][dark?1:0];
    root.style.backgroundColor=color;
    let theme=document.querySelector('meta[name="theme-color"]');
    if(!theme){
      theme=document.createElement("meta");
      theme.setAttribute("name","theme-color");
      document.head.appendChild(theme);
    }
    theme.setAttribute("content",color);
    let bar=document.querySelector('meta[name="apple-mobile-web-app-status-bar-style"]');
    if(!bar){
      bar=document.createElement("meta");
      bar.setAttribute("name","apple-mobile-web-app-status-bar-style");
      document.head.appendChild(bar);
    }
    bar.setAttribute("content",dark?"black-translucent":"default");
  };
  if(document.readyState==="loading"){
    document.addEventListener("DOMContentLoaded",apply,{once:true});
  }else{ apply(); }
  if(typeof MutationObserver==="function"){
    new MutationObserver(apply).observe(root,{
      attributes:true,attributeFilter:["data-bk-theme"]
    });
  }
})();
"""

BIBLIOTHEKAR_0451_CSS = r"""
/* 0.45.1: Theme und Standalone-Modus werden vor dem ersten CSS-Paint initialisiert. */
html[data-bk-theme="dark"] { background-color: #0c1115; color-scheme: dark; }
html[data-bk-theme="light"] { background-color: #f4f1e8; color-scheme: light; }

/* Hover bleibt ein reiner Desktopzustand; ein Fingertipp erzeugt genau einen Hub. */
.bk-tab.active { animation: none; }
.bk-tab.bk-tab-pressing:not(.active),
.bk-tab.is-navigating:not(.active) {
  transform: translateY(-8px) !important;
}
@media (hover: none), (pointer: coarse) {
  .bk-tab:hover:not(.active):not(.bk-tab-pressing):not(.is-navigating) {
    transform: translateY(0);
  }
}

/* Auf der Folgeseite startet der aktive Reiter in der angehobenen Lage.
   Erst nach zwei Animation-Frames wird dieser Zustand freigegeben. */
html[data-bk-nav-arriving="import"] .bk-tab.active[data-area="import"],
html[data-bk-nav-arriving="workspace"] .bk-tab.active[data-area="workspace"],
html[data-bk-nav-arriving="archive"] .bk-tab.active[data-area="archive"] {
  transform: translateY(-8px);
  animation: none;
}

@media (prefers-reduced-motion: reduce) {
  .bk-tab.bk-tab-pressing:not(.active),
  .bk-tab.is-navigating:not(.active) { transform: none !important; }
  html[data-bk-nav-arriving] .bk-tab.active { transform: none !important; }
}
"""



BIBLIOTHEKAR_0452_CSS = r"""
/* 0.45.2: Im Hellmodus bleiben Prüffälle deutlich von gewöhnlichen Tagen unterscheidbar. */
html[data-bk-theme="light"] body.bibliothekar-redesign .day-card.without-date.review-card {
  background: #f3e3cf !important;
  border-color: #b56d22 !important;
  color: #382a1e !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign .day-card.without-date.review-card:hover {
  background: #efd7b9 !important;
  border-color: #985819 !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign .day-card.without-date.review-card .badge.warning {
  color: #89500f !important;
  border-color: #b56d22 !important;
}
"""



BIBLIOTHEKAR_0453_CSS = r"""
/* 0.45.3: Importverlauf strukturell getrennt, nur eine Überschrift, Theme-Variablen im Hellmodus. */
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-row {
  display:grid;
  grid-template-columns:minmax(0, 1fr) auto;
  align-items:center;
  min-width:0;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-strip {
  grid-column:1;
  grid-row:1;
  min-width:0;
  padding:8px 10px;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-actions {
  grid-column:2;
  grid-row:1;
  min-width:0;
  display:flex;
  align-items:center;
  flex-direction:row;
  justify-content:flex-end;
  gap:8px;
  padding:8px 10px 8px 0;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-actions .bk-job-actions {
  margin:0;
  display:flex;
  align-items:center;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details {
  grid-column:1 / -1;
  grid-row:2;
  min-width:0;
  padding:0 12px 12px;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details .bk-history-expanded {
  margin:0 !important;
  padding:12px 0 0 !important;
  border:0 !important;
  border-radius:0 !important;
  background:transparent !important;
  box-shadow:none !important;
  width:100%;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-detail-date {
  font-size:.83rem;
  color:var(--muted);
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details .progress-stack.completed-only {
  display:none !important;
}
/* Dezent: die Schublade für ausgeblendete Einträge ist kein eigener Akzentbereich. */
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-hidden-section {
  border-top:1px solid var(--border);
  margin-top:18px;
  padding-top:10px;
}
body.bibliothekar-redesign[data-bk-area="import"] #hidden-history-toggle {
  display:block;
  width:100%;
  min-height:38px;
  padding:8px 14px !important;
  line-height:1.35;
  border:1px solid var(--border);
  border-radius:9px;
  text-align:center !important;
  font-weight:500;
  background:transparent !important;
  color:var(--muted) !important;
}
body.bibliothekar-redesign[data-bk-area="import"] #hidden-history-toggle:hover {
  border-color:var(--muted);
}
/* Ursprünglich dunkel kodierte Importkarten bekommen ein sauberes Hellmodus-Theme. */
html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="import"] .bk-history-row {
  --surface:#faf8f2;
  --surface-soft:#f1ede5;
  --border:#d9d0c2;
  --text:#162536;
  --muted:#66717e;
  color:var(--text) !important;
  background:var(--surface-soft) !important;
  border-color:var(--border) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details {
  color:var(--text) !important;
  background:var(--surface) !important;
  border-color:var(--border) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="import"] .bk-history-open {
  color:var(--text) !important;
}
html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="import"] .bk-history-hidden-section {
  --border:#d9d0c2;
  --muted:#67727e;
}
html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="import"] #hidden-history-toggle {
  color:#66717e !important;
}
/* Auf allen mobilen Ansichten bleiben Sicherung löschen/Ausblenden nebeneinander unten. */
@media(max-width:700px){
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-row {
    grid-template-columns:minmax(0,1fr);
  }
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-strip {
    grid-column:1;grid-row:1;
    padding:9px 10px;
  }
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-strip .bk-history-open {
    min-width:0;
    width:100%;
  }
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details {
    grid-column:1;grid-row:2;
    padding:0 10px 10px;
  }
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-actions {
    grid-column:1;grid-row:3;
    display:flex !important;
    flex-direction:row !important;
    align-items:center;
    justify-content:stretch;
    gap:8px;
    padding:8px 10px 10px;
    border-top:1px solid var(--border);
  }
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-actions > button,
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-actions .bk-job-actions {
    flex:1 1 0;
    min-width:0;
  }
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-actions .bk-job-actions > button {
    width:100%;
  }
  body.bibliothekar-redesign[data-bk-area="import"] .bk-history-actions button {
    width:100%;
    min-height:36px;
    padding:7px 8px !important;
    font-size:.8rem;
    white-space:normal;
  }
}
/* Zusätzliche Leerfläche unter dem letzten Tagesordner (Desktop). */
@media(min-width:821px){
  body.bibliothekar-redesign[data-bk-area="workspace"] main {
    padding-bottom:max(180px, 23vh) !important;
  }
}
/* Kleine, konsistente Hoververfärbung: keine optische Größenänderung. */
@media(hover:hover) and (pointer:fine){
  html[data-bk-theme="dark"] body.bibliothekar-redesign .day-card:not(.review-card):not(.selected):hover {
    background:#202a33 !important;
    border-color:#53626f !important;
  }
  html[data-bk-theme="light"] body.bibliothekar-redesign .day-card:not(.review-card):not(.selected):hover {
    background:#e9e3d9 !important;
    border-color:#c4b8a8 !important;
  }
  html[data-bk-theme="dark"] body.bibliothekar-redesign .event-card:not(.is-open):hover {
    background:#222e38 !important;
    border-color:#536675 !important;
  }
  html[data-bk-theme="light"] body.bibliothekar-redesign .event-card:not(.is-open):hover {
    background:#ebe6de !important;
    border-color:#c7b8a9 !important;
  }
}
body.bibliothekar-redesign .day-card:not(.review-card),
body.bibliothekar-redesign .event-card {
  transition:background-color .17s ease, border-color .17s ease;
}
@media(prefers-reduced-motion:reduce){
  body.bibliothekar-redesign .day-card,
  body.bibliothekar-redesign .event-card {transition:none !important;}
}
"""



BIBLIOTHEKAR_0454_CSS = r"""
/* 0.45.4: Detailraster, kleine Hover-Reaktionen und ausschließlich anklickbare Hilfen. */
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details .bk-history-expanded {
  display:block !important;
  grid-template-columns:none !important;
  column-gap:0 !important;
}
body.bibliothekar-redesign[data-bk-area="workspace"] main > #status:empty {
  display:none !important;
}
body.bibliothekar-redesign[data-bk-area="workspace"] main > #summary {
  margin-top:0;
}
/* Der Hinweis schwebt über den Inhalten und verändert nie die Titelhöhe. */
.bk-title-help {
  position:relative;
  cursor:help;
}
.bk-title-help::after {
  position:absolute;
  z-index:5200;
  top:calc(100% + 8px);
  left:0;
  width:max-content;
  max-width:min(580px, calc(100vw - 36px));
  white-space:normal;
  pointer-events:none;
}
.bk-title-help.is-open::after {
  display:block;
}
@media(max-width:700px) {
  .bk-title-help {cursor:help;}
  .bk-title-help.is-open::after {
    margin-top:0;
    flex-basis:auto;
    max-width:calc(100vw - 36px);
  }
}
body.bibliothekar-redesign .day-card,
body.bibliothekar-redesign .timeline-event-card,
body.bibliothekar-redesign .event-card {
  transition:background-color .24s ease-in-out, border-color .24s ease-in-out;
}
@media (hover:hover) and (pointer:fine) {
  html[data-bk-theme="dark"] body.bibliothekar-redesign .day-card:not(.review-card):not(.selected):hover,
  html[data-bk-theme="light"] body.bibliothekar-redesign .day-card:not(.review-card):not(.selected):hover {
    background:color-mix(in srgb, var(--surface) 96%, var(--bk-ink) 4%) !important;
    border-color:color-mix(in srgb, var(--border) 85%, var(--bk-ink) 15%) !important;
  }
  html[data-bk-theme="dark"] body.bibliothekar-redesign[data-bk-area="workspace"] .day-card.review-card:hover {
    background:color-mix(in srgb, var(--warning) 14%, var(--surface)) !important;
    border-color:var(--warning) !important;
  }
  html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="workspace"] .day-card.without-date.review-card:hover {
    background:#f1dfc8 !important;
    border-color:#b56d22 !important;
  }
  body.bibliothekar-redesign[data-bk-area="workspace"] .timeline-event-card:not(.selected-preview):hover,
  body.bibliothekar-redesign[data-bk-area="workspace"] .event-card:not(.selected-preview):not(.is-open):hover {
    background:color-mix(in srgb, var(--surface-2) 96%, var(--bk-ink) 4%) !important;
    border-color:color-mix(in srgb, var(--border) 85%, var(--bk-ink) 15%) !important;
  }
}
@media (prefers-reduced-motion:reduce) {
  body.bibliothekar-redesign .day-card,
  body.bibliothekar-redesign .timeline-event-card,
  body.bibliothekar-redesign .event-card {transition:none !important;}
}
"""


BIBLIOTHEKAR_0455_CSS = r"""
/* 0.45.5: Die Stufenanzeige besitzt einen echten Füllstand aus dem Importverlauf. */
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details .progress-row {
  min-width:0;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details .progress-caption {
  display:flex;
  align-items:center;
  justify-content:space-between;
  flex-wrap:wrap;
  gap:5px 10px;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-stage-badge {
  display:inline-block;
  margin-inline-start:8px;
  padding:2px 8px;
  border-radius:999px;
  background:color-mix(in srgb,var(--bk-blue) 11%,var(--surface));
  border:1px solid color-mix(in srgb,var(--bk-blue) 28%,var(--border));
  color:var(--bk-ink);
  font-size:.79rem;
  font-weight:600;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-stage-value {
  font-size:.79rem;
  color:var(--muted);
}
/* Maximal zwei Prozent optische Veränderung statt einer auffälligen
   Hintergrundumschaltung. Auch der Rahmen bleibt sehr zurückhaltend. */
@media(hover:hover) and (pointer:fine){
  html[data-bk-theme="dark"] body.bibliothekar-redesign .day-card:not(.review-card):not(.selected):hover,
  html[data-bk-theme="light"] body.bibliothekar-redesign .day-card:not(.review-card):not(.selected):hover {
    background:color-mix(in srgb,var(--surface) 98%,var(--bk-ink) 2%) !important;
    border-color:color-mix(in srgb,var(--border) 94%,var(--bk-ink) 6%) !important;
  }
  html[data-bk-theme="dark"] body.bibliothekar-redesign[data-bk-area="workspace"] .day-card.review-card:hover {
    background:color-mix(in srgb,var(--warning) 13%,var(--surface)) !important;
    border-color:var(--warning) !important;
  }
  html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="workspace"] .day-card.without-date.review-card:hover {
    background:#f2e1cc !important;
    border-color:#b56d22 !important;
  }
  body.bibliothekar-redesign[data-bk-area="workspace"] .timeline-event-card:not(.selected-preview):hover,
  body.bibliothekar-redesign[data-bk-area="workspace"] .event-card:not(.selected-preview):not(.is-open):hover {
    background:color-mix(in srgb,var(--surface-2) 98%,var(--bk-ink) 2%) !important;
    border-color:color-mix(in srgb,var(--border) 94%,var(--bk-ink) 6%) !important;
  }
}
"""


BIBLIOTHEKAR_0456_CSS = r"""
/* 0.45.6: Phasen-Badge nur im ausgeklappten Import, oben rechts.
   Kein absolut positionierter Text: die Zeile bleibt auch mobil kollisionsfrei. */
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details .bk-history-detail-date {
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  justify-content:space-between;
  column-gap:12px;
  row-gap:5px;
  min-width:0;
}
body.bibliothekar-redesign[data-bk-area="import"] .bk-history-details .bk-stage-badge-header {
  margin-inline-start:auto;
  flex:0 0 auto;
  white-space:nowrap;
}

/* Ausschließlich Hellmodus: Zwischenwert aus 0.45.4 und 0.45.5.
   Die vorhandenen Dark-Mode-Regeln und 240-ms-Übergänge bleiben unverändert. */
@media (hover:hover) and (pointer:fine) {
  html[data-bk-theme="light"] body.bibliothekar-redesign .day-card:not(.review-card):not(.selected):hover {
    background:color-mix(in srgb,var(--surface) 97%,var(--bk-ink) 3%) !important;
    border-color:color-mix(in srgb,var(--border) 91%,var(--bk-ink) 9%) !important;
  }
  html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="workspace"] .day-card.without-date.review-card:hover {
    background:#f1dfc9 !important;
    border-color:#b56d22 !important;
  }
  html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="workspace"] .timeline-event-card:not(.selected-preview):hover,
  html[data-bk-theme="light"] body.bibliothekar-redesign[data-bk-area="workspace"] .event-card:not(.selected-preview):not(.is-open):hover {
    background:color-mix(in srgb,var(--surface-2) 97%,var(--bk-ink) 3%) !important;
    border-color:color-mix(in srgb,var(--border) 91%,var(--bk-ink) 9%) !important;
  }
}

/* 0.48.0: 0.45.6 inner translations removed. They moved the
   bordered “Metadaten eindeutig” badge and could clip its outline. */
"""


BIBLIOTHEKAR_0460_CSS = r"""
/* 0.47.0: Ein einziges vektorbasiertes Markenlogo in allen Bereichen.
   Die Bibliotheksbezeichnung bleibt ein unabhängiges dynamisches Feld.
   Sie sitzt bewusst im Freiraum unter dem Pfad-Schriftzug – nicht
   unter dem nach unten reichenden Symbol links. */
body.bibliothekar-redesign .bk-brand-new {
  display:flex;
  align-items:center;
  gap:0;
  min-width:0;
}
body.bibliothekar-redesign .bk-brand-new .bk-brand-art {
  display:block;
  flex:0 0 auto;
  position:relative;
  width:165px;
  height:45px;
  max-width:100%;
  line-height:normal;
}
body.bibliothekar-redesign .bk-brand-new .bk-brand-image {
  display:block;
  width:100%;
  height:100%;
  object-fit:contain;
  pointer-events:none;
  user-select:none;
  -webkit-user-drag:none;
}
body.bibliothekar-redesign .bk-brand-new .bk-brand-art #bk-current-library-name {
  display:block !important;
  position:absolute;
  top:71%;
  left:21.5%;
  right:1%;
  max-width:none;
  min-width:0;
  margin:0;
  padding:0;
  overflow:hidden;
  color:rgba(255,255,255,.80);
  font-family:Futura,"Helvetica Neue",Helvetica,Arial,sans-serif;
  font-size:10px !important;
  font-weight:600;
  letter-spacing:.015em;
  line-height:1.1;
  text-align:left;
  white-space:nowrap;
  text-overflow:ellipsis;
  pointer-events:none;
}
@media (min-width:821px) and (max-width:1120px) {
  body.bibliothekar-redesign .bk-brand-new .bk-brand-art {
    width:150px;
    height:41px;
  }
  body.bibliothekar-redesign .bk-brand-new .bk-brand-art #bk-current-library-name {
    font-size:9.5px !important;
  }
}
@media (max-width:820px) {
  body.bibliothekar-redesign .bk-brand-new {
    padding-bottom:0;
  }
  body.bibliothekar-redesign .bk-brand-new .bk-brand-art {
    width:147px;
    height:40px;
  }
  body.bibliothekar-redesign .bk-brand-new .bk-brand-art #bk-current-library-name {
    font-size:9px !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign .bk-brand-new .bk-brand-art {
    width:169px;
    height:46px;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign .bk-brand-new .bk-brand-art #bk-current-library-name {
    font-size:10.5px !important;
  }
}
@media (max-width:360px) {
  html[data-bk-display-mode="browser"] body.bibliothekar-redesign .bk-brand-new .bk-brand-art {
    width:132px;
    height:36px;
  }
  html[data-bk-display-mode="browser"] body.bibliothekar-redesign .bk-brand-new .bk-brand-art #bk-current-library-name {
    font-size:8.5px !important;
  }
}
"""


BIBLIOTHEKAR_0470_CSS = r"""
/* 0.47.0 – Nur installierte Smartphone-Web-App. Mobile Browserseite und
 * Desktop-Shell behalten unverändert den Markenkopf von 0.47.0. */
.bk-about-logo-heading {
  display:inline-flex;
  align-items:center;
  justify-content:center;
  margin:0;
  padding:10px 12px;
  border-radius:12px;
  background:#15222c;
  line-height:0;
}
.bk-about-logo-heading img {
  display:block;
  width:min(190px,55vw);
  height:auto;
  aspect-ratio:489.84 / 133.36;
  object-fit:contain;
}
.bk-about-tagline {
  color:var(--bk-muted);
  margin-top:6px;
  line-height:1.3;
}
@media (max-width:820px) {
  /* PWA-Farbfläche füllt auch den iOS-Statusleisten-Hintergrund.
     Keine dunkelblaue Blindfläche oberhalb des Seiteninhalts. */
  html[data-bk-display-mode="standalone"]:has(body[data-bk-area="import"]) {
    background:#f8efec;
  }
  html[data-bk-display-mode="standalone"]:has(body[data-bk-area="workspace"]) {
    background:#eef4f8;
  }
  html[data-bk-display-mode="standalone"]:has(body[data-bk-area="archive"]) {
    background:#f8f4e8;
  }
  html[data-bk-display-mode="standalone"]:has(body[data-bk-area="metadata"]),
  html[data-bk-display-mode="standalone"]:has(body[data-bk-area="assistant"]),
  html[data-bk-display-mode="standalone"]:has(body[data-bk-area="trash"]) {
    background:#f1f2ef;
  }
  html[data-bk-display-mode="standalone"][data-bk-theme="dark"]:has(body[data-bk-area="import"]) {
    background:#120f11;
  }
  html[data-bk-display-mode="standalone"][data-bk-theme="dark"]:has(body[data-bk-area="workspace"]) {
    background:#0c1217;
  }
  html[data-bk-display-mode="standalone"][data-bk-theme="dark"]:has(body[data-bk-area="archive"]) {
    background:#14120c;
  }
  html[data-bk-display-mode="standalone"][data-bk-theme="dark"]:has(body[data-bk-area="metadata"]),
  html[data-bk-display-mode="standalone"][data-bk-theme="dark"]:has(body[data-bk-area="assistant"]),
  html[data-bk-display-mode="standalone"][data-bk-theme="dark"]:has(body[data-bk-area="trash"]) {
    background:#0f1418;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-top:0 !important;
    padding-bottom:calc(132px + env(safe-area-inset-bottom)) !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign > .bk-shell {
    display:none !important;
  }
  /* Bei Seiten ohne obere Unternavigation folgt die Überschrift direkt
     auf die Safe-Area; keine Kopfhöhe als Leerraum reservieren. */
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign:not([data-bk-area="workspace"]):not([data-bk-area="metadata"]) > .bk-page-heading {
    margin-top:0 !important;
    padding-top:calc(max(44px, env(safe-area-inset-top)) + 12px) !important;
  }
  /* Aufnahmen/Ereignisse bzw. Bibliothek/Allgemein/Mehrfachkorrektur:
     die obere Tab-Leiste ist der Kopf – inklusive sicherer Statusleistenhöhe.
     Auch beim Sticky-Scrollen bleibt sie unter den System-Icons lesbar. */
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] > .bk-workspace-subnav,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"] > .bk-metadata-subnav {
    position:sticky !important;
    top:0 !important;
    margin-top:0 !important;
    padding-top:calc(max(44px, env(safe-area-inset-top)) + 6px) !important;
    background:var(--bk-page-bg) !important;
    z-index:4700;
    box-sizing:border-box;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] > .bk-page-heading,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"] > .bk-page-heading {
    margin-top:12px !important;
  }
  /* Die größere Navigation darf den letzten Eintrag oder die nichtmodalen
     Metadaten-Auswahlflächen nicht verdecken. */
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign main {
    padding-bottom:calc(154px + env(safe-area-inset-bottom)) !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"].bk-meta-selection-sheet-open main {
    padding-bottom:calc(154px + env(safe-area-inset-bottom) + var(--bk-meta-selection-sheet-height,44dvh) + 18px) !important;
  }
  /* Einheitlicher, großer PWA-Dock auf sämtlichen Unterseiten:
     flächenfüllende Touch-Ziele, flexible Spalten, ungekürzte Texte. */
  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    box-sizing:border-box;
    width:100%;
    min-height:calc(112px + env(safe-area-inset-bottom)) !important;
    grid-template-columns:minmax(0,.8fr) minmax(0,1.32fr) minmax(0,.74fr) minmax(0,1.14fr) minmax(40px,.55fr) !important;
    gap:3px !important;
    align-items:stretch !important;
    padding:9px 9px calc(10px + env(safe-area-inset-bottom)) !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    box-sizing:border-box;
    width:100%;
    min-width:0 !important;
    height:auto !important;
    min-height:87px !important;
    grid-template-rows:39px 18px !important;
    align-content:center !important;
    gap:5px !important;
    padding:7px 1px !important;
    overflow:visible !important;
    font-size:clamp(.55rem,2.65vw,.68rem) !important;
    line-height:1.1 !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item .bk-pwa-label {
    display:block;
    min-width:0;
    max-width:100%;
    overflow:visible !important;
    text-overflow:clip !important;
    white-space:nowrap !important;
    font-size:inherit !important;
    line-height:1.15 !important;
    letter-spacing:-.025em;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item svg {
    width:32px !important;
    height:32px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle {
    display:grid !important;
    grid-template-columns:minmax(0,1fr) !important;
    grid-template-rows:20px 30px !important;
    place-items:center !important;
    align-content:center !important;
    gap:5px !important;
    min-height:87px !important;
    padding:8px 2px !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle .bk-pwa-label {
    display:block !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-count {
    width:auto;
    min-width:28px !important;
    height:28px !important;
    padding-inline:5px;
    flex:0 0 auto;
    font-size:.73rem !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle {
    width:100% !important;
    min-width:0 !important;
    max-width:none !important;
    min-height:87px !important;
    height:auto !important;
    padding:0 !important;
    justify-self:stretch;
    display:grid !important;
    grid-template-rows:1fr !important;
    align-content:center !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle .bk-pwa-label {
    display:none !important;
  }
  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    bottom:calc(120px + env(safe-area-inset-bottom)) !important;
    max-height:calc(100dvh - max(44px, env(safe-area-inset-top)) - 155px - env(safe-area-inset-bottom)) !important;
  }
}
@media (max-width:360px) {
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    font-size:.53rem !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    padding-inline:6px !important;
    gap:1px !important;
  }
}
"""


BIBLIOTHEKAR_0472_CSS = r"""
/* 0.47.2: Alle Regeln ausschließlich für die installierte Smartphone-PWA.
   Frühere kompakte und große Dockvorgaben werden hier zentral überstimmt. */
@media (max-width:820px) {
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign {
    padding-top:0 !important;
    margin-top:0 !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign > .bk-shell {
    display:none !important;
  }
  /* Die alte Kopfhöhe war bereits entfernt. In 0.47.0 verblieb eine
     zweite Safe-Area-Reserve an Titel bzw. Bereichsreitern.
     Hier rückt das ganze Layout im normalen Dokumentfluss nach oben,
     nicht per transform, sodass es keine leere Lücke hinterlässt. */
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign:not([data-bk-area="workspace"]):not([data-bk-area="metadata"]) > .bk-page-heading {
    margin-top:-26px !important;
    padding-top:max(38px, calc(env(safe-area-inset-top) - 6px)) !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] > .bk-workspace-subnav,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"] > .bk-metadata-subnav {
    margin-top:-26px !important;
    padding-top:max(38px, calc(env(safe-area-inset-top) - 6px)) !important;
    top:0 !important;
    position:sticky !important;
    background:var(--bk-page-bg) !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] > .bk-page-heading,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"] > .bk-page-heading {
    margin-top:8px !important;
  }

  /* Identischer Dock in Import, Aufnahmen, Archiv und auf Unterseiten,
     unabhängig vom Dokument-Scroll und früheren page-spezifischen Padding. */
  html[data-bk-display-mode="standalone"] .bk-pwa-dock {
    position:fixed !important;
    bottom:0 !important;
    top:auto !important;
    left:0 !important;
    right:0 !important;
    width:100% !important;
    height:calc(112px + env(safe-area-inset-bottom)) !important;
    min-height:0 !important;
    max-height:calc(112px + env(safe-area-inset-bottom)) !important;
    box-sizing:border-box !important;
    grid-template-columns:minmax(0,.84fr) minmax(0,1.34fr) minmax(0,.80fr) minmax(0,.92fr) minmax(0,.70fr) !important;
    align-items:stretch !important;
    gap:2px !important;
    padding:8px 7px calc(10px + env(safe-area-inset-bottom)) !important;
    border-top:1px solid var(--bk-line);
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    width:100% !important;
    min-width:0 !important;
    height:100% !important;
    min-height:0 !important;
    max-height:none !important;
    display:grid !important;
    grid-template-columns:minmax(0,1fr) !important;
    grid-template-rows:47px 22px !important;
    align-content:center !important;
    align-items:center !important;
    justify-items:center !important;
    gap:3px !important;
    padding:3px 0 !important;
    border:0 !important;
    border-radius:10px !important;
    box-shadow:none !important;
    background:transparent !important;
    font-size:clamp(.54rem,2.55vw,.68rem) !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item .bk-pwa-icon {
    display:grid;
    grid-row:1;
    place-items:center;
    align-self:center;
    width:100%;
    min-height:47px;
    line-height:1;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item .bk-pwa-label {
    display:block !important;
    grid-row:2;
    min-width:0 !important;
    max-width:100% !important;
    overflow:visible !important;
    white-space:nowrap !important;
    text-overflow:clip !important;
    text-align:center !important;
    font-size:inherit !important;
    line-height:1.1 !important;
    letter-spacing:-.025em;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item svg {
    width:36px !important;
    height:36px !important;
    transition:transform 180ms ease, width 180ms ease, height 180ms ease;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item.active .bk-pwa-icon svg {
    width:42px !important;
    height:42px !important;
    transform:scale(1.04);
  }

  /* Aufgaben ist ein regulärer Reiter: runde gelbe Zahl als Icon,
     der Schriftzug liegt exakt in der Textzeile der Hauptbereiche. */
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle {
    border:0 !important;
    background:transparent !important;
    box-shadow:none !important;
    grid-template-areas:"icon" "label" !important;
    grid-template-columns:minmax(0,1fr) !important;
    grid-template-rows:47px 22px !important;
    min-height:0 !important;
    height:100% !important;
    padding:3px 0 !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle .bk-pwa-task-count {
    grid-area:icon;
    grid-row:1;
    align-self:center;
    justify-self:center;
    display:grid;
    place-items:center;
    box-sizing:border-box;
    width:39px !important;
    height:39px !important;
    min-width:39px !important;
    border-radius:50% !important;
    padding:0 !important;
    font-size:.85rem !important;
    font-weight:850;
    background:var(--bk-yellow);
    color:#202020;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle .bk-pwa-label {
    grid-area:label;
    grid-row:2;
    display:block !important;
  }

  /* Gleich hohe, rahmenlose Hamburger-Fläche; nur das Symbol in Reihe 1. */
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle {
    border:0 !important;
    background:transparent !important;
    box-shadow:none !important;
    width:100% !important;
    min-width:0 !important;
    max-width:none !important;
    min-height:0 !important;
    height:100% !important;
    justify-self:stretch !important;
    grid-template-columns:minmax(0,1fr) !important;
    grid-template-rows:47px 22px !important;
    padding:3px 0 !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle .bk-pwa-label {
    display:none !important;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-menu-toggle .bk-pwa-icon {
    grid-row:1;
  }

  /* Dialoge schweben oberhalb des exakt festgelegten Docks. */
  html[data-bk-display-mode="standalone"] .bk-menu-portaled,
  html[data-bk-display-mode="standalone"] .bk-task-panel-portaled {
    bottom:calc(112px + env(safe-area-inset-bottom)) !important;
    max-height:calc(100dvh - max(44px, env(safe-area-inset-top)) - 137px - env(safe-area-inset-bottom)) !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign main {
    padding-bottom:calc(134px + env(safe-area-inset-bottom)) !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"].bk-meta-selection-sheet-open main {
    padding-bottom:calc(134px + env(safe-area-inset-bottom) + var(--bk-meta-selection-sheet-height,44dvh) + 18px) !important;
  }
}
@media (max-width:360px) {
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item {
    font-size:.50rem !important;
  }
}
@media (prefers-reduced-motion:reduce) {
  html[data-bk-display-mode="standalone"] .bk-pwa-nav-item svg {
    transition:none !important;
  }
}
"""


BIBLIOTHEKAR_0473_VIEWPORT_JS = r"""
/* Nur iOS-/Smartphone-PWA: gleiche Viewport-Geometrie wie Import & Prüfung.
   Workspace und Archiv enthielten viewport-fit=cover, die übrigen Bereiche
   nicht. Daher waren dort Dock-Icons unterschiedlich hoch über der Kante.
   Die mobile Website behält ihren ursprünglichen Viewport. */
(() => {
  const root = document.documentElement;
  if (root.dataset.bkDisplayMode !== "standalone" ||
      !window.matchMedia?.("(max-width: 820px)")?.matches) return;
  const viewport = document.querySelector('meta[name="viewport"]');
  if (!viewport) return;
  const original = viewport.getAttribute("content") || "";
  if (!/(?:^|,)\s*viewport-fit\s*=\s*cover\b/i.test(original)) return;
  const normalized = original.replace(/,\s*viewport-fit\s*=\s*cover\b/i, "")
    .replace(/viewport-fit\s*=\s*cover\s*,\s*/i, "");
  viewport.setAttribute("content", normalized);
  root.dataset.bkViewportNormalized = "true";
})();
"""


BIBLIOTHEKAR_0473_CSS = r"""
/* 0.47.3: Standalone-Smartphone-PWA: keine überlappenden Reiter und Titel.
   Die Korrektur gehört ans obere Navigations-Element, nicht an die
   Überschrift. 0.47.2 verschob nur die Reiter per negativen Margin,
   dadurch überlagerten sie bei Sticky die nachfolgenden Überschriften. */
@media (max-width:820px) {
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] > .bk-workspace-subnav,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"] > .bk-metadata-subnav {
    position:sticky !important;
    top:0 !important;
    margin-top:0 !important;
    margin-bottom:0 !important;
    padding-top:8px !important;
    z-index:4700;
    background:var(--bk-page-bg) !important;
  }
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="workspace"] > .bk-page-heading,
  html[data-bk-display-mode="standalone"] body.bibliothekar-redesign[data-bk-area="metadata"] > .bk-page-heading {
    position:relative;
    z-index:1;
    margin-top:12px !important;
    padding-top:0 !important;
  }

  /* Die Zahl bleibt gleich groß, nur ihre Hintergrundscheibe wird kleiner
     als die ungewählten Bereichs-Icons (36px) und deutlich kleiner als
     das aktive Icon (42px). */
  html[data-bk-display-mode="standalone"] .bk-pwa-task-toggle .bk-pwa-task-count {
    width:33px !important;
    min-width:33px !important;
    height:33px !important;
    font-size:.85rem !important;
  }
}
"""

BIBLIOTHEKAR_0505_LANGUAGE_HEAD_JS = r"""
/* Resolve the user's application-wide language before Safari's first paint. */
(() => {
  const root = document.documentElement;
  let language = "en";
  try { language = localStorage.getItem("bibliothekar-language") === "de" ? "de" : "en"; }
  catch (_) {}
  root.lang = language;
  root.dataset.bkLocale = language;
  if (language === "en") root.dataset.bkI18nPending = "true";
  // If another unrelated script fails, never strand the user on a hidden page.
  window.addEventListener("load", () => {
    if (root.dataset.bkI18nPending === "true") {
      window.setTimeout(() => { delete root.dataset.bkI18nPending; }, 1800);
    }
  }, {once: true});
})();
"""

BIBLIOTHEKAR_0505_LANGUAGE_CSS = r"""
/* English content stays concealed only until the initial synchronous translation.
   This avoids presenting German content even for one frame on iPhone PWA reloads. */
/* Full-page masking is exclusively for the installed PWA. Desktop can paint
   its header, tabs and heading as soon as HTML begins arriving. */
html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"] body > main,
html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"] body > dialog {
  visibility: hidden !important;
}
/* The common header, section tabs, page title and bottom dock are translated
   immediately before <main> is parsed; they never wait for API responses. */
/* A visible loading indicator exists even before the destination body is parsed.
   The same indicator responds at once to a navigation tap on the outgoing page. */
html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"]::before,
html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::before {
  content: "Loading…";
  display:flex; align-items:center; justify-content:center;
  position:fixed; inset:0; z-index:2147483645;
  font: 700 1rem Futura,"Helvetica Neue",Arial,sans-serif;
  color:var(--bk-ink,#192637); background:var(--bk-page-bg,var(--bk-paper,#f5f1e9));
}
html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"]::after,
html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::after {
  content:""; position:fixed; z-index:2147483646;
  top:calc(50% - 52px); left:calc(50% - 17px);
  width:34px; height:34px; box-sizing:border-box;
  border:4px solid color-mix(in srgb,var(--bk-blue,#1974c6) 22%,transparent);
  border-top-color:var(--bk-blue,#1974c6); border-radius:50%;
  animation:bk0506spin .75s linear infinite; pointer-events:none;
}
html[data-bk-display-mode="standalone"][data-bk-locale="de"][data-bk-nav-loading="true"]::before,
html[data-bk-display-mode="standalone"][data-bk-locale="de"][data-bk-i18n-pending="true"]::before {content:"Wird geladen …";}
@keyframes bk0506spin {to {transform:rotate(360deg);}}
@media(prefers-reduced-motion: reduce) {
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"]::after,
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::after {animation-duration:2.4s;}
}
.bk-i18n-dialog {
  width: min(520px, calc(100vw - 32px));
  max-height: calc(100dvh - 40px);
  box-sizing: border-box;
  border: 1px solid var(--bk-line);
  border-radius: 18px;
  padding: 23px;
  color: var(--bk-ink);
  background: var(--bk-surface);
  box-shadow: 0 14px 44px rgba(0,0,0,.25);
}
.bk-i18n-dialog::backdrop { background: rgba(0,0,0,.62); }
.bk-i18n-dialog-message { white-space: pre-wrap; line-height: 1.55; margin: 0 0 22px; overflow-wrap: anywhere; }
.bk-i18n-dialog-actions { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 12px; }
.bk-i18n-prompt-input { box-sizing:border-box; display:block; width:100%; min-width:0; padding:12px; margin:0 0 18px; border:1px solid var(--bk-line); border-radius:9px; color:var(--bk-ink); background:var(--bk-surface-2); }
.bk-i18n-dialog-actions button { padding: 10px 19px; min-height: 44px; border-radius: 10px; border: 1px solid var(--bk-line); }
.bk-i18n-dialog-actions .bk-i18n-confirm { background: var(--bk-blue); color: #fff; border-color: var(--bk-blue); }
"""


BIBLIOTHEKAR_0551_DOCK_CSS = r"""
@media (max-width:820px) {
  html[data-bk-display-mode="standalone"] .bk-pwa-dock a.bk-pwa-nav-item {
    touch-action:manipulation;
    -webkit-tap-highlight-color:transparent;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-dock a.bk-pwa-nav-item.is-navigating {
    transition:none!important;
  }
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::before {
    inset:0 0 calc(112px + env(safe-area-inset-bottom)) 0!important;
  }
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"] .bk-pwa-dock {
    z-index:2147483647!important;
  }
}
"""



BIBLIOTHEKAR_0552_EARLY_LINKS_JS = r"""
/* Make visible shell links library-safe before the page-specific JS is parsed.
   Existing late href normalization remains idempotent. */
(() => {
  const library = window.__bkLibraryId || new URL(location.href).searchParams.get("library") || "main";
  document.querySelectorAll(".bk-pwa-dock a[href^='/'], .bk-workspace-subnav a[href^='/']").forEach(link => {
    const href = link.getAttribute("href");
    if (!href) return;
    const url = new URL(href, location.href);
    if (url.origin !== location.origin || url.pathname.startsWith("/api/")) return;
    url.searchParams.set("library", library);
    link.setAttribute("href", url.pathname + url.search + url.hash);
  });
})();
"""

BIBLIOTHEKAR_0552_PROGRESSIVE_CSS = r"""
/* 0.55.2: no full-screen blocker on an outgoing or incoming PWA document.
   The shared shell is translated early, and the ordinary page components
   retain their own inline loading/status placeholders while data fetches run. */
@media (max-width:820px) {
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::before,
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::after,
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"]::before,
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"]::after {
    content:none!important;
    display:none!important;
  }
  /* Never let the previous page's accent leak into the newly selected dock. */
  html[data-bk-display-mode="standalone"] .bk-pwa-dock .bk-pwa-nav-item[data-area="import"] {
    --bk-area-accent:var(--bk-red);
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-dock .bk-pwa-nav-item[data-area="workspace"] {
    --bk-area-accent:var(--bk-blue);
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-dock .bk-pwa-nav-item[data-area="archive"] {
    --bk-area-accent:var(--bk-yellow);
  }
  /* On the outgoing document, don't allow stale content interactions while
     navigation is pending; the shell and all its links remain touchable. */
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"] body > main {
    opacity:.45;
    pointer-events:none;
  }
  /* A local loading marker is separate from the title/subnavigation; it only
     appears while the new document is being requested. */
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"] body > .bk-page-heading::after {
    content:"";
    display:inline-block;
    vertical-align:middle;
    width:14px;
    height:14px;
    margin-top:9px;
    border:2px solid color-mix(in srgb,var(--bk-area-accent) 25%,transparent);
    border-top-color:var(--bk-area-accent);
    border-radius:50%;
    animation:bk0506spin .75s linear infinite;
  }
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"] body > .bk-page-heading,
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"] body > .bk-workspace-subnav,
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"] body > .bk-pwa-dock {
    visibility:visible!important;
  }
}
@media (prefers-reduced-motion:reduce) {
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"] body > .bk-page-heading::after {
    animation:none;
  }
}
"""


BIBLIOTHEKAR_0553_POLISH_CSS = r"""
/* Desktop standalone is not the iPhone PWA. Don't show the legacy screen
   blocker when navigating the installed Mac app. The iPhone rules remain. */
@media (min-width:821px) {
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::before,
  html[data-bk-display-mode="standalone"][data-bk-nav-loading="true"]::after,
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"]::before,
  html[data-bk-display-mode="standalone"][data-bk-i18n-pending="true"]::after {
    content:none!important;
    display:none!important;
  }
}
/* Explicit pointer cursor, including nested icon and text targets. Limit
   this to fine-pointer devices; keep disabled and busy cursor semantics. */
@media (hover:hover) and (pointer:fine) {
  body.bibliothekar-redesign a[href]:not([aria-disabled="true"]),
  body.bibliothekar-redesign button:not(:disabled):not(.bk-busy),
  body.bibliothekar-redesign summary,
  body.bibliothekar-redesign select:not(:disabled),
  body.bibliothekar-redesign label[for],
  body.bibliothekar-redesign [role="button"]:not([aria-disabled="true"]) {
    cursor:pointer!important;
  }
  body.bibliothekar-redesign button:disabled {
    cursor:not-allowed!important;
  }
  body.bibliothekar-redesign button.bk-busy {
    cursor:progress!important;
  }
}
/* Safari's grey/black transient press tile is not a focus indicator.
   Do not suppress focus-visible outlines for keyboard accessibility. */
@media (max-width:820px) {
  html[data-bk-display-mode="standalone"] .bk-pwa-dock
  :is(.bk-pwa-task-toggle,.bk-pwa-menu-toggle) {
    -webkit-tap-highlight-color:transparent!important;
    -webkit-touch-callout:none;
    touch-action:manipulation;
    -webkit-appearance:none;
    appearance:none;
  }
  html[data-bk-display-mode="standalone"] .bk-pwa-dock
  :is(.bk-pwa-task-toggle,.bk-pwa-menu-toggle):focus:not(:focus-visible) {
    outline:none!important;
  }
}
"""

FOLDER_LAYOUT_JS = r"""
(() => {
  function bkNodeId() {
    return (globalThis.crypto?.randomUUID?.() || ("node-" + Date.now() + "-" + Math.random().toString(16).slice(2))).replaceAll("/", "-");
  }

  function bkFlattenLayout(nodes, prefix="") {
    const rows=[];
    for (const node of (nodes||[])) {
      const path=prefix ? prefix + "/" + node.name : node.name;
      rows.push({node,path});
      rows.push(...bkFlattenLayout(node.children||[],path));
    }
    return rows;
  }

  function bkFindParent(nodes, id, parent=null) {
    for (const node of (nodes||[])) {
      if (node.id===id) return {node,parent,nodes};
      const hit=bkFindParent(node.children||[],id,node);
      if(hit) return hit;
    }
    return null;
  }

  function render({state, host, exportSelect, radioName="bk-input-folder", onChange, manageExport=true}) {
    const rerender=()=>render({state,host,exportSelect,radioName,onChange,manageExport});
    const changed=()=>onChange?.(state);
    function syncExport(rows){
      if(!exportSelect)return;
      const selected=rows.find(({node})=>String(node.role||"").toLowerCase()==="export");
      const options=rows.map(({node,path})=>{
        const option=new Option(path,node.id);
        option.dataset.bkPreserveLanguage="";
        return option;
      });
      exportSelect.replaceChildren(new Option("Kein Ordner fest als Exportordner klassifiziert",""),...options);
      exportSelect.value=selected?.node.id || "";
    }
    const flattened=bkFlattenLayout(state.layout?.nodes||[]);
    syncExport(flattened);
    const rows=[{node:null,path:"",depth:0},...flattened.map(item=>({...item,depth:item.path.split("/").length}))];
    host.classList.add("bk-folder-layout-tree");
    host.innerHTML=rows.map(item=>{
      const root=item.node===null;
      const checked=String(state.input_path||"")===item.path;
      if(root) return '<label class="bk-folder-input-root"><input class="bk-folder-input-radio" data-bk-input-node="" type="radio" name="'+radioName+'" value="" '+(checked?'checked':'')+'><strong>Direkt im Ereignis</strong><span style="color:var(--bk-muted)">Input</span></label>';
      const id=String(item.node.id).replaceAll('"','&quot;');
      const name=String(item.node.name).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
      const indent=Math.max(0,item.depth-1);
      return '<div class="bk-folder-layout-row" style="--bk-folder-depth:'+indent+'">'
        +'<input class="bk-folder-input-radio" data-bk-input-node="'+id+'" type="radio" name="'+radioName+'" value="'+String(item.path).replaceAll('"','&quot;')+'" '+(checked?'checked':'')+' title="Als Input-Ordner">'
        +'<input data-bk-layout-name="'+id+'" value="'+name+'" aria-label="Ordnername">'
        +'<button type="button" data-bk-layout-child="'+id+'" title="Unterordner hinzufügen">＋</button>'
        +'<button type="button" data-bk-layout-remove="'+id+'" class="danger-button" title="Ordner entfernen">×</button>'
        +'<span style="color:var(--bk-muted);font-size:.82rem">'+(checked?'Input':'')+'</span></div>';
    }).join("");
    host.querySelectorAll("[data-bk-layout-name]").forEach(input=>input.addEventListener("input",()=>{
      const found=bkFindParent(state.layout.nodes,input.dataset.bkLayoutName);
      if(!found)return;
      found.node.name=input.value;
      const rows=bkFlattenLayout(state.layout.nodes);
      const paths=new Map(rows.map(({node,path})=>[String(node.id),path]));
      for(const radio of host.querySelectorAll("[data-bk-input-node]")){
        radio.value=paths.get(radio.dataset.bkInputNode) || "";
        if(radio.checked)state.input_path=radio.value;
      }
      syncExport(rows);
      changed();
    }));
    host.querySelectorAll("[data-bk-layout-child]").forEach(button=>button.addEventListener("click",()=>{
      const found=bkFindParent(state.layout.nodes,button.dataset.bkLayoutChild);
      if(found){found.node.children=found.node.children||[];found.node.children.push({id:bkNodeId(),name:"Neuer Ordner",children:[]});rerender();}
    }));
    host.querySelectorAll("[data-bk-layout-remove]").forEach(button=>button.addEventListener("click",()=>{
      const found=bkFindParent(state.layout.nodes,button.dataset.bkLayoutRemove);
      if(!found)return;
      const selected=host.querySelector("[data-bk-input-node]:checked")?.dataset.bkInputNode;
      if(bkFindParent([found.node],selected))state.input_path="";
      found.nodes.splice(found.nodes.indexOf(found.node),1);
      rerender();
    }));
    host.querySelectorAll('[data-bk-input-node]').forEach(radio=>radio.addEventListener("change",()=>{
      if(radio.checked){state.input_path=radio.value;rerender();}
    }));
    if(manageExport && exportSelect) exportSelect.onchange=()=>{
      for(const item of bkFlattenLayout(state.layout.nodes)){
        if(item.node.role==="export")delete item.node.role;
        if(item.node.id===exportSelect.value)item.node.role="export";
      }
      changed();
    };
    changed();
  }
  function eventEditor({saved,defaults,inherit=false,allowDisabled=true,translate=value=>value}) {
    const el=(tag,text)=>{
      const node=document.createElement(tag);
      if(text)node.textContent=translate(text);
      return node;
    };
    const panel=el("details");
    panel.className="bk-event-layout-editor";
    const type=el("select");
    type.setAttribute("aria-label",translate("Unterordnerstruktur"));
    const defaultMode=inherit?"inherit":"default";
    const modes=[["default","Bibliotheksstandard"],["custom","Eigene Ordnerstruktur"]];
    if(allowDisabled)modes.push(["disabled","Ohne zusätzliche Ordner"]);
    if(inherit)modes.unshift(["inherit","Struktur des Ereignisses übernehmen"]);
    for(const [value,label] of modes){
      const option=el("option",label);option.value=value;type.append(option);
    }
    type.value=saved?.mode==="default" ? "default" : allowDisabled && saved?.structure_enabled===false ? "disabled" :
      saved?.layout ? "custom" : defaultMode;
    const custom=el("div"),tree=el("div"),exportSelect=el("select");
    custom.className="bk-event-layout-fields";
    const exportHeading=el("div");exportHeading.className="bk-event-export-heading";
    const exportLabel=el("span","Exportordner");
    exportSelect.setAttribute("aria-label",translate("Exportordner"));
    const exportHelp=el("details");exportHelp.className="bk-event-export-help";
    const helpTrigger=el("summary","?");
    helpTrigger.setAttribute("aria-label",translate("Hilfe zum Exportordner"));
    exportHelp.append(helpTrigger,el("p","Lege bearbeitete oder exportierte Aufnahmen im Exportordner ab. Mit dem Namenszusatz _Export vor der Dateiendung kann Bibliothekar sie dem passenden Original zuordnen."));
    exportHeading.append(exportLabel,exportHelp);
    const state=structuredClone(saved?.layout?saved:defaults||{structure_enabled:true,input_path:"",layout:{version:2,nodes:[]}});
    const radioName="event-folder-layout-"+bkNodeId();
    let initializing=true;
    function notify(){if(!initializing)panel.dispatchEvent(new Event("input",{bubbles:true}));}
    function update(){
      custom.hidden=type.value!=="custom";
      if(!custom.hidden)render({state,host:tree,exportSelect,radioName,onChange:notify});
    }
    const add=el("button","Ordner hinzufügen");add.type="button";
    add.addEventListener("click",()=>{
      state.layout.nodes.push({id:bkNodeId(),name:translate("Neuer Ordner"),children:[]});
      update();
    });
    type.addEventListener("change",()=>{update();notify();});
    const exportField=el("div");exportField.append(exportHeading,exportSelect);
    custom.append(tree,add,exportField);
    panel.append(el("summary","Unterordnerstruktur"),type,custom);
    update();initializing=false;
    function value(){
      if(type.value==="inherit")return undefined;
      if(type.value==="default")return {mode:"default"};
      if(type.value==="disabled")return {...structuredClone(state),structure_enabled:false};
      return {...structuredClone(state),structure_enabled:true};
    }
    return {panel,value,draft:()=>structuredClone(state)};
  }
  function subeventEditor({checkbox,saved,defaults,translate}){
    // RC8's folderless children keep their physical placement on edit.
    const hasEventFolder=(saved?.folder_name ?? (saved?.create_subfolder===false ? "" : null))!=="";
    const editor=eventEditor({saved:saved?.folder_layout,defaults,inherit:true,allowDisabled:false,translate});
    checkbox.checked=saved?.folder_layout?.structure_enabled!==false && hasEventFolder;
    checkbox.disabled=!hasEventFolder;
    if(!hasEventFolder)checkbox.title=(translate || (text=>text))("Bestehendes Unterereignis ohne eigenen Ereignisordner");
    let changed=false;
    const sync=()=>{editor.panel.hidden=!checkbox.checked;};
    checkbox.addEventListener("change",()=>{changed=true;sync();});sync();
    editor.panel.addEventListener("input",()=>{changed=true;});
    return {panel:editor.panel, value:({preserveSaved=false}={})=>{
      if(!hasEventFolder || (preserveSaved && saved?.id && !changed))return {create_subfolder:hasEventFolder};
      return {
        create_subfolder:true,
        folder_layout:checkbox.checked ? (editor.value() || (preserveSaved ? {mode:"inherit"} : undefined)) :
          {...editor.draft(), structure_enabled:false},
      };
    }};
  }
  function expandCard(details, surface=details){
    surface.addEventListener("click",event=>{
      if(!details.open && !event.target.closest("summary,button,input,label,select"))details.open=true;
    });
  }
  window.BibliothekarFolderLayout={render,nodeId:bkNodeId,flatten:bkFlattenLayout,eventEditor,subeventEditor,expandCard};

})();
"""


_BRAND_HEADER_CSS = """
:root{--bk-brand-header:#15222c;--bk-brand-header-ink:#f8f4e9;--bk-on-blue:#fff}
html[data-bk-theme="dark"]{--bk-on-blue:#07141d}
.bk-shell,.bk-setup-banner{background:var(--bk-brand-header);color:var(--bk-brand-header-ink)}
"""

_EVENT_LAYOUT_CSS = """
.bk-event-layout-editor{min-width:0}
.bk-event-layout-editor > summary{cursor:pointer;padding-block:5px}
.bk-event-layout-editor > select,.bk-event-layout-fields select{width:100%;min-width:0}
.bk-event-layout-editor > select{margin-top:6px}
.bk-event-layout-fields{display:grid;gap:10px;margin-top:10px}
.bk-event-layout-fields[hidden]{display:none}
.bk-event-layout-fields > button{justify-self:start}
.bk-event-export-heading{display:flex;align-items:center;gap:8px;margin-block-end:6px}
.bk-event-export-help{position:relative}
.bk-event-export-help summary{list-style:none;cursor:pointer;border:1px solid var(--bk-line);border-radius:50%;width:1.4em;height:1.4em;text-align:center;padding:0;line-height:1.3}
.bk-event-export-help summary::-webkit-details-marker{display:none}
.bk-event-export-help p{position:absolute;inset-inline-start:-6em;z-index:3;width:min(19rem,calc(100vw - 100px));margin:5px 0 0;padding:10px 12px;background:var(--bk-surface);border:1px solid var(--bk-line);border-radius:8px;box-shadow:var(--bk-shadow)}
.bk-folder-layout-tree{display:grid;gap:7px;min-width:0}
.bk-folder-layout-row{display:grid;grid-template-columns:auto minmax(0,1fr) auto auto auto;
  gap:7px;align-items:center;min-width:0;margin-inline-start:min(calc(var(--bk-folder-depth) * 20px),20%);
}
.bk-folder-layout-row [data-bk-layout-name]{min-width:0;width:100%;box-sizing:border-box}
.bk-event-layout-fields .bk-folder-input-root{padding-block:5px}
:where(#event-dialog, #event-edit-dialog) .bk-event-layout-fields .bk-folder-input-root{
  grid-template-columns:auto minmax(0,1fr) auto;
}
:where(#event-dialog, #event-edit-dialog) .bk-event-layout-fields .bk-folder-input-root > strong{
  white-space:normal;overflow-wrap:anywhere;
}
:where(#event-dialog, #event-edit-dialog) .bk-event-layout-fields .bk-folder-input-root > .bk-folder-input-radio{
  width:18px !important;min-width:18px !important;
  height:18px !important;min-height:18px !important;
  padding:0 !important;margin:0 !important;
}
@media(max-width:1024px),(pointer:coarse){
  .bk-folder-layout-tree{gap:10px}
  .bk-folder-layout-row{margin-inline-start:min(calc(var(--bk-folder-depth) * 12px),18%)}
  .bk-folder-layout-row button{min-height:36px;min-width:36px}
}
.bk-subevent-name-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;align-items:center}
.bk-subevent-name-row > label:last-child{display:flex;align-items:center;gap:6px;margin:0}
.bk-subevent-name-row > label:last-child input{width:auto}
.adoption-child-header > details{flex:1;min-width:0}
.adoption-child-header summary{padding-block:5px}
.create-subevent-card:not([open]),.child-segment-card:not([open]){padding-block:5px}
.create-subevent-card > summary,.child-segment-card > summary{min-height:32px;cursor:pointer}
@media(max-width:420px){.bk-subevent-name-row{grid-template-columns:1fr}}
"""


def apply_shell(html: str, *, active_area: str, subarea: str | None = None,
                localization_js: str | None = None) -> str:
    result = re.sub(
        r"(<head(?:\s[^>]*)?>)",
        lambda match: match.group(0) + f'\n<script src="/auth/client.js"></script>\n<script>{BIBLIOTHEKAR_0505_LANGUAGE_HEAD_JS}</script>\n<style>{BIBLIOTHEKAR_0505_LANGUAGE_CSS}</style>\n<script>{BIBLIOTHEKAR_0451_HEAD_JS}</script>\n<script>{BIBLIOTHEKAR_0470_HEAD_JS}</script>\n',
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    result = result.replace(
        "</head>",
        '<link rel="manifest" href="/manifest.webmanifest">\n'
        '<link rel="icon" type="image/svg+xml" href="/assets/bibliothekar-logo-symbol-background.svg?v=0.56.2">\n'
        '<link rel="apple-touch-icon" sizes="192x192" href="/assets/bibliothekar-icon-192.png?v=0.56.2">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n'
        f"<style>{BIBLIOTHEKAR_CSS}\n{_BRAND_HEADER_CSS}\n{_EVENT_LAYOUT_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0310_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0311_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0350_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0351_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0352_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0353_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0354_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0355_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0356_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0423_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0424_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0425_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0441_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0443_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0444_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0450_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0451_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0452_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0453_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0454_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0455_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0456_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0460_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0470_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0472_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0473_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0551_DOCK_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0552_PROGRESSIVE_CSS}</style>\n"
        f"<style>{BIBLIOTHEKAR_0553_POLISH_CSS}</style>\n"
        f"<script>{BIBLIOTHEKAR_0473_VIEWPORT_JS}</script>\n</head>",
        1,
    )
    area = active_area if active_area in {"import", "workspace", "archive", "assistant", "metadata", "trash"} else "import"

    body_match = re.search(r"<body(?:\s[^>]*)?>", result, flags=re.IGNORECASE)
    if body_match is None:
        return result
    original_body = body_match.group(0)
    class_match = re.search(r'class=["\']([^"\']*)["\']', original_body, flags=re.IGNORECASE)
    classes = []
    if class_match:
        classes = [value for value in class_match.group(1).split() if value]
    if "bibliothekar-redesign" not in classes:
        classes.append("bibliothekar-redesign")
    replacement_body = f'<body class="{" ".join(classes)}" data-bk-area="{area}">'
    result = result[:body_match.start()] + replacement_body + result[body_match.end():]
    result = result.replace(
        replacement_body,
        replacement_body + "\n"
        + f"<script>{BIBLIOTHEKAR_BOOTSTRAP_JS}</script>\n"
        + _shell_markup(area, subarea)
        + f"<script>{BIBLIOTHEKAR_0552_EARLY_LINKS_JS}</script>\n"
        + f"<script>{I18N_UI_JS if localization_js is None else localization_js}</script>\n",
        1,
    )
    result = result.replace(
        "</body>",
        f"<script>{FOLDER_LAYOUT_JS}</script>\n"
        f"<script>{BIBLIOTHEKAR_JS}</script>\n"
        f"<script>{BIBLIOTHEKAR_0444_JS}</script>\n"
        '<script>document.getElementById("bk-sign-out")?.addEventListener("click",async()=>{'
        'try{await fetch("/auth/logout",{method:"POST"});}finally{location.replace("/login");}'
        '});</script>\n</body>',
        1,
    )
    from app.operation_ui import NOTICE
    return result.replace('</body>', NOTICE + '</body>')


SETUP_THEME_CONTROL = """
<label>Darstellung
  <select id="bk-setup-theme">
    <option value="system">System</option><option value="light">Hell</option><option value="dark">Dunkel</option>
  </select>
</label>
"""

SETUP_BANNER = f"""
<header class="bk-setup-banner">
  <img src="/assets/bibliothekar-logo-v3.svg?v=0.56.2" alt="Bibliothekar" width="190" height="52">
  <div class="bk-setup-appearance">
    {SETUP_THEME_CONTROL}
    <div role="group" aria-label="Language / Sprache">
      <button type="button" data-bk-language-choice="en">EN</button>
      <button type="button" data-bk-language-choice="de">DE</button>
    </div>
  </div>
</header>
"""

SETUP_CSS = """
.bk-setup-banner{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;
padding:10px clamp(12px,3vw,32px);background:var(--bk-brand-header);color:var(--bk-brand-header-ink);border-bottom:1px solid var(--bk-line)}
.bk-setup-banner img{box-sizing:content-box;object-fit:contain;padding:4px 0;max-width:100%}
.bk-setup-appearance,.bk-setup-appearance label{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
.bk-setup-appearance :is(button,select){min-height:32px;padding:4px 8px;border-radius:8px;border:1px solid var(--bk-line);background:var(--bk-surface);color:var(--bk-ink)}
.bk-setup-appearance button[aria-pressed="true"]{border-color:var(--bk-blue);font-weight:750}
body[data-bk-setup]{--bk-area-accent:var(--bk-blue)}
body[data-bk-setup] main{max-width:none}
body[data-bk-setup] [hidden]{display:none!important}
.bk-setup-choice{width:min(760px,calc(100% - 32px));margin:clamp(24px,7vh,80px) auto}
.bk-setup-choice section{padding:clamp(20px,4vw,36px);border:1px solid var(--bk-line);
border-radius:var(--bk-radius);background:var(--bk-surface);box-shadow:var(--bk-shadow)}
.bk-setup-choice h1{margin-top:0}
.bk-setup-choice-actions{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));gap:12px;margin-top:24px}
.bk-setup-choice-actions :is(a,button){display:flex;align-items:center;justify-content:center;text-align:center;
box-sizing:border-box;min-height:48px;padding:10px 16px;border:1px solid var(--bk-line);border-radius:10px;
background:var(--bk-surface-2);color:var(--bk-ink);font:inherit;font-weight:650;text-decoration:none}
.bk-setup-choice-actions .primary{background:var(--bk-blue);color:var(--bk-on-blue);border-color:transparent}
.bk-setup-choice-actions :focus-visible{outline:2px solid var(--bk-blue);outline-offset:3px}
"""

SETUP_CONTROL_CSS = """
#bk-setup-theme{min-height:36px;max-width:14rem;padding:6px 10px;border:1px solid var(--bk-line);
  border-radius:8px;background:var(--bk-surface-2);color:var(--bk-ink);font:inherit}
#bk-setup-theme:hover{border-color:var(--bk-muted)}
#bk-setup-theme:focus-visible{outline:2px solid var(--bk-blue);outline-offset:2px}
"""

SETUP_THEME_JS = """
(() => {
  const root=document.documentElement, select=document.getElementById("bk-setup-theme");
  const system=matchMedia("(prefers-color-scheme: dark)");
  select.value=root.dataset.bkThemeChoice;
  function update() {
    root.dataset.bkThemeChoice=select.value;
    root.dataset.bkTheme=select.value==="dark" || (select.value==="system" && system.matches) ? "dark" : "light";
  }
  select.addEventListener("change",()=>{
    try { localStorage.setItem("bibliothekar-theme",select.value); } catch (_) {}
    update();
  });
  system.addEventListener?.("change",update);
})();
"""


def apply_setup_shell(html: str, *, localization_js: str = I18N_UI_JS) -> str:
    """Use the shared visual system without installing app navigation or its clients."""
    html = html.replace("<head>", "<head>\n"
        '<script src="/auth/client.js"></script>\n'
        f"<script>{BIBLIOTHEKAR_0505_LANGUAGE_HEAD_JS}</script>\n"
        f"<script>{BIBLIOTHEKAR_0451_HEAD_JS}</script>\n", 1)
    html = html.replace("</head>",
        '<link rel="icon" type="image/svg+xml" href="/assets/bibliothekar-logo-symbol-background.svg">\n'
        f"<style>{BIBLIOTHEKAR_CSS}\n{BIBLIOTHEKAR_0451_CSS}\n{BIBLIOTHEKAR_0505_LANGUAGE_CSS}\n{_BRAND_HEADER_CSS}\n{SETUP_CSS}\n{SETUP_CONTROL_CSS}</style>\n"
        f"<style>{_EVENT_LAYOUT_CSS}</style>\n"
        "</head>", 1)
    return html.replace("<body>",
        '<body class="bibliothekar-redesign" data-bk-setup="true">\n'
        + SETUP_BANNER
        + f"<script>{SETUP_THEME_JS}</script>\n"
        + f"<script>{localization_js}</script>\n"
        + f"<script>{FOLDER_LAYOUT_JS}</script>\n", 1)
