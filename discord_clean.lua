---@diagnostic disable: undefined-global
--[[
  Clean Discord / Nocturne · v2.1
  A graphite-and-mint theme for dLua and Discord's Visual Refresh.
  No network requests, external fonts or message access.
  Server pins use local IndexedDB and DOM observers; all UI changes and
  listeners are removed on unload. Pin preferences persist across reloads.

  Customize the palette, corners and panel gap in the first CSS block.
  Save the active copy in your dLua scripts folder to update Live Sync.
]]

local root = document.documentElement
root:setAttribute("data-dlua-nocturne", "v2.1")
dlua:on_unload(function()
  root:removeAttribute("data-dlua-nocturne")
end)

dlua:css([=[
/* ── Palette ───────────────────────────────────────────────────── */
html[data-dlua-nocturne] {
  --nc-canvas: #0c0f13;
  --nc-sidebar: #14191f;
  --nc-chat: #191f26;
  --nc-raised: #212931;
  --nc-hover: #29343d;
  --nc-text: #e7edf2;
  --nc-muted: #a2afba;
  --nc-faint: #8796a3;
  --nc-accent: #8ddbbf;
  --nc-accent-hover: #b4ecd7;
  --nc-solid: #286b55;
  --nc-selected: #203b35;
  --nc-line: rgba(190, 213, 229, .09);
  --nc-line-strong: rgba(190, 213, 229, .17);
  --nc-radius: 16px;
  --nc-gap: 10px;
  --nc-shadow: 0 8px 28px rgba(0, 0, 0, .15);
  --nc-motion: 150ms ease;
  color-scheme: dark;
}

/* Discord repeats theme tokens on nested containers. Override those
   containers too; setting only :root leaves the new UI half unthemed.
   Status colours, role colours, custom banners and avatar masks stay native. */
html[data-dlua-nocturne],
html[data-dlua-nocturne] :is(.theme-dark, .theme-darker, .theme-midnight, .theme-light) {
  --background-base-lowest: var(--nc-canvas) !important;
  --background-base-lower: var(--nc-sidebar) !important;
  --background-base-low: var(--nc-chat) !important;
  --background-surface-high: var(--nc-raised) !important;
  --background-surface-higher: var(--nc-hover) !important;
  --background-surface-highest: #303c46 !important;
  --background-primary: var(--nc-chat) !important;
  --background-secondary: var(--nc-sidebar) !important;
  --background-secondary-alt: var(--nc-sidebar) !important;
  --background-tertiary: var(--nc-canvas) !important;
  --background-floating: var(--nc-raised) !important;
  --background-accent: #33434d !important;
  --background-nested-floating: var(--nc-sidebar) !important;
  --background-mod-muted: rgba(198, 222, 237, .035) !important;
  --background-mod-subtle: rgba(198, 222, 237, .06) !important;
  --background-mod-normal: rgba(198, 222, 237, .09) !important;
  --background-mod-strong: rgba(198, 222, 237, .13) !important;
  --background-modifier-hover: rgba(198, 222, 237, .05) !important;
  --background-modifier-active: rgba(198, 222, 237, .08) !important;
  --background-modifier-selected: var(--nc-selected) !important;
  --background-modifier-accent: var(--nc-line) !important;
  --background-mentioned: rgba(141, 219, 191, .065) !important;
  --background-mentioned-hover: rgba(141, 219, 191, .10) !important;
  --background-message-hover: rgba(198, 222, 237, .025) !important;
  --background-code: var(--nc-sidebar) !important;
  --background-code-inline: var(--nc-raised) !important;

  --text-normal: var(--nc-text) !important;
  --text-default: var(--nc-text) !important;
  --text-primary: var(--nc-text) !important;
  --text-secondary: var(--nc-muted) !important;
  --text-strong: #f6f9fb !important;
  --text-muted: var(--nc-muted) !important;
  --text-subtle: var(--nc-muted) !important;
  --text-link: var(--nc-accent) !important;
  --header-primary: #f6f9fb !important;
  --header-secondary: var(--nc-muted) !important;
  --channels-default: var(--nc-muted) !important;
  --channel-icon: var(--nc-faint) !important;
  --interactive-normal: var(--nc-muted) !important;
  --interactive-hover: var(--nc-text) !important;
  --interactive-active: #f6f9fb !important;
  --interactive-muted: #62717e !important;
  --interactive-text-default: var(--nc-muted) !important;
  --interactive-text-hover: var(--nc-text) !important;
  --interactive-text-active: var(--nc-text) !important;
  --interactive-icon-default: var(--nc-muted) !important;
  --interactive-icon-hover: var(--nc-text) !important;
  --interactive-icon-active: var(--nc-accent) !important;
  --interactive-background-default: rgba(198, 222, 237, .035) !important;
  --interactive-background-hover: rgba(198, 222, 237, .06) !important;
  --interactive-background-active: rgba(198, 222, 237, .09) !important;
  --interactive-background-selected: var(--nc-selected) !important;

  --border-faint: rgba(190, 213, 229, .04) !important;
  --border-muted: rgba(190, 213, 229, .06) !important;
  --border-subtle: var(--nc-line) !important;
  --border-normal: var(--nc-line-strong) !important;
  --border-strong: #546674 !important;
  --border-focus: var(--nc-accent) !important;
  --input-background: var(--nc-sidebar) !important;
  --input-border-default: var(--nc-line-strong) !important;
  --input-border-hover: #52665f !important;
  --input-border-active: var(--nc-accent) !important;
  --input-text-default: var(--nc-text) !important;
  --input-placeholder-text-default: var(--nc-faint) !important;
  --chat-background: var(--nc-chat) !important;
  --chat-background-default: var(--nc-chat) !important;
  --chat-border: var(--nc-line) !important;
  --chat-text-muted: var(--nc-faint) !important;
  --channeltextarea-background: var(--nc-raised) !important;
  --scrollbar-auto-track: transparent !important;
  --scrollbar-auto-thumb: #34434e !important;
  --scrollbar-thin-track: transparent !important;
  --scrollbar-thin-thumb: #34434e !important;

  --brand-experiment: var(--nc-solid) !important;
  --brand-500: var(--nc-solid) !important;
  --brand-530: #24604d !important;
  --brand-560: #205541 !important;
  --brand-600: #1c4c3d !important;
  --brand-360: var(--nc-accent) !important;
  --control-brand-foreground: var(--nc-accent) !important;
  --control-brand-foreground-new: var(--nc-accent) !important;
  --control-primary-background-default: var(--nc-accent) !important;
  --control-primary-background-hover: var(--nc-accent-hover) !important;
  --control-primary-background-active: #75c4a7 !important;
  --control-primary-text-default: #102a22 !important;
  --control-primary-text-hover: #102a22 !important;
  --control-primary-text-active: #102a22 !important;
  --control-primary-icon-default: #102a22 !important;
  --control-primary-icon-hover: #102a22 !important;
  --control-primary-icon-active: #102a22 !important;
  --button-secondary-background: var(--nc-hover) !important;
  --button-secondary-background-hover: #34434d !important;
  --button-secondary-text: var(--nc-text) !important;
  --mention-background: rgba(141, 219, 191, .13) !important;
  --mention-foreground: var(--nc-accent-hover) !important;
  --modal-background: var(--nc-chat) !important;
  --modal-footer-background: var(--nc-sidebar) !important;
}

/* ── Application frame ─────────────────────────────────────────── */
html[data-dlua-nocturne] :is(body, #app-mount, [class^="bg_"]) {
  background: var(--nc-canvas) !important;
}
html[data-dlua-nocturne] #app-mount { color: var(--nc-text); }
html[data-dlua-nocturne] [class^="base_"] > [class^="bar_"] {
  background: var(--nc-canvas);
  color: var(--nc-muted);
}
html[data-dlua-nocturne] [class^="sidebar_"]:has(> [class*="guilds_"]) {
  background: transparent !important;
  border: 0 !important;
}
html[data-dlua-nocturne] nav[class*="guilds_"] {
  background: transparent !important;
  margin-top: var(--nc-gap);
}
html[data-dlua-nocturne] nav[class*="guilds_"] [class*="scroller_"] {
  background: transparent !important;
}
html[data-dlua-nocturne] [class^="sidebarList_"] {
  margin: var(--nc-gap) var(--nc-gap) calc(var(--custom-app-panels-height, 58px) + 2 * var(--nc-gap)) 0;
  border: 1px solid var(--nc-line) !important;
  border-radius: var(--nc-radius) !important;
  background: var(--nc-sidebar) !important;
  box-shadow: var(--nc-shadow);
  min-height: 0;
  width: calc(var(--custom-guild-sidebar-width, 340px) - var(--custom-guild-list-width, 72px) - var(--nc-gap));
  box-sizing: border-box;
}
html[data-dlua-nocturne] [class^="sidebarList_"] > *,
html[data-dlua-nocturne] [class^="privateChannels_"],
html[data-dlua-nocturne] [class^="sidebarList_"] [class^="scroller_"] {
  background: transparent !important;
}
/* Native scrollers reserve space for the overlapping account panel.
   The panel is outside our card, so that second reservation is unnecessary. */
html[data-dlua-nocturne] [class^="privateChannels_"] > [class^="scroller_"],
html[data-dlua-nocturne] [class^="sidebarList_"] #channels {
  margin-bottom: 0 !important;
}
html[data-dlua-nocturne] [class^="page_"]:has([class^="chat_"]),
html[data-dlua-nocturne] [class^="page_"]:has([class^="peopleColumn_"]) {
  margin: var(--nc-gap) var(--nc-gap) var(--nc-gap) 0;
  border: 1px solid var(--nc-line);
  border-radius: var(--nc-radius);
  overflow: hidden;
  background: var(--nc-chat);
  box-shadow: var(--nc-shadow);
  min-height: 0;
  width: auto;
  height: auto;
  box-sizing: border-box;
}
html[data-dlua-nocturne] :is([class^="chat_"], [class^="chatContent_"]) {
  background: var(--nc-chat) !important;
  border: 0 !important;
}

/* ── Headers & navigation ──────────────────────────────────────── */
html[data-dlua-nocturne] [class^="chat_"] section[class*="title_"],
html[data-dlua-nocturne] [class^="sidebarList_"] :is([class^="searchBar_"], header) {
  min-height: 56px;
  box-sizing: border-box;
  background: var(--nc-sidebar) !important;
  border-bottom: 1px solid var(--nc-line) !important;
  box-shadow: none !important;
}
html[data-dlua-nocturne] [class^="chat_"] section[class*="title_"] {
  padding-inline: 18px;
}
html[data-dlua-nocturne] [class^="chat_"] section[class*="title_"] h1 {
  font-weight: 650;
  letter-spacing: -.2px;
}
html[data-dlua-nocturne] [class^="searchBar_"] > button,
html[data-dlua-nocturne] section[class*="title_"] [class*="searchBar_"] {
  background: var(--nc-raised) !important;
  border: 1px solid var(--nc-line) !important;
  border-radius: 9px !important;
  color: var(--nc-muted);
}
html[data-dlua-nocturne] [class^="privateChannelsHeaderContainer_"],
html[data-dlua-nocturne] [class^="membersGroup_"] {
  color: var(--nc-faint) !important;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
}
/* Do not change virtualized row heights or apply generic link/title rules. */
html[data-dlua-nocturne] [class^="privateChannels_"] [class^="interactive_"],
html[data-dlua-nocturne] #channels [class^="link_"] {
  border-radius: 9px !important;
  transition: background-color var(--nc-motion), box-shadow var(--nc-motion), color var(--nc-motion);
}
html[data-dlua-nocturne] [class^="privateChannels_"] [class^="interactive_"]:hover,
html[data-dlua-nocturne] #channels [class^="link_"]:hover {
  background: rgba(198, 222, 237, .055);
}
html[data-dlua-nocturne] [class^="privateChannels_"] [class^="interactive_"][class*="selected_"],
html[data-dlua-nocturne] #channels [class*="modeSelected_"] [class^="link_"] {
  background: linear-gradient(100deg, var(--nc-selected), rgba(32, 59, 53, .55)) !important;
  box-shadow: inset 3px 0 0 var(--nc-accent), inset 0 0 0 1px rgba(141, 219, 191, .12);
  color: var(--nc-accent-hover) !important;
}
html[data-dlua-nocturne] #channels [class*="modeSelected_"] :is([class^="name_"], [class^="icon_"]),
html[data-dlua-nocturne] [class^="privateChannels_"] [class^="interactive_"][class*="selected_"] [class^="name_"] {
  color: var(--nc-accent-hover) !important;
}
html[data-dlua-nocturne] nav[class*="guilds_"] [class^="pill_"] > span {
  background: var(--nc-accent) !important;
}
html[data-dlua-nocturne] nav[class*="guilds_"] [class^="circleIconButton_"] {
  color: var(--nc-accent);
  background: var(--nc-sidebar);
}

