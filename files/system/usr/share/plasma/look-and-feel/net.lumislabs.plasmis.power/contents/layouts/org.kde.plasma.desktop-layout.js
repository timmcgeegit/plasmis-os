// Plasmis Power Mode — 28px Compact Top Bar Only (No Bottom Dock)
// Standard KDE Plasma 6 Look-and-Feel layout script.
var plasma = getApiVersion(1);

for (var i = 0; i < panelIds.length; i++) {
    var existing = panelById(panelIds[i]);
    if (existing) {
        existing.remove();
    }
}

// Single dense 28px Top Bar; full vertical real estate for windows
var topBar = new Panel();
topBar.location = "top";
topBar.height = 28;
topBar.floating = false;
topBar.hiding = "none";

var kickoff = topBar.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "start-here-kde-symbolic");

var pager = topBar.addWidget("org.kde.plasma.pager");
pager.currentConfigGroup = ["General"];
pager.writeConfig("displayedText", "Number");
pager.writeConfig("showWindowOutlines", false);
pager.writeConfig("wrapPage", true);

topBar.addWidget("org.kde.plasma.panelspacer");

var clock = topBar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd MMM d");

topBar.addWidget("org.kde.plasma.panelspacer");

topBar.addWidget("org.kde.plasma.systemtray");
