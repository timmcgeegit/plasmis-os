// Plasmis Everyday Mode — 28px Compact Top Bar + Floating Auto-Hide Bottom Dock
// Standard KDE Plasma 6 Look-and-Feel layout script.
var plasma = getApiVersion(1);

// Remove existing panels when --resetLayout is invoked cleanly
for (var i = 0; i < panelIds.length; i++) {
    var existing = panelById(panelIds[i]);
    if (existing) {
        existing.remove();
    }
}

// 1. Compact 28px Top Bar (High-utility click-rich Plasma popovers)
var topBar = new Panel();
topBar.location = "top";
topBar.height = 28;
topBar.floating = false;
topBar.hiding = "none";

// Left: Compact App Launcher + Workspace Pager
var kickoff = topBar.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "start-here-kde-symbolic");

var pager = topBar.addWidget("org.kde.plasma.pager");
pager.currentConfigGroup = ["General"];
pager.writeConfig("displayedText", "Number");
pager.writeConfig("showWindowOutlines", false);
pager.writeConfig("wrapPage", true);

topBar.addWidget("org.kde.plasma.panelspacer");

// Center: Compact Clock / Calendar Popover
var clock = topBar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd MMM d");

topBar.addWidget("org.kde.plasma.panelspacer");

// Right: Click-rich System Tray (Audio, Network, Battery, Bluetooth, Clipboard, Notifications)
topBar.addWidget("org.kde.plasma.systemtray");

// 2. Floating Auto-Hide Bottom Dock (Mac-like familiarity for converts)
var dock = new Panel();
dock.location = "bottom";
dock.height = 48;
dock.floating = true;
dock.alignment = "center";
dock.lengthMode = "fit";
dock.hiding = "dodgewindows";

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.mozilla.firefox.desktop",
    "applications:org.kde.dolphin.desktop",
    "applications:systemsettings.desktop",
    "applications:org.kde.discover.desktop"
]);
tasks.writeConfig("indicateAudioStreams", true);