/* ── Account / voice panel ─────────────────────────────────────── */
html[data-dlua-nocturne] [class^="panels_"] {
  background: var(--nc-raised) !important;
  border: 1px solid var(--nc-line-strong) !important;
  border-radius: 14px !important;
  box-shadow: 0 6px 24px rgba(0, 0, 0, .24);
  bottom: var(--nc-gap) !important;
}
html[data-dlua-nocturne] [class^="panels_"] [class^="container_"] {
  border-radius: 13px;
}
html[data-dlua-nocturne] [class^="panels_"] button:hover {
  background-color: rgba(198, 222, 237, .09);
}

/* ── Reading area ──────────────────────────────────────────────── */
html[data-dlua-nocturne] [class^="chatContent_"] [class^="message_"] {
  border-radius: 9px;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="message_"]:hover {
  background-color: var(--background-message-hover) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="message_"][class*="mentioned_"] {
  background-color: var(--background-mentioned) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class*="mentioned_"]::before {
  background: var(--nc-accent) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="timestamp_"] {
  color: var(--nc-faint) !important;
}
/* Style cards without removing the colour chosen by the message's author. */
html[data-dlua-nocturne] [class^="chatContent_"] :is([class*="embedFull_"], [class*="container_"][class*="withAccentColor_"]) {
  background-color: var(--nc-raised) !important;
  border-radius: 12px !important;
  border-top: 1px solid var(--nc-line) !important;
  border-right: 1px solid var(--nc-line) !important;
  border-bottom: 1px solid var(--nc-line) !important;
  box-shadow: 0 4px 16px rgba(0, 0, 0, .10);
}
html[data-dlua-nocturne] [class^="chatContent_"] :is(pre, code) {
  border-radius: 7px;
}
html[data-dlua-nocturne] [class^="chatContent_"] pre {
  border: 1px solid var(--nc-line);
  background: var(--nc-sidebar) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class*="divider_"]:not([class*="isUnread_"]) {
  border-color: var(--nc-line) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class*="divider_"]:not([class*="isUnread_"]) > [class^="content_"] {
  background: var(--nc-chat) !important;
  color: var(--nc-muted) !important;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: .3px;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="reaction_"] {
  border-radius: 8px !important;
  border-color: var(--nc-line) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="reaction_"][class*="reactionMe_"] {
  background: var(--nc-selected) !important;
  border-color: rgba(141, 219, 191, .4) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="reaction_"][class*="reactionMe_"] [class^="reactionCount_"] {
  color: var(--nc-accent-hover) !important;
}
html[data-dlua-nocturne] [class^="newMessagesBar_"] {
  background: var(--nc-solid) !important;
  border-radius: 0 0 10px 10px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, .2);
}

