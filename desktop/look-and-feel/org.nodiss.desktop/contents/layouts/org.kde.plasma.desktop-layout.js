// Disposición inicial del escritorio de NoDiss: una sola barra inferior, como
// en Windows — inicio, aplicaciones ancladas, bandeja, reloj.
var panel = new Panel
panel.location = "bottom"
panel.height = 2 * Math.round(gridUnit * 2.4 / 2)
panel.hiding = "none"

panel.addWidget("org.kde.plasma.kickoff")

var tasks = panel.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", [
    "applications:org.nodiss.bar.desktop",
    "applications:org.kde.dolphin.desktop",
    "applications:firefox-esr.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:systemsettings.desktop"
])

panel.addWidget("org.kde.plasma.marginsseparator")
panel.addWidget("org.kde.plasma.systemtray")

var clock = panel.addWidget("org.kde.plasma.digitalclock")
clock.currentConfigGroup = ["Appearance"]
clock.writeConfig("showDate", true)

panel.addWidget("org.kde.plasma.showdesktop")

var all = desktops()
for (var i = 0; i < all.length; i++) {
    all[i].wallpaperPlugin = "org.kde.color"
    all[i].currentConfigGroup = ["Wallpaper", "org.kde.color", "General"]
    all[i].writeConfig("Color", "38,84,124")
}