/* ── Composer: one outline, quieter controls, clear focus ───────── */
html[data-dlua-nocturne] [class^="chatContent_"] > form {
  padding: 0 16px 4px !important;
  background: var(--nc-chat) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] > form::before {
  display: none;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class*="channelTextArea_"] {
  background: var(--nc-raised) !important;
  border: 1px solid var(--nc-line-strong) !important;
  border-radius: 14px !important;
  box-shadow: 0 4px 14px rgba(0, 0, 0, .13);
  transition: border-color var(--nc-motion), box-shadow var(--nc-motion);
}
html[data-dlua-nocturne] [class^="chatContent_"] [class*="channelTextArea_"]:focus-within {
  border-color: rgba(141, 219, 191, .58) !important;
  box-shadow: 0 0 0 3px rgba(141, 219, 191, .055), 0 4px 14px rgba(0, 0, 0, .13);
}
html[data-dlua-nocturne] [class^="chatContent_"] [class*="scrollableContainer_"] {
  border: 0 !important;
  border-radius: 14px !important;
  background: transparent !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="placeholder_"] {
  color: var(--nc-faint) !important;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="buttons_"] button {
  border-radius: 8px;
}
html[data-dlua-nocturne] [class^="chatContent_"] [class^="buttons_"] button:hover {
  background-color: rgba(198, 222, 237, .06);
}

/* ── Members & profile sidebar ─────────────────────────────────── */
html[data-dlua-nocturne] [class^="membersWrap_"] {
  background: var(--nc-sidebar) !important;
  border-left: 1px solid var(--nc-line);
}
html[data-dlua-nocturne] [class^="membersWrap_"] [class^="members_"],
html[data-dlua-nocturne] [class^="membersWrap_"] [class^="members_"] > div {
  background: transparent !important;
}
html[data-dlua-nocturne] [class^="membersWrap_"] [class^="member_"] {
  background: transparent;
  border-radius: 9px;
}
html[data-dlua-nocturne] .user-profile-sidebar {
  border-radius: 14px !important;
  border: 1px solid var(--nc-line) !important;
  box-shadow: none !important;
}
html[data-dlua-nocturne] .user-profile-sidebar > [class^="inner_"] {
  border-radius: 12px !important;
}
/* Preserve profile banners, role colours, status badges and round avatars. */

/* ── Menus, search, pickers & settings ──────────────────────────── */
html[data-dlua-nocturne] :is([role="menu"], [class^="autocomplete_"], [class^="messagesPopoutWrap_"], [class^="recentMentionsPopout_"], [class^="searchResultsWrap_"], [class^="emojiPicker_"]) {
  background-color: var(--nc-raised) !important;
  border: 1px solid var(--nc-line-strong) !important;
  border-radius: 13px !important;
  box-shadow: 0 16px 48px rgba(0, 0, 0, .32) !important;
}
html[data-dlua-nocturne] [role="menu"] [role^="menuitem"] {
  border-radius: 7px;
}
html[data-dlua-nocturne] [role="menu"] [role^="menuitem"][class*="focused_"]:not([class*="colorDanger_"]) {
  background: var(--nc-selected) !important;
  color: var(--nc-accent-hover) !important;
}
html[data-dlua-nocturne] [class^="searchResult_"] {
  background: var(--nc-sidebar) !important;
  border: 1px solid var(--nc-line);
  border-radius: 12px;
}
html[data-dlua-nocturne] [class^="contentRegion_"] {
  background: var(--nc-chat) !important;
}
html[data-dlua-nocturne] [class^="sidebarRegion_"] {
  background: var(--nc-sidebar) !important;
}
html[data-dlua-nocturne] [class^="sidebarRegion_"] [class*="item_"][class*="selected_"] {
  background: var(--nc-selected) !important;
  color: var(--nc-accent-hover) !important;
}
html[data-dlua-nocturne] [class*="tooltip_"]:not([class*="tooltipPointer_"]) {
  border-radius: 8px;
}
html[data-dlua-nocturne] ::selection {
  color: #f6fffb;
  background: rgba(62, 134, 111, .65);
}
html[data-dlua-nocturne] :is(button, a, input, [role="button"], [role="menuitem"]):focus-visible {
  outline: 2px solid var(--nc-accent) !important;
  outline-offset: -2px;
}

/* Space-efficient on smaller windows; no forced sidebar or font widths. */
@media (max-width: 1100px) {
  html[data-dlua-nocturne] { --nc-gap: 6px; --nc-radius: 12px; }
  html[data-dlua-nocturne] [class^="chat_"] section[class*="title_"] { padding-inline: 10px; }
  html[data-dlua-nocturne] [class^="chatContent_"] > form { padding-inline: 10px !important; }
}
@media (prefers-reduced-motion: reduce) {
  html[data-dlua-nocturne] { --nc-motion: 0s; }
}
/* Local server pins: native icons and actions stay intact. */
html[data-dlua-nocturne] [data-nocturne-pinned]::after {
  content: "";
  position: absolute;
  right: 7px;
  top: 2px;
  width: 7px;
  height: 7px;
  border: 2px solid var(--nc-canvas);
  border-radius: 50%;
  background: var(--nc-accent);
  pointer-events: none;
  z-index: 2;
}
html[data-dlua-nocturne] .nc-pin-menu-group {
  padding: 0 0 5px;
  margin-bottom: 5px;
  border-bottom: 1px solid var(--nc-line-strong);
}
html[data-dlua-nocturne] .nc-pin-menu-action {
  width: 100%;
  min-height: 34px;
  padding: 8px;
  display: flex;
  gap: 10px;
  align-items: center;
  text-align: left;
  font: inherit;
  color: var(--nc-accent-hover);
  background: transparent;
  border: 0;
  border-radius: 7px;
  cursor: pointer;
}
html[data-dlua-nocturne] .nc-pin-menu-action::before {
  content: "↟";
  font-size: 19px;
}
html[data-dlua-nocturne] .nc-pin-menu-action:hover,
html[data-dlua-nocturne] .nc-pin-menu-action:focus {
  background: var(--nc-selected);
  outline: none;
}
html[data-dlua-nocturne] .nc-pin-menu-action:disabled {
  color: var(--nc-faint);
  cursor: wait;
}

]=])

-- Keep the marketplace theme self-contained. JS interop handles async DOM/storage.
local mount_pins = js.new(window.Function, "api", [====[
// Embedded in discord_clean.lua. Only the public DOM and a dedicated local
// IndexedDB store are used; Discord's server order/account settings aren't changed.
return (() => {
  const NAV = 'nav[class*="guilds_"]';
  const ITEM = '[data-list-item-id^="guildsnav___"]';
  const DB = 'dlua-nocturne';
  let stopped = false, ready = false, busy = false, db, nav, pending, frame = 0;
  let pins = [], storageError = false;
  const ordered = new Map(), marked = new Set(), additions = new Set();
  const guildId = el => el?.getAttribute('data-list-item-id')?.match(/^guildsnav___(\d+)$/)?.[1];
  const log = message => api.log('Nocturne: ' + message);
  const normalize = value => Array.isArray(value)
    ? [...new Set(value.filter(id => typeof id === 'string' && /^\d{5,25}$/.test(id)))].slice(0,1000) : [];

  function restore(el, previous) {
    if (previous.value) el.style.setProperty('order', previous.value, previous.priority);
    else el.style.removeProperty('order');
  }
  function schedule() {
    if (!stopped && !frame) frame = setTimeout(() => { frame = 0; sync(); }, 30);
  }
  const railObserver = new MutationObserver(schedule);

  function sync() {
    if (stopped) return;
    const current = document.querySelector(NAV);
    if (current !== nav) {
      railObserver.disconnect();
      nav = current;
      if (nav) railObserver.observe(nav, {childList:true, subtree:true,
        attributes:true, attributeFilter:['data-list-item-id']});
    }
    const desired = new Map(), active = new Set();
    if (nav) {
      for (const item of nav.querySelectorAll(ITEM)) {
        const id = guildId(item), index = pins.indexOf(id);
        if (index < 0) continue;
        const row = item.closest('[class^="listItem_"]');
        if (!row) continue;
        active.add(row);
        // Reorder native flex items, never detach React-owned server nodes.
        // Nested folder groups retain their hierarchy and move up as a unit.
        for (let node = row; node && node !== nav; node = node.parentElement) {
          const parent = node.parentElement;
          if (parent?.getAttribute('role') === 'group' &&
              /flex|grid/.test(getComputedStyle(parent).display)) {
            const rank = index - pins.length;
            desired.set(node, Math.min(desired.get(node) ?? 0, rank));
          }
        }
      }
    }
    for (const [el, previous] of ordered) {
      if (!desired.has(el)) { restore(el, previous); ordered.delete(el); }
    }
    for (const [el, rank] of desired) {
      if (!ordered.has(el)) ordered.set(el, {value:el.style.getPropertyValue('order'), priority:el.style.getPropertyPriority('order')});
      if (el.style.getPropertyValue('order') !== String(rank)) el.style.setProperty('order', String(rank), 'important');
    }
    for (const el of marked) if (!active.has(el)) { el.removeAttribute('data-nocturne-pinned'); marked.delete(el); }
    for (const el of active) { el.setAttribute('data-nocturne-pinned','true'); marked.add(el); }
    for (const el of additions) if (!el.isConnected) additions.delete(el);
    injectMenu();
  }

  function dismiss(menu) {
    menu.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',code:'Escape',bubbles:true,cancelable:true}));
  }
  function toggle(id, menu, button) {
    if (!ready || busy || stopped) return;
    busy = true; button.disabled = true;
    const wasPinned = pins.includes(id);
    const next = wasPinned ? pins.filter(value => value !== id) : [...pins,id];
    try {
      const tx = db.transaction('settings','readwrite');
      tx.objectStore('settings').put(next,'pinned-guilds');
      tx.oncomplete = () => {
        busy = false;
        if (stopped) return;
        pins = next; sync(); dismiss(menu);
        if (!wasPinned && nav) {
          const scroll = nav.querySelector('[class*="scroller_"]');
          if (scroll) scroll.scrollTop = 0;
        }
        log(wasPinned ? 'Server losgelöst.' : 'Server angepinnt.');
      };
      tx.onabort = () => fail(tx.error);
    } catch (error) { fail(error); }
    function fail(error) {
      busy = false;
      if (stopped) return;
      button.disabled = false;
      button.textContent = 'Speichern fehlgeschlagen – erneut versuchen';
      log('Pins konnten nicht gespeichert werden: ' + String(error));
    }
  }

  function injectMenu() {
    if (!pending || performance.now() - pending.time > 3000) return;
    const menu = document.querySelector('#guild-context[role="menu"]');
    if (!menu || menu.querySelector('[data-nocturne-pin-action]')) return;
    const id = pending.id;
    const group = document.createElement('div');
    group.setAttribute('role','group');
    group.className = 'nc-pin-menu-group';
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('role','menuitem');
    button.setAttribute('data-nocturne-pin-action',id);
    button.className = 'nc-pin-menu-action';
    button.tabIndex = -1;
    button.textContent = storageError ? 'Pins nicht verfügbar' : !ready ? 'Pins werden geladen …'
      : pins.includes(id) ? 'Loslösen' : 'Anpinnen';
    button.disabled = !ready;
    button.addEventListener('click', e => { e.stopPropagation(); toggle(id,menu,button); });
    button.addEventListener('mouseenter', () => button.focus({preventScroll:true}));
    group.append(button);
    const host = menu.querySelector('[class*="scroller_"]') || menu;
    host.prepend(group);
    additions.add(group);
    if (pending.keyboard) button.focus({preventScroll:true});
    pending = null;
  }

  function context(e) {
    const item = e.target?.closest?.(ITEM);
    const id = guildId(item);
    if (!id || !item.closest(NAV)) { pending = null; return; }
    for (const el of additions) el.remove();
    additions.clear();
    pending = {id, time:performance.now(),
      keyboard:e.clientX === 0 && e.clientY === 0};
    schedule();
  }

  function keydown(e) {
    const menu = e.target.closest?.('#guild-context');
    const button = menu?.querySelector('[data-nocturne-pin-action]');
    if (button && (e.key === 'ArrowDown' || e.key === 'ArrowUp' || e.key === 'Home' || e.key === 'End')) {
      const items = [...menu.querySelectorAll('[role^="menuitem"]')].filter(el =>
        !el.disabled && el.getAttribute('aria-disabled') !== 'true' && el.getClientRects().length);
      const focused = document.activeElement;
      const fromPin = focused === button;
      if (fromPin || e.key === 'Home' || (e.key === 'ArrowUp' && focused === items[1])) {
        e.preventDefault(); e.stopImmediatePropagation();
        const target = e.key === 'Home' || !fromPin ? button : e.key === 'ArrowDown' ? items[1] : items.at(-1);
        target?.focus({preventScroll:true});
        return;
      }
    }
    // Keep keyboard navigation in the same order as the visual server list.
    const item = e.target.closest?.(ITEM);
    if (!pins.length || !item?.closest(NAV) || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (!['ArrowDown','ArrowUp','Home','End'].includes(e.key)) return;
    const items = [...nav.querySelectorAll(ITEM)].filter(el => el.getBoundingClientRect().height > 0)
      .sort((a,b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
    const at = items.indexOf(item);
    if (at < 0) return;
    const index = e.key === 'Home' ? 0 : e.key === 'End' ? items.length - 1
      : Math.max(0,Math.min(items.length-1,at+(e.key === 'ArrowDown' ? 1 : -1)));
    e.preventDefault(); e.stopImmediatePropagation();
    items[index].focus({preventScroll:true});
    items[index].scrollIntoView({block:'nearest'});
  }

  const outerObserver = new MutationObserver(records => {
    if (!nav?.isConnected || pending) schedule();
  });
  document.addEventListener('contextmenu',context,true);
  document.addEventListener('keydown',keydown,true);
  outerObserver.observe(document.getElementById('app-mount') || document.body,{childList:true,subtree:true});
  sync();

  function unavailable(error) {
    if (stopped) return;
    storageError = true;
    log('Lokaler Pin-Speicher nicht verfügbar: ' + String(error));
    refreshAction();
  }
  function refreshAction() {
    for (const el of additions) {
      const button = el.querySelector('button');
      if (button) {
        button.disabled = !ready;
        button.textContent = storageError ? 'Pins nicht verfügbar'
          : pins.includes(button.dataset.nocturnePinAction) ? 'Loslösen' : 'Anpinnen';
      }
    }
  }
  try {
    const request = indexedDB.open(DB,1);
    request.onupgradeneeded = () => request.result.createObjectStore('settings');
    request.onerror = () => unavailable(request.error);
    request.onblocked = () => unavailable('Datenbank ist in einem anderen Fenster blockiert');
    request.onsuccess = () => {
      db = request.result;
      if (stopped) { db.close(); return; }
      db.onversionchange = () => { db.close(); ready = false; unavailable('Datenbank wurde geändert'); };
      const tx = db.transaction('settings','readonly');
      const read = tx.objectStore('settings').get('pinned-guilds');
      tx.oncomplete = () => {
        if (stopped) return;
        pins = normalize(read.result); ready = true; storageError = false;
        sync(); refreshAction();
      };
      tx.onabort = () => unavailable(tx.error);
    };
  } catch(error) { unavailable(error); }

  return () => {
    stopped = true;
    clearTimeout(frame);
    railObserver.disconnect(); outerObserver.disconnect();
    document.removeEventListener('contextmenu',context,true);
    document.removeEventListener('keydown',keydown,true);
    for (const [el, previous] of ordered) restore(el,previous);
    for (const el of marked) el.removeAttribute('data-nocturne-pinned');
    for (const el of additions) el.remove();
    db?.close();
  };
})();

]====])
local cleanup_pins = mount_pins(js.null, dlua)
dlua:on_unload(cleanup_pins)

dlua:log("Clean Discord · Nocturne v2.1 mit Server-Pins geladen")
